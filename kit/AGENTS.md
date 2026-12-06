# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI)
working in this repository. This is the single source of project instructions; tool
specific files (e.g. `CLAUDE.md`) only point here.

## <Project Name>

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
# npm run dev        # <fill in: start dev server>
# npm run build      # <fill in: production build>
# npm run lint       # <fill in: lint>
# npm run typecheck  # <fill in: e.g. tsc --noEmit>
# npm test           # <fill in: test runner>
```

## Stack

## Architecture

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
