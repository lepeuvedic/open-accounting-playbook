# Architecture

Draft.

## Layers (as laid out in `skills/`)

- `accounting/`: tool-independent, jurisdiction-independent procedures.
- `jurisdictions/`: jurisdiction-specific rules (e.g. `france/`).
- `integrations/`: bindings to concrete tools (e.g. `openerp/`, `qonto/`).

## Design constraint on integrations

Tool integrations must converge on a unified semantics and syntax that map exactly onto generic tools, so that an accounting skill refers to an abstract operation and an integration only supplies its binding. The classification of `skills/` is to be designed around this constraint before any skill is written.
