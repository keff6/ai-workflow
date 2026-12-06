#!/usr/bin/env python3
"""Install the ai-workflow kit into a project folder, for one or more coding agents.

Usage:
    curl -fsSL https://raw.githubusercontent.com/keff6/ai-workflow/master/install.py | python3 - [target]
    python3 install.py [target] [--agents claude,codex,cursor,copilot,gemini|all]
                       [--ref REF | --source DIR] [--version] [--force] [--dry-run] [--lite] [--playwright]

The repo holds one tool-neutral source under kit/ (AGENTS.md and context/ templates,
skill, agents, MCP servers); this script writes each agent's native files from it. The
repo's own root AGENTS.md and context/ are its working context and are never installed. Existing files are never overwritten unless --force
is given; JSON/TOML config files (MCP servers, Gemini settings) are merged, not replaced.
Choices not set by a flag are asked in the terminal.
"""

import argparse
import json
import shutil
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath

REPO = "keff6/ai-workflow"
VERSION = "0.1.0"  # bumped by scripts/release.py; the default --ref is v<VERSION>
TARGETS = ["claude", "codex", "cursor", "copilot", "gemini"]
COMMON_PATHS = ["context", "AGENTS.md"]
MODE_LINE = "**Workflow mode:** full"

SKILL_DIRS = {
    "claude": ".claude/skills",
    "codex": ".agents/skills",
    "cursor": ".agents/skills",
    "gemini": ".agents/skills",
    "copilot": ".github/skills",
}
ARGS_TEXT = {"claude": "$ARGUMENTS"}
ARGS_DEFAULT = "the text the user wrote after the skill name (e.g. `start`, `load <spec>`)"

# Neutral capability -> native tool names. A capability with no entry is dropped.
TOOLS = {
    "claude": {
        "read": ["Read"], "search": ["Grep", "Glob"], "shell": ["Bash"], "write": ["Write"],
        "browser": ["mcp__playwright__*"], "diagnostics": ["mcp__ide__getDiagnostics"],
    },
    "copilot": {
        "read": ["read"], "search": ["search"], "shell": ["execute"], "write": ["edit"],
        "browser": ["playwright/*"],
    },
    "gemini": {
        "read": ["read_file", "read_many_files", "list_directory"], "search": ["glob", "grep_search"],
        "shell": ["run_shell_command"], "write": ["write_file", "replace"],
        "browser": ["mcp_playwright_*"],
    },
}
CLAUDE_MODELS = {"fast": "sonnet", "inherit": "inherit"}


# ---------------------------------------------------------------- terminal / download

def tty_prompt(question):
    """Ask on the terminal; return None without one."""
    try:
        # Read from /dev/tty, not stdin: under `curl ... | python3 -` stdin is the script.
        with open("/dev/tty") as tty_in, open("/dev/tty", "w") as tty_out:
            tty_out.write(question)
            tty_out.flush()
            return tty_in.readline().strip()
    except OSError:
        return None


def ask(question, default):
    """Ask a yes/no question on the terminal; fall back to the default without one."""
    answer = tty_prompt(f"{question} [{'Y/n' if default else 'y/N'}] ")
    return answer.lower().startswith("y") if answer else default


def parse_agents(value):
    names = [n.strip().lower() for n in value.split(",") if n.strip()]
    if names == ["all"]:
        return list(TARGETS)
    unknown = [n for n in names if n not in TARGETS]
    if unknown or not names:
        sys.exit(f"error: unknown agent(s) {', '.join(unknown) or '(none)'}; choose from {', '.join(TARGETS)} or all")
    return [t for t in TARGETS if t in names]


def download(ref, dest):
    url = f"https://codeload.github.com/{REPO}/tar.gz/{ref}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
    except urllib.error.HTTPError as e:
        sys.exit(f"error: could not download {REPO}@{ref} ({e.code} {e.reason})")
    except urllib.error.URLError as e:
        sys.exit(f"error: could not reach GitHub ({e.reason})")


def safe_extract(archive, dest):
    """Extract regular files and dirs only; return the archive's top-level folder."""
    with tarfile.open(archive) as tar:
        members = []
        for m in tar.getmembers():
            p = PurePosixPath(m.name)
            if p.is_absolute() or ".." in p.parts:
                sys.exit(f"error: unsafe path in archive: {m.name}")
            if m.isfile() or m.isdir():
                members.append(m)
        if not members:
            sys.exit("error: downloaded archive is empty")
        if sys.version_info >= (3, 12):
            tar.extractall(dest, members=members, filter="data")
        else:
            tar.extractall(dest, members=members)
    return Path(dest) / PurePosixPath(members[0].name).parts[0]


# ---------------------------------------------------------------- rendering

def split_frontmatter(text):
    """Return ({key: value}, body) for flat YAML frontmatter (strings and [a, b] lists)."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---\n", 4)
    meta = {}
    for line in text[4:end].splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("["):
            value = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        meta[key.strip()] = value
    return meta, text[end + 5:]


def yaml_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return "[" + ", ".join(json.dumps(v) for v in value) + "]"
    if value.replace("-", "").replace("_", "").isalnum():
        return value
    return json.dumps(value, ensure_ascii=False)


def with_frontmatter(meta, body):
    lines = [f"{k}: {yaml_value(v)}" for k, v in meta.items() if v not in (None, [])]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def render_skill_file(rel, text, target):
    text = text.replace("{{ARGS}}", ARGS_TEXT.get(target, ARGS_DEFAULT))
    if rel.name == "SKILL.md" and target != "claude":
        meta, body = split_frontmatter(text)
        meta.pop("argument-hint", None)  # Claude-only field
        text = with_frontmatter(meta, body)
    return text


def native_tools(target, capabilities):
    mapping = TOOLS[target]
    return [tool for cap in capabilities for tool in mapping.get(cap, [])]


def render_agent(meta, body, target):
    """Return (relative path, text) for one agent in the target's native format."""
    name, desc, caps = meta["name"], meta["description"], meta.get("capabilities", [])
    if target == "claude":
        lines = [f"name: {name}", f"description: {json.dumps(desc, ensure_ascii=False)}",
                 f"tools: {', '.join(native_tools(target, caps))}",
                 f"model: {CLAUDE_MODELS.get(meta.get('model'), 'inherit')}"]
        return f".claude/agents/{name}.md", "---\n" + "\n".join(lines) + "\n---\n" + body
    if target == "cursor":
        readonly = not ({"write", "shell"} & set(caps))
        return f".cursor/agents/{name}.md", with_frontmatter(
            {"name": name, "description": desc, "model": "inherit", "readonly": readonly}, body)
    if target == "copilot":
        return f".github/agents/{name}.agent.md", with_frontmatter(
            {"name": name, "description": desc, "tools": native_tools(target, caps)}, body)
    if target == "gemini":
        tools = "\n".join(f"  - {t}" for t in native_tools(target, caps))
        text = (f"---\nname: {name}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n"
                f"kind: local\ntools:\n{tools}\n---\n{body}")
        return f".gemini/agents/{name}.md", text
    if target == "codex":
        if "'''" in body:
            sys.exit(f"error: agent {name} contains ''' and can't be written as a TOML literal string")
        text = (f"name = {json.dumps(name)}\ndescription = {json.dumps(desc)}\n"
                f"developer_instructions = '''\n{body.lstrip()}'''\n")
        return f".codex/agents/{name}.toml", text
    raise ValueError(target)


def mcp_outputs(target, servers):
    """Return [(path, kind, payload)] for the target's MCP config."""
    stdio = {n: {"type": "stdio", **s} for n, s in servers.items()}
    if target in ("claude", "copilot"):
        return [(".mcp.json", "json", {"mcpServers": stdio})]
    if target == "cursor":
        return [(".cursor/mcp.json", "json", {"mcpServers": servers})]
    if target == "gemini":
        return [(".gemini/settings.json", "json", {"mcpServers": servers})]
    if target == "codex":
        return [(".codex/config.toml", "toml", servers)]
    raise ValueError(target)


def plan(root, targets, lite, playwright, templates=True):
    """Return {relative path: (kind, payload)} describing every file to write or merge."""
    out = {}
    # Templates live in kit/; refs from before v0.1.1 kept them at the repo root.
    template_root = root / "kit" if (root / "kit/AGENTS.md").is_file() else root

    def add(path, kind, payload):
        path = Path(path)
        if kind == "json" and path in out:
            json_merge(out[path][1], payload, force=False)
        else:
            out[path] = (kind, payload)

    for name in COMMON_PATHS if templates else []:
        src = template_root / name
        files = sorted(p for p in src.rglob("*") if p.is_file()) if src.is_dir() else [src]
        for f in files:
            text = f.read_text(encoding="utf-8")
            if lite and name == "AGENTS.md":
                text = text.replace(MODE_LINE, "**Workflow mode:** lite")
            add(f.relative_to(template_root), "file", text)

    servers = json.loads((root / "kit/mcp.json").read_text(encoding="utf-8")) if playwright else {}
    agents = [split_frontmatter(p.read_text(encoding="utf-8")) for p in sorted((root / "kit/agents").glob("*.md"))]
    skill_root = root / "kit/skills"
    skill_files = sorted(p for p in skill_root.rglob("*") if p.is_file())

    for target in targets:
        if target == "claude":
            add("CLAUDE.md", "file", "# CLAUDE.md\n\n@AGENTS.md\n")
        if target == "gemini":
            add(".gemini/settings.json", "json", {"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}})
        for f in skill_files:
            rel = f.relative_to(skill_root)
            add(Path(SKILL_DIRS[target]) / rel, "file", render_skill_file(rel, f.read_text(encoding="utf-8"), target))
        for meta, body in agents:
            if "browser" in meta.get("capabilities", []) and not playwright:
                continue
            path, text = render_agent(meta, body, target)
            add(path, "file", text)
        if servers:
            for path, kind, payload in mcp_outputs(target, servers):
                add(path, kind, payload)
    return out


# ---------------------------------------------------------------- writing

def json_merge(existing, patch, force):
    """Merge patch into existing in place; return True if anything changed."""
    changed = False
    for key, value in patch.items():
        if key not in existing:
            existing[key] = value
            changed = True
        elif isinstance(existing[key], dict) and isinstance(value, dict):
            changed |= json_merge(existing[key], value, force)
        elif isinstance(existing[key], list) and isinstance(value, list):
            for item in value:
                if item not in existing[key]:
                    existing[key].append(item)
                    changed = True
        elif isinstance(existing[key], str) and isinstance(value, list):
            # e.g. Gemini "fileName": "GEMINI.md" -> list
            merged = [existing[key]] + [v for v in value if v != existing[key]]
            changed |= merged != [existing[key]]
            existing[key] = merged
        elif existing[key] != value and force:
            existing[key] = value
            changed = True
    return changed


def toml_servers(servers):
    blocks = []
    for name, s in servers.items():
        lines = [f"[mcp_servers.{name}]", f"command = {json.dumps(s['command'])}",
                 f"args = {json.dumps(s.get('args', []))}"]
        if s.get("env"):
            lines.append(f"env = {{ {', '.join(f'{k} = {json.dumps(v)}' for k, v in s['env'].items())} }}")
        blocks.append("\n".join(lines) + "\n")
    return blocks


def apply(target, outputs, force, dry_run):
    """Write the plan; return a list of (action, path) where action describes what happened."""
    results = []
    for rel, (kind, payload) in outputs.items():
        dst = target / rel
        exists = dst.exists()
        if kind == "file":
            if exists and not force:
                results.append(("skip (exists)", rel))
                continue
            action, text = ("overwrite" if exists else "create"), payload
        elif kind == "json":
            data = {}
            if exists:
                try:
                    data = json.loads(dst.read_text(encoding="utf-8") or "{}")
                except json.JSONDecodeError:
                    results.append(("skip (not valid JSON, merge by hand)", rel))
                    continue
            if not json_merge(data, payload, force) and exists:
                results.append(("unchanged", rel))
                continue
            action, text = ("merge" if exists else "create"), json.dumps(data, indent=2) + "\n"
        else:  # toml: append missing [mcp_servers.<name>] tables
            current = dst.read_text(encoding="utf-8") if exists else ""
            missing = [b for n, b in zip(payload, toml_servers(payload)) if f"[mcp_servers.{n}]" not in current]
            if not missing:
                results.append(("unchanged", rel))
                continue
            sep = "\n" if current and not current.endswith("\n\n") else ""
            action, text = ("merge" if exists else "create"), current + sep + "\n".join(missing)
        results.append((action, rel))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(text, encoding="utf-8")
    return results


def invoke_hint(targets, command):
    hints = []
    if {"claude", "copilot", "cursor", "gemini"} & set(targets):
        hints.append(f"/feature {command}")
    if "codex" in targets:
        hints.append(f"$feature {command} (Codex)")
    return " or ".join(hints)


def main():
    parser = argparse.ArgumentParser(description=f"Install the {REPO} kit into a project folder.")
    parser.add_argument("target", nargs="?", default=".", help="project folder (default: current dir)")
    parser.add_argument("--agents", help=f"comma-separated: {','.join(TARGETS)} or all (asked if omitted)")
    parser.add_argument("--version", action="version", version=f"ai-workflow {VERSION}")
    parser.add_argument("--ref", default=f"v{VERSION}",
                        help=f"branch, tag or commit to install (default: v{VERSION}, this script's release)")
    parser.add_argument("--source", help="install from a local checkout of the kit instead of GitHub")
    parser.add_argument("--force", action="store_true", help="overwrite files that already exist")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, write nothing")
    parser.add_argument("--lite", action=argparse.BooleanOptionalAction,
                        help="set 'Workflow mode: lite' in AGENTS.md (asked if omitted)")
    parser.add_argument("--playwright", action=argparse.BooleanOptionalAction,
                        help="add the Playwright MCP server, used by the ui-reviewer agent (asked if omitted)")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if target.exists() and not target.is_dir():
        sys.exit(f"error: {target} is not a directory")

    if args.agents:
        targets = parse_agents(args.agents)
    else:
        answer = tty_prompt(f"Which agents? ({','.join(TARGETS)} or all) [claude] ")
        targets = parse_agents(answer) if answer else ["claude"]
    lite = args.lite if args.lite is not None else ask(
        "Use lite workflow mode (time-boxed work, single SPEC.md)?", default=False)
    playwright = args.playwright if args.playwright is not None else ask(
        "Include Playwright MCP (used by the ui-reviewer agent)?", default=True)

    source = args.source or f"{REPO}@{args.ref}"
    print(f"ai-workflow v{VERSION} · installing from {source}")
    with tempfile.TemporaryDirectory() as tmp:
        if args.source:
            root = Path(args.source).resolve()
            if not (root / "kit").is_dir():
                sys.exit(f"error: {root} is not an ai-workflow checkout (no kit/ folder)")
        else:
            archive = Path(tmp) / "kit.tar.gz"
            download(args.ref, archive)
            root = safe_extract(archive, Path(tmp) / "src")
        # Installing the kit into its own checkout: keep the repo's own AGENTS.md and context/.
        templates = root != target
        if not templates:
            print("Installing into the kit's own checkout: skipping AGENTS.md and context/.")
        results = apply(target, plan(root, targets, lite, playwright, templates), args.force, args.dry_run)

    prefix = "[dry run] would " if args.dry_run else ""
    for action, rel in results:
        print(f"  {prefix}{action}: {rel}")
    counts = {}
    for action, _ in results:
        counts[action] = counts.get(action, 0) + 1
    summary = ", ".join(f"{n} {a}" for a, n in counts.items())
    print(f"\n{'[dry run] ' if args.dry_run else ''}{summary} -> {target}")
    print(f"Agents: {', '.join(targets)} · Workflow mode: {'lite' if lite else 'full'} · "
          f"Playwright MCP: {'yes' if playwright else 'no'}")
    skipped = [rel for action, rel in results if action.startswith("skip")]
    if skipped and not args.force:
        print("Re-run with --force to overwrite skipped files.")
    if lite and Path("AGENTS.md") in skipped:
        print("Note: AGENTS.md was skipped, so its workflow mode was not changed.")
    if "codex" in targets and playwright:
        print("Note: Codex only loads .codex/config.toml (MCP servers) for trusted projects.")
    if not args.dry_run:
        print(f"\nNext: open your agent there and run {invoke_hint(targets, 'kickoff lite' if lite else 'kickoff')} <assignment>")


if __name__ == "__main__":
    main()
