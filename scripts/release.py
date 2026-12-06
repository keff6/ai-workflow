#!/usr/bin/env python3
"""Prepare a release of the ai-workflow kit.

Usage:
    python3 scripts/release.py <major|minor|patch|X.Y.Z> [--allow-dirty]

Bumps the version in install.py and the feature skill's SKILL.md, turns the CHANGELOG's
[Unreleased] section into the new release, and builds dist/ai-workflow-vX.Y.Z.zip for
the marketplace upload. It never commits, tags or pushes: it prints those commands for you.
"""

import argparse
import re
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = ROOT / "install.py"
SKILL_DIR = ROOT / "kit/skills/feature"
SKILL = SKILL_DIR / "SKILL.md"
CHANGELOG = ROOT / "CHANGELOG.md"
DIST = ROOT / "dist"
BRANCH = "master"
MARKETPLACE = "the marketplace"  # name it here once a listing is confirmed
MARKETPLACE_CHANGELOG_LIMIT = 2000  # max characters per version changelog

VERSION_RE = re.compile(r'^VERSION = "(\d+\.\d+\.\d+)"', re.M)
SKILL_VERSION_RE = re.compile(r"^version: .*$", re.M)
UNRELEASED_RE = re.compile(r"^## \[Unreleased\]\n(.*?)(?=^## \[|\Z)", re.M | re.S)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout.strip()


def next_version(current, bump):
    if re.fullmatch(r"\d+\.\d+\.\d+", bump):
        new = bump
    elif bump in ("major", "minor", "patch"):
        major, minor, patch = map(int, current.split("."))
        new = {"major": f"{major + 1}.0.0", "minor": f"{major}.{minor + 1}.0",
               "patch": f"{major}.{minor}.{patch + 1}"}[bump]
    else:
        sys.exit(f"error: expected major, minor, patch or X.Y.Z, got {bump!r}")
    if tuple(map(int, new.split("."))) <= tuple(map(int, current.split("."))):
        sys.exit(f"error: {new} is not higher than the current version {current}")
    return new


def check_repo():
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch != BRANCH:
        sys.exit(f"error: releases are cut from {BRANCH}, you are on {branch}")
    if git("status", "--porcelain"):
        sys.exit("error: working tree is not clean (commit or stash first, or pass --allow-dirty)")


def bump_files(current, new):
    text = INSTALLER.read_text()
    INSTALLER.write_text(VERSION_RE.sub(f'VERSION = "{new}"', text, count=1))

    text = SKILL.read_text()
    if not SKILL_VERSION_RE.search(text):
        sys.exit(f"error: no 'version:' line in {SKILL.relative_to(ROOT)} frontmatter")
    SKILL.write_text(SKILL_VERSION_RE.sub(f"version: {new}", text, count=1))


def roll_changelog(new):
    """Move [Unreleased] into a dated [new] section; return that section's body."""
    text = CHANGELOG.read_text()
    match = UNRELEASED_RE.search(text)
    if not match:
        sys.exit("error: CHANGELOG.md has no '## [Unreleased]' section")
    body = match.group(1).strip()
    if not body:
        sys.exit("error: the [Unreleased] section of CHANGELOG.md is empty — describe the release first")
    if len(body) > MARKETPLACE_CHANGELOG_LIMIT:
        sys.exit(f"error: release notes are {len(body)} characters; {MARKETPLACE} allows {MARKETPLACE_CHANGELOG_LIMIT}")
    section = f"## [Unreleased]\n\n## [{new}] - {date.today().isoformat()}\n\n{body}\n\n"
    CHANGELOG.write_text(text[:match.start()] + section + text[match.end():])
    return body


def build_zip(new):
    """Zip the feature skill folder (what the marketplace lists) under a single top-level folder."""
    DIST.mkdir(exist_ok=True)
    out = DIST / f"ai-workflow-v{new}.zip"
    files = git("ls-files", str(SKILL_DIR.relative_to(ROOT))).splitlines()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in files:
            zf.write(ROOT / rel, Path("feature") / Path(rel).relative_to(SKILL_DIR.relative_to(ROOT)))
        zf.write(ROOT / "LICENSE", Path("feature") / "LICENSE")
    return out, len(files)


def main():
    parser = argparse.ArgumentParser(description="Prepare an ai-workflow release.")
    parser.add_argument("bump", help="major, minor, patch, or an explicit X.Y.Z")
    parser.add_argument("--allow-dirty", action="store_true",
                        help="skip the branch and clean-tree checks (for trying the script out)")
    args = parser.parse_args()

    if not args.allow_dirty:
        check_repo()
    match = VERSION_RE.search(INSTALLER.read_text())
    if not match:
        sys.exit("error: no VERSION = \"X.Y.Z\" line in install.py")
    current = match.group(1)
    new = next_version(current, args.bump)
    tag = f"v{new}"
    if git("tag", "--list", tag):
        sys.exit(f"error: tag {tag} already exists")

    notes = roll_changelog(new)
    bump_files(current, new)
    archive, count = build_zip(new)
    notes_file = DIST / f"RELEASE_NOTES-{tag}.md"
    notes_file.write_text(notes + "\n")

    print(f"Prepared {tag} (was v{current}):")
    print("  updated install.py, kit/skills/feature/SKILL.md, CHANGELOG.md")
    print(f"  built {archive.relative_to(ROOT)} ({count} files) and {notes_file.relative_to(ROOT)}\n")
    print("Review the diff, then:")
    print("  git add install.py kit/skills/feature/SKILL.md CHANGELOG.md")
    print(f'  git commit -m "chore(release): {tag}"')
    print(f'  git tag -a {tag} -m "{tag}"')
    print(f"  git push origin {BRANCH} {tag}")
    print(f"  gh release create {tag} {archive.relative_to(ROOT)} --title {tag} "
          f"--notes-file {notes_file.relative_to(ROOT)}   # optional\n")
    print(f"Then upload {archive.relative_to(ROOT)} to {MARKETPLACE} as version {new} with this changelog:\n")
    print(notes)


if __name__ == "__main__":
    main()
