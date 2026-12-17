# Open Accounting Playbook

*Open accounting procedures for AI agents, designed to be inspected, corrected and maintained by the people who use them.*

Collection ouverte de procédures (« skills ») permettant à un agent IA de tenir la comptabilité d'une petite société, sous supervision humaine.

> Statut : préliminaire. Un premier jeu de skills permet d'automatiser des tâches de saisie (voir [docs/roadmap.md](docs/roadmap.md)).

English: [README.md](README.md)

## Organisation du dépôt

| Chemin | Rôle |
|---|---|
| `docs/` | Philosophie, architecture, principes comptables, supervision humaine, feuille de route |
| `skills/` | Les skills (`SKILL.md` + ressources). Classement à définir |
| `examples/` | Une société fictive : entrées, sorties attendues, déroulé pas à pas |
| `tests/` | Tests |
| `scripts/` | `validate.py` (contrôle des skills), `package.py` (construction des archives `.skill`) |

## Outils

```
python3 scripts/validate.py            # valide tous les skills sous skills/
python3 scripts/package.py --all       # construit dist/<nom-du-skill>.skill pour chaque skill
python3 scripts/package.py skills/<chemin>/<nom-du-skill> -o dist
```

Un fichier `.skill` est une archive zip contenant le `SKILL.md` du skill et ses ressources, sous un unique dossier racine portant le nom du skill. Les deux scripts n'utilisent que la bibliothèque standard Python.

## Licence

Provisoire : skills et code sous MPL-2.0, documentation sous CC BY-SA 4.0. Voir [LICENSE](LICENSE) pour le périmètre de chacune.

## Contribuer et sécurité

Voir [CONTRIBUTING.md](CONTRIBUTING.md) et [SECURITY.md](SECURITY.md).
