#!/usr/bin/env python3
"""Refuse a commit whose staged diff contains secrets or private information.

Only the lines ADDED by the commit are scanned (plus the names of staged files).
Three families of findings:
  - secrets: private keys, API tokens, passwords, credentials in URLs;
  - personal or company identifiers: e-mail addresses, IBAN, SIREN/SIRET,
    VAT numbers, home directories with a user name;
  - private terms: names of companies, people, domains... listed in a file that
    is NEVER versioned (see below), so that this public script stays generic.

Private terms file (one term per line, case-insensitive, '#' for comments).
Looked up, in order, at:
  1. $PLAYBOOK_PRIVATE_TERMS
  2. <git dir>/private-terms.txt     (inside .git/, never committed)

A line can be exempted with the marker "allow-private" in a comment on that line.
A false positive on an e-mail domain can be fixed in ALLOWED_EMAIL_DOMAINS.
A private term that is a bare number whose digit sum is a multiple of 3 (3, 6 or 9 after
reduction) is a pseudonym and is ignored.
Under skills/suppliers/<name>/, an e-mail address whose domain contains a distinctive
word of <name>, and a private term contained in <name>, are accepted.

Usage:
  check_diff.py            scan the staged diff (git diff --cached)
  check_diff.py --all      scan every tracked file (audit of the current tree)
Exit status: 0 if clean, 1 if findings. Standard library only.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ALLOW_MARKER = "allow-private"
ALLOWED_EMAIL_DOMAINS = {"example.com", "example.org", "example.net", "users.noreply.github.com", "anthropic.com"}
SELF = "scripts/check_diff.py"
# Under skills/suppliers/<name>/, e-mail addresses and names are allowed when they match <name>.
# These words of <name> say nothing about the supplier and are ignored for the match.
SUPPLIER_GENERIC_WORDS = {"invoice", "invoices", "facture", "factures", "abonnements", "abonnement",
                          "receipt", "receipts", "the", "des", "and"}
# Obviously fictitious identifiers (spaces ignored) that may appear in examples.
PLACEHOLDER_IDENTIFIERS = ("FR12345678901",)
# Files whose content is public by design (the copyright holder's name is meant to appear).
EXEMPT_PATHS = {"LICENSE"}

RISKY_FILENAMES = re.compile(
    r"(^|/)(\.env(\..*)?|id_rsa|id_ed25519|.*\.(pem|key|p12|pfx|jks|kdbx|dump|sql|bak|sqlite3?|jsonl|har))$",
    re.IGNORECASE,
)

# (name, regex). Patterns are assembled so that this file does not match itself.
SECRET_RULES = [
    ("private key block", re.compile("-----BEGIN [A-Z ]*PRIV" + "ATE KEY-----")),
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b")),
    ("Anthropic/OpenAI key", re.compile(r"\bsk-(ant-)?[A-Za-z0-9_\-]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("JSON Web Token", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}")),
    ("credentials in URL", re.compile(r"\b[a-z][a-z0-9+.\-]*://[^/\s:@]+:[^/\s:@]+@[^/\s]+", re.IGNORECASE)),
    (
        "secret assignment",
        re.compile(
            r"""(?ix)\b(api[_-]?key|secret|token|passw(?:or)?d|pwd|passphrase|client[_-]?secret)\b
                ["']?\s*[:=]\s*["']?(?!\s*(?:<|\$|\{|%|\*|x{3,}|your|changeme|example|none|null|true|false))
                [A-Za-z0-9/+_\-.=!@#$%^&*]{12,}"""
        ),
    ),
]

IDENTIFIER_RULES = [
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,4})?\b")),
    ("French VAT number", re.compile(r"\bFR[ ]?[0-9A-Z]{2}[ ]?\d{9}\b")),
    ("SIREN/SIRET", re.compile(r"(?i)\bSIRE[NT]\b\D{0,15}\d[\d ]{8,16}\d")),
    ("Windows user directory", re.compile(r"(?i)\b[A-Z]:[\\/]+Users[\\/]+(?!Public\b|Default\b|<|\{|%|\$|username\b|user\b|you\b)[^\\/\s\"'<>|*?]+")),
    ("POSIX home directory", re.compile(r"(?:/home|/Users)/(?!<|\{|\$|user\b|username\b|you\b)[a-z][a-z0-9._-]{1,30}/")),
]
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@([A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+)\b")

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def git(*args: str) -> str:
    out = subprocess.run(["git", *args], capture_output=True, check=True)
    return out.stdout.decode("utf-8", errors="replace")


def load_private_terms() -> list[str]:
    candidates = []
    if os.environ.get("PLAYBOOK_PRIVATE_TERMS"):
        candidates.append(Path(os.environ["PLAYBOOK_PRIVATE_TERMS"]))
    try:
        candidates.append(Path(git("rev-parse", "--absolute-git-dir").strip()) / "private-terms.txt")
    except subprocess.CalledProcessError:
        pass
    terms: list[str] = []
    for path in candidates:
        if path.is_file():
            for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
                term = raw.strip()
                if term and not term.startswith("#"):
                    terms.append(term)
    return terms


def is_pseudonym(term: str) -> bool:
    """A number whose digit sum reduces to 3, 6 or 9 (i.e. is a multiple of 3) is a pseudonym, not private data."""
    digits = re.sub(r"\D", "", term)
    return bool(digits) and sum(map(int, digits)) % 3 == 0 and re.fullmatch(r"[\d\s./-]+", term) is not None


def supplier_slug(path: str) -> str | None:
    """Normalized name of the supplier skill directory for skills/suppliers/<name>/..., else None."""
    parts = path.replace("\\", "/").split("/")
    for i, p in enumerate(parts[:-2]):
        if p == "suppliers" and i > 0 and parts[i - 1] == "skills":
            return re.sub(r"[^a-z0-9]", "", parts[i + 1].lower())
    return None


def supplier_tokens(path: str) -> set[str]:
    """Distinctive words of the supplier directory name (generic words dropped)."""
    parts = path.replace("\\", "/").split("/")
    for i, p in enumerate(parts[:-2]):
        if p == "suppliers" and i > 0 and parts[i - 1] == "skills":
            words = re.split(r"[^a-z0-9]+", parts[i + 1].lower())
            return {w for w in words if len(w) >= 3 and w not in SUPPLIER_GENERIC_WORDS}
    return set()


def scan_line(text: str, private_terms: list[str], path: str = "") -> list[str]:
    if ALLOW_MARKER in text:
        return []
    for ph in PLACEHOLDER_IDENTIFIERS:
        text = re.sub(r"\s*".join(map(re.escape, ph)), "<placeholder>", text)
    found = [name for name, rx in SECRET_RULES + IDENTIFIER_RULES if rx.search(text)]
    tokens = supplier_tokens(path)
    slug = supplier_slug(path)
    for m in EMAIL_RE.finditer(text):
        domain = m.group(1).lower()
        if any(domain == d or domain.endswith("." + d) for d in ALLOWED_EMAIL_DOMAINS):
            continue
        # In a supplier skill, an address is allowed if its domain matches the supplier name.
        if any(t in domain.replace("-", "") for t in tokens):
            continue
        found.append("e-mail address")
        break
    lowered = text.lower()
    for term in private_terms:
        t = term.lower()
        if is_pseudonym(term):
            continue
        if t not in lowered:
            continue
        # In a supplier skill, the supplier's own name is allowed.
        if slug and re.sub(r"[^a-z0-9]", "", t) and re.sub(r"[^a-z0-9]", "", t) in slug:
            continue
        found.append("private term")
        break
    return found


def added_lines_from_diff(diff: str):
    """Yield (path, line number, text) for every added line of a unified diff."""
    path, lineno = None, 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            m = HUNK_RE.match(raw)
            lineno = int(m.group(1)) if m else 0
        elif raw.startswith("+") and path is not None:
            yield path, lineno, raw[1:]
            lineno += 1


def all_tracked_lines():
    for path in git("ls-files", "-z").split("\0"):
        if not path:
            continue
        try:
            content = Path(path).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(content.splitlines(), 1):
            yield path, n, line


def main(argv: list[str]) -> int:
    audit = "--all" in argv
    private_terms = load_private_terms()
    findings: list[str] = []

    if audit:
        names = [p for p in git("ls-files", "-z").split("\0") if p]
        lines = all_tracked_lines()
    else:
        names = [p for p in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0") if p]
        lines = added_lines_from_diff(git("diff", "--cached", "-U0", "--no-color", "--no-ext-diff", "--diff-filter=ACMR"))

    for name in names:
        if RISKY_FILENAMES.search(name.replace("\\", "/")):
            findings.append(f"{name}: file type that usually holds private data (key, dump, env, export)")

    for path, lineno, text in lines:
        if path == SELF or path in EXEMPT_PATHS:
            continue
        for kind in scan_line(text, private_terms, path):
            # Never echo the matched text: it may be the secret itself.
            findings.append(f"{path}:{lineno}: {kind}")

    if not private_terms:
        print("check_diff: note: no private terms file found (.git/private-terms.txt); "
              "company and person names are not checked.", file=sys.stderr)

    if findings:
        print("Commit refused: the staged changes contain private or secret information.", file=sys.stderr)
        for f in findings:
            print("  " + f, file=sys.stderr)
        print(f"Remove it, or add '{ALLOW_MARKER}' in a comment on a line that is a false positive. "
              "(Do not use --no-verify to get around this.)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
