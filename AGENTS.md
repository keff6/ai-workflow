# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI)
working in this repository. This is the single source of project instructions; tool
specific files (e.g. `CLAUDE.md`) only point here.

## ai-workflow

A portable, spec-driven workflow kit for coding agents: a `feature` skill, five agents,
context-file templates and a one-line installer that renders them for Claude Code, Codex
CLI, Cursor, GitHub Copilot and Gemini CLI.

**Workflow mode:** full <!-- full | lite — see the `feature` skill's SKILL.md -->

## Context Files

Read these at the start of every session (tools that support `@` imports load them
automatically):

- @context/project-overview.md   <!-- full mode: PRD-style summary. Lite mode: replace with @context/SPEC.md -->
- @context/coding-standards.md
- @context/ai-interaction.md
- @context/current-feature.md

Not loaded by default: `context/HISTORY.md` (past features and why), `context/ROADMAP.md`.

## Commands

```bash
python3 install.py /path/to/scratch --source . --agents all --dry-run   # check what an install writes
python3 install.py . --source . --agents claude                         # generate this repo's own agent files (gitignored)
python3 scripts/release.py <major|minor|patch|X.Y.Z>                    # cut a release (see README)
```

There is no build, lint or test suite; verify installer changes with a scratch install.

## Stack

Python 3 standard library only (`install.py`, `scripts/release.py`) and Markdown.

## Architecture

- `kit/` is everything that ships: `AGENTS.md` and `context/` templates, the `feature`
  skill, agent prompts and MCP servers. Edit templates there.
- The root `AGENTS.md` (this file) and `context/` are this repo's own working context.
  They are never installed, so its history and current feature stay out of new projects.
- `install.py` renders `kit/` into each agent's native files; see the README's
  "Source layout" table.

## Database

## Deployment

## Git

**IMPORTANT:** Do not add AI attribution or co-author lines to commit messages.

## Warnings

Short, load-bearing warnings the agent should see on every session — most commonly a
dependency with breaking changes recent enough that the model's training data won't
reflect them. Leave this section empty until something actually needs flagging.

**Example pattern** — copy this block (uncommented, filled in) when needed:

```markdown
<!-- BEGIN:framework-agent-rules -->
### This is NOT the <Framework> you know

This version has breaking changes — APIs, conventions, and file structure may all
differ from your training data. Read the relevant guide in
`node_modules/<package>/docs/` (or the official docs) before writing any code.
Heed deprecation notices.
<!-- END:framework-agent-rules -->
```
