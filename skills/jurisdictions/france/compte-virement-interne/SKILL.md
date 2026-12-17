---
name: "compte-virement-interne"
description: "Résoudre la paire de comptes de virements internes 58x000 / 58x001 d'un actif donné (côté euro et côté actif), en validant le code d'actif et la devise secondaire."
---

# Comptes de virements internes (famille 58)

Une seule question : **quelle est la paire de comptes de liaison 58 de cet actif ?**

## Forme des comptes
`58` + chiffre de l'actif (position 3) + `00` + `0` (côté euro) ou `1` (côté actif) : six chiffres exactement. Le chiffre de l'actif est le chiffre des unités de son code à deux chiffres. Exemple : code 04 donne 584000 et 584001.
- Code supérieur à 09 (code 10 par exemple) : ce schéma ne peut pas le porter, rendre `NON PRÉVU`.
- Stablecoin libellé en euro (code 02) : pas de paire, ses mouvements sont en euros ; rendre `NON APPLICABLE`.
- Si le compte construit n'a pas six chiffres, c'est une erreur de la skill : ne rien proposer.

## Le principe de la paire
Les deux comptes se compensent exactement en euro à la clôture :
- côté euro (suffixe `000`) : écritures du journal MISC, **sans devise** ;
- côté actif (suffixe `001`) : écritures du journal spécialisé de l'actif, avec la **devise secondaire** de l'actif.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- résultat de `compte-actif-identifier` (actif et code). Si `NON APPLICABLE`, le renvoyer tel quel sans interroger OpenERP ;
- le côté demandé : `euro`, `actif` ou `les deux`.

## Procédure
1. Construire les codes attendus.
2. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","58%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
3. Retrouver les deux comptes par libellé (« Virements internes EUR-<actif> ») et par devise.
4. Appliquer la validation.

## Validation (obligatoire)
- **Chiffre** : lu sur chacun des deux comptes, il doit correspondre au code du registre pour l'actif.
- **Libellé** : il doit désigner le même actif.
- **Devise secondaire** : présente sur le côté actif et égale à celle de l'actif ; absente du côté euro.
- Les deux comptes doivent exister : un seul des deux est `PAIRE INCOMPLÈTE`, aucun des deux est `ABSENT`.
- Compte obsolète (selon sa `note`) : jamais retenu, rendre `OBSOLÈTE`.
- Toute contradiction → `ANOMALIE`, sans choix silencieux.

## Sortie
Code, id, nom, devise pour chaque côté demandé, chiffre lu et attendu. Statuts : `ABSENT`, `NON PRÉVU`, `AMBIGU`, `PAIRE INCOMPLÈTE`, `ANOMALIE`, `OBSOLÈTE`, `NON APPLICABLE`.

## Règles
- Ne jamais déduire le code d'un actif à partir d'un autre.
- Ne jamais créer de compte ; proposer seulement les codes attendus, à valider.
- Source de vérité : plan comptable OpenERP. Si OpenERP est inaccessible, le dire et diagnostiquer.