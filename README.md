# Open Accounting Playbook

Open accounting procedures for AI agents, designed to be inspected, corrected and maintained by the people who use them.

An open collection of procedures ("skills") that let an AI agent keep the books of a small company, under human oversight.

> Status: preliminary. The current set of skills can reliably automate invoice data entry and invoice-payment reconciliation. Partial support of end of year operations (see [docs/roadmap.md](docs/roadmap.md)).

Français : [README.fr.md](README.fr.md)

## Repository layout

| Path | Purpose |
|---|---|
| `docs/` | Philosophy, architecture, accounting principles, human oversight, roadmap |
| `skills/` | The skills themselves (`SKILL.md` + resources). Classification pending |
| `examples/` | A fictitious company with inputs, expected outputs and a walkthrough |
| `tests/` | Tests |
| `scripts/` | `validate.py` (checks skills), `package.py` (builds `.skill` archives) |

## Tooling

```
python3 scripts/validate.py            # validate every skill under skills/
python3 scripts/package.py --all       # build dist/<skill-name>.skill for each skill
python3 scripts/package.py skills/<path>/<skill-name> -o dist
```

A `.skill` file is a zip archive containing the skill's `SKILL.md` and its resources, under a single top-level folder named after the skill. Both scripts use the Python standard library only.

## License

Provisional: skills and code under MPL-2.0, documentation under CC BY-SA 4.0. See [LICENSE](LICENSE) for the scope of each.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
