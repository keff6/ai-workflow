# History

Append-only log of completed features, earliest to latest. Written by `/feature complete`.
Not imported into `AGENTS.md` on purpose: read it when you need to know why something
was built the way it was.

Entry format:

```markdown
## YYYY-MM-DD — <feature name>
- **What:** <what changed>
- **Why:** <reasoning>
- **Deviations from spec:** <confirmed changes, or "none">
```

## 2026-12-06 — Semantic versioning and releases
- **What:** Added SemVer starting at 0.1.0. `install.py` has a `VERSION` constant and a `--version` flag, and `--ref` now defaults to the matching `vX.Y.Z` tag instead of `master`. The feature skill's SKILL.md gained a `version:` frontmatter field. Added `CHANGELOG.md` (Keep a Changelog) and `scripts/release.py`, which bumps both version sources, dates the changelog section and builds `dist/ai-workflow-vX.Y.Z.zip` plus release notes, without committing or tagging. The README now has a "Versioning & releases" section defining major, minor and patch for the kit.
- **Why:** The kit may be listed on a skills marketplace; the one evaluated reads `version` from SKILL.md, requires increasing numeric versions that can't be changed after upload, and takes a changelog of up to 2,000 characters per version. Pinning installs to tags means users get a named release rather than whatever is on master. Starting at 0.x keeps room to change the workflow structure before committing to 1.0.0.
- **Deviations from spec:** No spec file; built from an approved plan. Open item: the marketplace ZIP contains only the `feature` skill, so how the listing presents the agents and installer is still undecided.

## 2026-12-06 — Ship clean templates from kit/
- **What:** Moved the shipped templates to `kit/AGENTS.md` and `kit/context/`; `install.py` now reads them from there (falling back to the repo root for refs from before this change). The root `AGENTS.md` and `context/` became this repo's own working context, and the root `AGENTS.md` was filled in with the kit's real commands, stack and layout. Installing into the kit's own checkout skips `AGENTS.md` and `context/`, even with `--force`.
- **Why:** The installer copied the root `context/` verbatim, so every new project started with this kit's own `HISTORY.md` entries. The root files were doing double duty as templates and as this repo's dogfooding context, and any drift (history, an in-progress `current-feature.md`) would leak into installs.
- **Deviations from spec:** No spec file; built from an approved plan. The fix only reaches default installs after the next release tag (0.1.1), since `--ref` defaults to `v0.1.0`.

## 2026-12-06 — MIT license
- **What:** Added a root `LICENSE` (MIT) with two copyright lines: Brad Traversy's, from the course repository the kit started from (aiblueprinthq/ai-blueprint), and the kit author's. The README's Acknowledgements now say the course-derived parts are used under MIT, and a `## License` section was added. `scripts/release.py` writes `LICENSE` into the release zip as `feature/LICENSE`.
- **Why:** The upstream repository is MIT, whose one condition is that its copyright and permission notice go with every copy or substantial portion. A credit line in the README didn't meet that, and with no license the kit itself was "all rights reserved", so nobody could legally reuse it. The marketplace zip ships the `feature` skill, likely a substantial portion, so the notice goes in it too.
- **Deviations from spec:** No spec file; built from an approved plan.
