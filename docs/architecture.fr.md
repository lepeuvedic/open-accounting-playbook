# Architecture

Brouillon.

## Couches (telles que disposées dans `skills/`)

- `accounting/` : procédures indépendantes de l'outil et de la juridiction.
- `jurisdictions/` : règles propres à une juridiction (par ex. `france/`).
- `integrations/` : liaisons avec des outils concrets (par ex. `openerp/`, `qonto/`).

## Contrainte de conception des intégrations

Les intégrations d'outils doivent converger vers une sémantique et une syntaxe unifiées qui correspondent exactement à des outils génériques, de sorte qu'un skill comptable renvoie à une opération abstraite et qu'une intégration ne fournisse que sa liaison. La classification de `skills/` doit être conçue autour de cette contrainte avant d'écrire le moindre skill.
