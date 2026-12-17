# Security policy

Draft. To be completed before publication (reporting channel, supported versions).

Principles:

- Never commit real accounting data, bank data, credentials or tokens, including in `examples/`.
- Skills must not embed secrets; credentials are supplied by the execution environment.
- Skills that write to an accounting system must describe the human approval required before irreversible actions (see [docs/human-oversight.md](docs/human-oversight.md)).
