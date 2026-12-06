# ai-workflow

A portable starter kit for running a spec-driven feature workflow with an AI coding
agent — [Claude Code](https://claude.com/claude-code), Codex CLI, Cursor, GitHub Copilot
(VS Code) or Gemini CLI. Extracted from real use
building [GamesCollection](../gamescollection-ai) rather than designed up front — the
`context/current-feature.md` history in that project is the actual evidence behind the
"what worked" / "what could be improved" notes below.

The idea: stop rebuilding the same agents, skill, and steering files for every new
project. Copy this folder in, fill in the placeholders, go.

## What this is

- **5 agents** (`kit/agents/`) — on-demand specialists for code quality,
  duplication, UI review, architecture documentation, and teaching the code to you.
- **A `feature` skill** (`kit/skills/feature/`) — manages a feature's full
  lifecycle from spec to merge, via `context/current-feature.md` as its working file.
- **Steering files** (`AGENTS.md`, `context/ai-interaction.md`,
  `context/coding-standards.md`) — the rules the agent follows on every session:
  communication style, branching/commit discipline, code conventions.
- **A spec workflow** (`context/ROADMAP.md` → `context/SPEC_TEMPLATE.md` →
  `context/features/*.md`) — write specs before code, so the agent implements against a
  written spec instead of a chat message.
- **A kickoff step** (`/feature kickoff`) — turns an assignment into clarifying
  questions, a stack choice, a scaffolded project with working checks, and filled-in
  context files. `/feature kickoff lite` does the same for time-boxed work (interviews).

The skill and agents are written to be stack-agnostic and tool-agnostic; they read the stack and commands
from `AGENTS.md`. Only `AGENTS.md`, `coding-standards.md`, and `ROADMAP.md` (or
`SPEC.md` in lite mode) need real project content, and kickoff drafts those for you.

## Quick start

1. From your new project's root, run:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/keff6/ai-workflow/master/install.py | python3 -
   ```

   It copies the `AGENTS.md` and `context/` templates, then writes the native files for each agent you
   pick (see [Supported agents](#supported-agents)) into the current folder (or pass a
   path: `python3 - ~/projects/new-app`). It asks which agents, whether to use lite mode
   and whether to include the Playwright MCP server; skip the questions with
   `--agents claude,codex,cursor,copilot,gemini` (or `all`), `--lite`/`--no-lite` and
   `--playwright`/`--no-playwright`. Existing files are skipped unless you add `--force`;
   MCP and settings files are merged, keeping your own entries. `--dry-run` previews,
   `--ref <tag>` picks a version (default: the release matching the script; `--ref master`
   for the latest development version), `--source <dir>` installs from a local checkout.
   It can be an empty folder — kickoff will scaffold the project.
2. Run `/feature kickoff <assignment text or file>` (`$feature kickoff` in Codex). Answer its questions, approve the
   stack and slices; it scaffolds with the official generator, makes sure
   dev/build/lint/typecheck/test work, and fills in `AGENTS.md`,
   `context/project-overview.md`, `context/coding-standards.md` and `context/ROADMAP.md`.
3. Run `/feature generate <phase>` to draft specs for a phase into `context/features/`,
   or write one by hand from `SPEC_TEMPLATE.md`.
4. Run `/feature load <spec-name>` to load a spec into `context/current-feature.md`,
   then `/feature start` to get a plan and begin.

## Supported agents

The repo holds one tool-neutral source; `install.py` renders it into each tool's own
format, so there is nothing to keep in sync by hand.

| Agent | Instructions | `feature` skill | Agents | MCP (Playwright) |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` → `@AGENTS.md` | `.claude/skills/` | `.claude/agents/*.md` | `.mcp.json` |
| Codex CLI | `AGENTS.md` (native) | `.agents/skills/` | `.codex/agents/*.toml` | `.codex/config.toml` (trusted projects only) |
| Cursor | `AGENTS.md` (native) | `.agents/skills/` | `.cursor/agents/*.md` | `.cursor/mcp.json` |
| GitHub Copilot (VS Code) | `AGENTS.md` (native) | `.github/skills/` | `.github/agents/*.agent.md` | `.mcp.json` |
| Gemini CLI | `.gemini/settings.json` `context.fileName` → `AGENTS.md` | `.agents/skills/` | `.gemini/agents/*.md` | `.gemini/settings.json` |

Invoking the skill: `/feature <action>` in Claude Code and Copilot, `$feature <action>`
in Codex; in Cursor and Gemini pick it from the skills list or just ask ("use the feature
skill: start"). Every tool can also delegate to the agents by name.

**Source layout** (edit these, not the generated folders):

| Path | What it is |
|---|---|
| `kit/AGENTS.md`, `kit/context/` | Templates, copied as-is to `AGENTS.md` and `context/` |
| `kit/skills/feature/` | The skill, in the open Agent Skills format. `{{ARGS}}` becomes `$ARGUMENTS` for Claude, plain wording elsewhere |
| `kit/agents/*.md` | Agent prompts with neutral frontmatter: `capabilities: [read, search, shell, write, browser, diagnostics]` and `model: fast \| inherit`, mapped to each tool's own tool names (a capability a tool lacks is dropped; `browser` agents need `--playwright`) |
| `kit/mcp.json` | MCP servers as `{name: {command, args, env}}` |

The root `AGENTS.md` and `context/` are this repo's own working context (its history,
current feature, instructions), not templates: they are never installed. To work on the
kit with an agent, generate its files locally (they are gitignored):
`python3 install.py . --source . --agents claude`. Installing into the kit's own checkout
skips `AGENTS.md` and `context/`, even with `--force`.

Tool file layouts were checked against each tool's docs in December 2026; they change
often, so re-check when a tool ships a major update.

## Versioning & releases

The kit follows [Semantic Versioning](https://semver.org/); changes are listed in
[CHANGELOG.md](CHANGELOG.md). `python3 install.py --version` prints the version, and an
install downloads the matching `vX.Y.Z` tag. To pin a specific release:

```bash
curl -fsSL https://raw.githubusercontent.com/keff6/ai-workflow/v0.1.0/install.py | python3 -
# or: python3 install.py --ref v0.1.0
```

The "public API" is whatever an existing project depends on:

| Bump | When | Examples |
|---|---|---|
| **Major** | Breaks projects or habits built on an earlier version | Renaming/removing a `feature` action; changing the names or required structure of context files (`current-feature.md`, `SPEC.md`, `HISTORY.md`, spec format); renaming/removing installer flags; moving generated files |
| **Minor** | New, backward-compatible functionality | A new action, agent, supported tool, installer flag or optional section |
| **Patch** | Backward-compatible fixes | Prompt wording, installer bugs, docs |

While on `0.x`, breaking changes bump the minor version (0.1 → 0.2); 1.0.0 comes once the
workflow structure has settled. Conventional commits map onto this: `fix:` → patch,
`feat:` → minor, `feat!:` / a `BREAKING CHANGE:` footer → major.

**Cutting a release** (from a clean `master`):

1. Describe the changes under `## [Unreleased]` in `CHANGELOG.md` and commit.
2. `python3 scripts/release.py <major|minor|patch|X.Y.Z>` — bumps the version in
   `install.py` and the skill's `SKILL.md`, dates the changelog section, and builds
   `dist/ai-workflow-vX.Y.Z.zip` plus release notes. It does not commit or tag.
3. Run the commit, tag and push commands it prints. Push the tag together with `master`:
   the installer on `master` defaults to that tag.
4. Optionally `gh release create`, then upload the zip to the marketplace as the same version,
   pasting the printed changelog.

## Interview / time-boxed mode

For a live coding test or a short take-home, the full PRD → ROADMAP → specs → branch per
feature pipeline costs more time than it saves. Use lite mode instead:

1. `/feature kickoff lite <assignment>` — restates the problem, asks at most 5
   questions (with default assumptions), proposes 3–6 vertical slices sized to the time
   box, scaffolds, verifies the checks, and writes a single `context/SPEC.md`.
2. Per slice: `/feature load slice 1` → `/feature start` → `/feature review` →
   `/feature complete`. No branches; one commit per slice on the current branch.
3. At the end: `/feature explain` for a walkthrough of the code, and the
   `architecture-reporter` agent for interview talking points and likely questions. If the
   stack is new to you, the `code-tutor` agent turns a slice or file into a lesson with
   the vocabulary and likely questions. The
   SPEC.md Decisions log becomes your README's "Decisions and trade-offs" section.

Practice it once before the real interview, and be ready to do it by hand if you can't
bring this kit.

## How the workflow fits together

```mermaid
flowchart TD
    RM["ROADMAP.md<br/>(phased backlog)"] -->|"/feature generate"| SPEC["context/features/*.md<br/>(spec files)"]
    SPEC -->|"/feature load"| CF["current-feature.md<br/>Status: Not Started"]
    KO["/feature kickoff"] -->|"writes"| RM
    CF -->|"/feature start"| BR["plan approved, branch created<br/>Status: In Progress"]
    BR --> IMPL["Implement goals"]
    IMPL -->|"/feature test"| TEST["Write/verify unit tests"]
    TEST -->|"/feature review"| REV{"Goals met?<br/>Quality OK?<br/>Scope creep?"}
    REV -- "needs changes" --> IMPL
    REV -- "ready" --> EXP["/feature explain"]
    EXP --> COMP["/feature complete"]
    COMP --> MERGE["run checks, commit,<br/>merge to default branch, delete branch"]
    MERGE --> HIST["append summary to<br/>context/HISTORY.md"]
    HIST -.resets to blank.-> CF
```

The 5 agents sit outside this loop — invoked manually, whenever a review/report is
actually wanted, not on every feature:

```mermaid
flowchart LR
    subgraph Steering["Steering files (govern every session)"]
        AM["AGENTS.md"]
        AI["ai-interaction.md"]
        CS["coding-standards.md"]
    end
    subgraph Loop["/feature lifecycle"]
        F["load → start → implement →<br/>test → review → explain → complete"]
    end
    subgraph Agents["On-demand review agents"]
        CSc["code-scanner"]
        RSc["refactor-scanner"]
        UIr["ui-reviewer"]
        AR["architecture-reporter"]
        CT["code-tutor"]
    end
    Steering -.governs.-> Loop
    Loop -."invoke as needed".-> Agents
```

## Components reference

### Agents (`kit/agents/`)

| Agent | Purpose | Capabilities |
|---|---|---|
| `code-scanner` | Scans for security, performance, and code-quality issues; groups findings by severity | read, search |
| `refactor-scanner` | Finds duplicated logic and suggests concrete utility-function extractions (DRY audit) | read, search, IDE diagnostics (Claude only) |
| `ui-reviewer` | Drives Playwright to check layout, responsiveness, and accessibility across breakpoints | read, search, browser (Playwright MCP) |
| `architecture-reporter` | Documents *why* the codebase is built the way it is, with evidence and trade-offs — for onboarding or interview prep | read, search, shell, write |
| `code-tutor` | Explains a feature (current or past), files or a snippet as a lesson: concepts, idioms, trade-offs, interview answers, self-check. Saves to `docs/learning/` | read, search, shell, write |

### `feature` actions (`kit/skills/feature/actions/`)

| Action | What it does |
|---|---|
| `kickoff` | Assignment → questions → stack and slices → scaffold → working checks → context files. `kickoff lite` for time-boxed work |
| `generate` | Drafts spec files from a `ROADMAP.md` phase, using `SPEC_TEMPLATE.md`, and keeps the roadmap in sync |
| `load` | Loads a spec, a lite slice, or an inline description into `current-feature.md`; flags spec contradictions |
| `start` | Proposes a plan and waits; then branches (full mode) and implements, checking after each goal |
| `test` | Writes unit tests for the feature's logic with the project's test runner |
| `review` | Re-runs checks; checks goals met, code quality, and scope creep; gives a ready/needs-changes verdict |
| `explain` | Summarizes what changed and why, file by file |
| `complete` | Runs checks, stages by name, asks before committing; merges and logs to `HISTORY.md` (full) or ticks the slice (lite) |

### Context files (`kit/context/`, installed as `context/`)

| File | Role |
|---|---|
| `current-feature.md` | The single working file for whatever feature is active right now. Kept small, since it loads every session |
| `HISTORY.md` | Append-only log of completed features and why. Not auto-loaded |
| `SPEC.md` | Lite mode only, created by `kickoff lite`: goal, assumptions, acceptance criteria, slices, decisions log |
| `ai-interaction.md` | Communication style, the numbered feature workflow, branching/commit rules, "when stuck" guidance |
| `coding-standards.md` | Real per-project conventions (naming, error handling, file layout, etc.) |
| `project-overview.md` | A lightweight PRD — goals, non-goals, scope, success criteria |
| `ROADMAP.md` | Phased backlog; each item becomes a spec file |
| `SPEC_TEMPLATE.md` | The format every spec in `context/features/` follows |

## What worked well

Drawn from actually running this on GamesCollection, not general praise:

- **Live verification over static reads.** Checking changes against a real running
  dev server (via Playwright, including computed-style checks) caught bugs a code
  read alone wouldn't have — e.g. a Tailwind v4 token defined through a second
  `var()` indirection that silently failed to generate its utility class, rendering
  a background fully transparent.
- **Explicit confirm-before-commit.** `ai-interaction.md`'s "never auto-commit" rule
  meant nothing landed on `main` without a deliberate look first — cheap insurance
  against an agent's confident-but-wrong judgment call.
- **The append-only History log is a real audit trail.** Every entry in the
  History log (now `context/HISTORY.md`) records not just *what* changed but *why*
  (including explicitly-confirmed deviations from spec) — genuinely useful months
  later, unlike a commit log alone.
- **Spec review before code.** Loading a spec and reading it against reality caught
  an internal contradiction (conflicting cascade-delete behavior) before any code
  was written, instead of discovering it mid-implementation.
- **The scanning agents found real, fixable issues.** `code-scanner` surfaced
  actual duplication — a byte-identical `ActionResult<T>` + `requireAuth()` pattern
  copy-pasted across four Server Action files — that got consolidated into a shared
  helper.

## What could be improved

Also concrete, not hypothetical:

- **`current-feature.md` tracks exactly one feature at a time.** Parallel work
  needs manual care — there's no built-in support for two features in flight.
- **The 5 agents are manual, not wired in.** Nothing automatically runs
  `code-scanner` before a commit or `ui-reviewer` after a UI change — it depends on
  remembering to invoke them.
- **`ROADMAP.md` drifts.** Scope changes discovered mid-spec (e.g. a field getting
  cut) need to be synced back into the roadmap. `/feature generate` now updates it
  when writing specs changes scope, but changes found later, during implementation,
  still need a manual sync.
- **No permission tuning.** Every tool call in a fresh project hits default prompts —
  each tool has its own allowlist format (e.g. Claude Code's `settings.json` and the
  `fewer-permission-prompts` skill), and the kit doesn't generate any.
- **No CI or hooks.** `/feature start`, `review` and `complete` now run the checks,
  but nothing gates a push automatically. An agent hook that runs typecheck/lint
  after edits, plus a CI workflow, would close this.

## Acknowledgements

This workflow was inspired by, and initially based on, Brad Traversy's
[Coding With AI - Planning To Production](https://www.codingwithaicourse.com/) course.
The kit has since grown well beyond that starting point: most of the agents are new,
the existing skills were reworked and new ones added, and the `feature` skill is adapted
to my own workflow. Multi-agent support, the one-line `curl` installer, lite mode and
versioning were added on top.
Portions derived from that course's repository are used under the MIT License;
see [LICENSE](LICENSE).

## License

MIT, see [LICENSE](LICENSE).
