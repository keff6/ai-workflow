# Changelog

All notable changes to this kit are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/) — see "Versioning & releases" in the README
for what counts as a breaking change.

Keep each release entry under 2,000 characters: it is pasted as-is into the marketplace
version changelog.

## [Unreleased]

### Added
- MIT `LICENSE`, keeping the copyright notice of the course repository the kit
  started from. The release zip now includes it.

## [0.1.1] - 2026-12-06

### Fixed
- New projects no longer receive the kit's own `HISTORY.md` entries. Templates now ship
  from `kit/AGENTS.md` and `kit/context/`; the repo-root copies are the kit's own working
  context. Installing into the kit's checkout skips them.

## [0.1.0] - 2026-12-06

First public release.

### Added
- `feature` skill: spec-driven lifecycle with `kickoff` (and `kickoff lite` for
  time-boxed work), `generate`, `load`, `start`, `test`, `review`, `explain` and
  `complete` actions.
- Five on-demand agents: `code-scanner`, `refactor-scanner` (TS/Node, Python, Go),
  `ui-reviewer` (Playwright), `architecture-reporter` and `code-tutor`.
- Steering and context files: `AGENTS.md`, `ai-interaction.md`, `coding-standards.md`,
  PRD, roadmap and spec templates, append-only `HISTORY.md`.
- `install.py`: one-line installer that renders the kit for Claude Code, Codex CLI,
  Cursor, GitHub Copilot (VS Code) and Gemini CLI, with optional Playwright MCP and
  merge-not-overwrite for config files.
- `install.py --version`; installs default to the matching release tag (`--ref master`
  for the latest development version).
