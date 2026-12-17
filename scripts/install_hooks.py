#!/usr/bin/env python3
"""Enable the versioned git hooks of this repository (.githooks/) and create the
private terms file (.git/private-terms.txt, never versioned) if it is missing."""
import subprocess
from pathlib import Path

root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, check=True, text=True).stdout.strip())
subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=root, check=True)
hook = root / ".githooks" / "pre-commit"
hook.chmod(hook.stat().st_mode | 0o111)
subprocess.run(["git", "update-index", "--chmod=+x", "--add", ".githooks/pre-commit"], cwd=root, check=False)
gitdir = Path(subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=root, capture_output=True, check=True, text=True).stdout.strip())
terms = gitdir / "private-terms.txt"
if not terms.exists():
    terms.write_text("# One term per line (company, person, domain...). Never committed.\n", encoding="utf-8")
print(f"Hooks enabled (core.hooksPath=.githooks). Private terms file: {terms}")
