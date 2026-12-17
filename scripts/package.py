#!/usr/bin/env python3
"""Package skills into .skill files.

A .skill file is a zip archive holding the skill's SKILL.md and all its
resources (references/, scripts/, assets/, ...) under ONE top-level folder
named after the skill:

    my-skill.skill
    └── my-skill/
        ├── SKILL.md
        └── references/...

The skill is validated first (see validate.py); packaging is refused on error.
The archive is deterministic (sorted entries, fixed timestamps), so the same
sources always give the same bytes. Standard library only.

Usage:
  package.py SKILL_DIR [SKILL_DIR ...] [-o OUTDIR]
  package.py --all [-o OUTDIR]        every skill found under <repo>/skills
Default OUTDIR: <repo>/dist
"""
from __future__ import annotations

import argparse
import stat
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_NAMES = {".gitkeep", ".DS_Store", "Thumbs.db"}
EXCLUDED_DIRS = {"__pycache__", ".git"}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def collect_files(skill_dir: Path) -> list[Path]:
    """SKILL.md first, then every other file, sorted; housekeeping files excluded."""
    files = []
    for p in sorted(skill_dir.rglob("*")):
        rel = p.relative_to(skill_dir)
        if not p.is_file():
            continue
        if EXCLUDED_NAMES & {p.name} or EXCLUDED_DIRS & set(rel.parts) or p.suffix == ".pyc":
            continue
        files.append(p)
    files.sort(key=lambda p: (p.relative_to(skill_dir).as_posix() != "SKILL.md",
                              p.relative_to(skill_dir).as_posix()))
    return files


def package_skill(skill_dir: Path, outdir: Path) -> Path:
    skill_dir = skill_dir.resolve()
    errors = validate.validate_skill(skill_dir)
    if errors:
        raise SystemExit("\n".join(["Validation failed:"] + errors))
    name = skill_dir.name
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / f"{name}.skill"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in collect_files(skill_dir):
            arcname = f"{name}/{p.relative_to(skill_dir).as_posix()}"
            info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            executable = p.stat().st_mode & stat.S_IXUSR
            info.external_attr = (0o755 if executable else 0o644) << 16
            z.writestr(info, p.read_bytes())
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*", type=Path, help="skill directories to package")
    ap.add_argument("--all", action="store_true", help="package every skill under skills/")
    ap.add_argument("-o", "--output", type=Path, default=REPO_ROOT / "dist", help="output directory")
    args = ap.parse_args(argv)
    if args.all == bool(args.skills):
        ap.error("give either skill directories or --all")
    dirs = validate.find_skills(REPO_ROOT / "skills") if args.all else args.skills
    if not dirs:
        print("No skill found.")
        return 0
    seen: dict[str, Path] = {}
    for d in dirs:
        n = d.resolve().name
        if n in seen:
            raise SystemExit(f"Duplicate skill name {n!r}: {seen[n]} and {d}")
        seen[n] = d
    for d in dirs:
        out = package_skill(d, args.output)
        with zipfile.ZipFile(out) as z:
            n = len(z.namelist())
        print(f"{out}  ({n} file(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
