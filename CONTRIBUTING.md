# Contributing

Draft. Rules already fixed:

- Skills are generic and shareable: no personal data, no company-specific identifiers, no credentials, no logins. Anything specific lives in the user's own private memory or configuration, which a skill may refer to by role, never by value.
- Every skill has a `SKILL.md` with YAML frontmatter (`name`, `description`). `name` is lowercase kebab-case and equals the folder name.
- Run `python3 scripts/validate.py` before submitting.
- Examples use fictitious data only.
- Run `python3 scripts/install_hooks.py` once after cloning. It enables a pre-commit hook (`scripts/check_diff.py`) that refuses a commit whose added lines contain secrets, e-mail addresses, IBAN, SIREN/SIRET, VAT numbers, user directories, or any term listed in `.git/private-terms.txt` (one term per line, never versioned). Mark a false positive with `allow-private` in a comment on the line.
