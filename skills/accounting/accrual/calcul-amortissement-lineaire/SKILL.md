---
name: "calcul-amortissement-lineaire"
description: Calculer un tableau d'amortissement linéaire prorata temporis (date de mise en service, durée en mois, montant) avec dotations alignées sur les clôtures. À utiliser pour créer ou corriger une fiche d'actif OpenERP.
---

# Calcul d'amortissement linéaire

Le tableau d'amortissement d'OpenERP n'est qu'un outil et se trompe quand l'exercice ne finit pas au 31/12. Ne pas s'y fier : calculer avec le programme, puis reporter les lignes.

## Paramètres

| Paramètre | Source |
|---|---|
| Date de mise en service (AAAA-MM-JJ) | Note de la fiche d'actif ou décision de l'utilisateur. La date d'achat n'est un repli que si l'utilisateur l'a accepté ; sinon la demander avant de créer ou de modifier quoi que ce soit : un bien acheté peut être mis en service bien plus tard. |
| Durée en mois (fractions admises, ex. 55,24) | Fiche d'actif ou décision de l'utilisateur |
| Montant à amortir | Valeur d'achat HT de la facture (source de vérité : Qonto ou dossier Comptabilité) |
| `--cloture MM-JJ` (option) | Fin d'exercice, lue dans OpenERP (périodes et exercices) ; 12-31 par défaut |

## Utilisation

```
python3 scripts/amortissement.py 2022-02-02 55,24 36.66 --cloture 03-31
```

Le programme calcule en mois (année de 12 mois de 30 jours) : tous les exercices complets ont la même dotation, années bissextiles ou non. Il calcule pour 1 € (fractions exactes), puis applique le montant comme facteur d'échelle. L'arrondi au centime porte sur le cumul : la somme des dotations est exactement le montant. Sortie : clôture, jours (base 360), part de 1 €, dotation, cumul, VNC.

Formule : linéaire prorata temporis (mois de 30 jours), PCG art. 214-9 et 214-13. Applicable à un bien de valeur résiduelle nulle ou négligeable dont la durée d'utilisation est déterminable.

## Règles

- Chaque dotation est passée à la date de clôture de l'exercice, jamais à une date anniversaire.
- Date de mise en service : si elle diffère de la date d'achat sans franchir de clôture, on ne fait pas d'amortissement en cours. Noter la date de mise en service dans le champ note de la fiche d'actif.
- Écritures déjà passées : elles priment. Ne pas les modifier pour suivre le calcul ; si l'utilisateur veut conserver les montants amortis, tronquer la table quand le prix d'achat est amorti (durée « bâtarde »).
- Reporter les lignes dans la fiche (date de clôture, montant, valeur restante) ; ne pas relancer « Calculer » dans OpenERP.
- Contrôler la somme des dotations et la VNC finale (0) avec le programme avant toute écriture dans OpenERP.
- Pas de rattrapage des exercices clos : la première dotation est celle de la première clôture qui suit la mise en service retenue. Si la mise en service réelle est antérieure à des exercices déjà clos, demander à l'utilisateur s'il veut les rattraper ou retenir par simplification le début d'un exercice ouvert, et noter ce choix dans la fiche.
- Une ligne qui n'est pas à une date de clôture (date d'achat, date de mise en service, anniversaire) n'est jamais une dotation. Personne n'a besoin de la valeur comptable à la date d'achat : le tableau ne contient que des clôtures.

## Créer ou modifier une fiche d'actif : le tableau automatique

OpenERP génère seul un tableau d'amortissement dès que la fiche est créée ou que ses champs de méthode sont modifiés (durée, périodicité, prorata, date d'achat, valeur). Ce tableau part de la date d'achat, avance par dates anniversaires, et ses lignes sont plausibles : une dotation partielle à la date d'achat, puis des dotations pleines à chaque anniversaire. Il ne respecte ni les clôtures ni la mise en service, et il est faux dans tous les cas où l'exercice ne coïncide pas avec l'année d'achat. Laissé en place, il est repris tel quel dans la comptabilité.

À chaque création ou modification d'une fiche, sans exception :

1. Fixer la date de mise en service, la durée et la décision sur les exercices clos avec l'utilisateur, avant de créer la fiche.
2. Lancer le programme, contrôler la somme et la VNC finale.
3. Créer ou modifier la fiche, puis **relire immédiatement** `depreciation_line_ids` de la fiche : ne jamais supposer qu'elle est vide, ne jamais annoncer « aucune ligne » sans l'avoir lu.
4. Supprimer toutes les lignes générées qui n'ont pas d'écriture comptable (`move_id` vide). Ne jamais toucher aux lignes qui ont une écriture : elles priment.
5. Créer les lignes issues du programme, une par clôture : `asset_id`, `name` (« id/n »), `sequence`, `depreciation_date` (la clôture), `amount` (la dotation), `depreciated_value` (cumul avant la ligne), `remaining_value` (valeur restante après la ligne).
6. Relire le tableau : toutes les dates sont des clôtures, la somme des dotations égale le montant, la dernière valeur restante est 0. Écrire la date de mise en service, la durée et le choix sur les exercices clos dans la note de la fiche (lire la note, la modifier, la réécrire).
