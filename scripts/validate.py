#!/usr/bin/env python3
"""Validate skills of the repository.

A skill is any directory containing a SKILL.md file. Checks:
  - SKILL.md starts with a YAML frontmatter block delimited by '---'
  - `name`: lowercase kebab-case, <= 64 chars, equal to the directory name,
    does not contain 'claude' or 'anthropic'
  - `description`: non-empty, <= 1024 chars, no angle brackets
  - no unknown frontmatter key
  - no symlink inside the skill

Usage:
  validate.py                  validate every skill under <repo>/skills
  validate.py PATH [PATH ...]  validate the given skill directories
Exit status: 0 if no error, 1 otherwise. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FORBIDDEN_IN_NAME = ("claude", "anthropic")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str | None]:
    """Minimal frontmatter parser (key: value, quoted values, indented continuations)."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, "SKILL.md must start with a '---' frontmatter line"
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, "frontmatter is not closed by a '---' line"
    data: dict[str, str] = {}
    key = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0] in " \t" and key is not None:
            data[key] = (data[key] + " " + raw.strip()).strip()
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw)
        if not m:
            return {}, f"cannot parse frontmatter line: {raw!r}"
        key, value = m.group(1), m.group(2).strip()
        if value in (">", "|", ">-", "|-"):
            value = ""
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key] = value
    return data, None


def validate_skill(skill_dir: Path) -> list[str]:
    """Return the list of error messages for one skill directory."""
    errors: list[str] = []
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return [f"{skill_dir}: SKILL.md missing"]
    fm, err = parse_frontmatter(md.read_text(encoding="utf-8"))
    if err:
        return [f"{md}: {err}"]
    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append(f"{md}: `name` missing")
    else:
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(f"{md}: `name` {name!r} must be kebab-case (a-z, 0-9, '-'), <= 64 chars")
        if any(w in name for w in FORBIDDEN_IN_NAME):
            errors.append(f"{md}: `name` {name!r} must not contain {FORBIDDEN_IN_NAME}")
        if name != skill_dir.name:
            errors.append(f"{md}: `name` {name!r} differs from directory name {skill_dir.name!r}")
    if not desc:
        errors.append(f"{md}: `description` missing or empty")
    else:
        if len(desc) > 1024:
            errors.append(f"{md}: `description` is {len(desc)} chars (max 1024)")
        if "<" in desc or ">" in desc:
            errors.append(f"{md}: `description` must not contain angle brackets")
    for k in fm:
        if k not in ALLOWED_KEYS:
            errors.append(f"{md}: unknown frontmatter key {k!r}")
    for p in skill_dir.rglob("*"):
        if p.is_symlink():
            errors.append(f"{p}: symlinks are not allowed in a skill")
    return errors


def find_skills(root: Path) -> list[Path]:
    """Every directory under root containing a SKILL.md, sorted."""
    return sorted(p.parent for p in root.rglob("SKILL.md"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path, help="skill directories (default: all under skills/)")
    args = ap.parse_args(argv)
    skills = [p.resolve() for p in args.paths] if args.paths else find_skills(REPO_ROOT / "skills")
    all_errors: list[str] = []
    for s in skills:
        errs = validate_skill(s)
        print(f"{'KO' if errs else 'OK'}  {s}")
        all_errors += errs
    for e in all_errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"{len(skills)} skill(s) checked, {len(all_errors)} error(s)")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
