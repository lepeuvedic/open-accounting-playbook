---
name: "liasse-donnees-ledger"
description: "Groupe 1 de la liasse : lectures ciblées du grand livre OpenERP (LEDGER) pour immobilisations, amortissements, cessions, provisions, TVA, capital et titres, au profit des annexes 2033-C à G."
---

# liasse-donnees-ledger (lecture seule)

Organisation, pagination et tri : `compta-outils-abstraits` et `openerp-ledger-query` (100 lignes par réponse, zones de pagination). Comptes : `compta-resolution-compte` (les préfixes ci-dessous sont des **familles du plan comptable français, à confirmer dans le plan de la société**, jamais des numéros définitifs). Un exercice, une société ; les dates de l'exercice viennent de `openerp-lookup` L5.

## Lots de lecture (agents en parallèle ; un agent par lot)

| Lot | Familles | Lecture | Alimente |
|---|---|---|---|
| L1 Immobilisations | 20*, 21*, 22*, 23*, 27* | totaux par compte (`totals`, group_by `account_id`) pour : solde d'ouverture (période d'ouverture), débits de l'exercice (augmentations), crédits (diminutions) ; puis `lines` des diminutions | 2033-C I, 2033-A |
| L2 Amortissements | 280*, 281*, 290*, 291*, 681* | totaux ouverture / crédits (dotations) / débits (reprises sur sorties) / solde | 2033-C II, 2033-A |
| L3 Cessions | 675*, 775*, 7752* et comptes d'amortissements débités | `lines` des cessions de l'exercice : valeur d'actif, amortissements cumulés, VNC, prix de cession, plus ou moins-value par bien | 2033-C III, 2033-B |
| L4 Provisions | 15*, 29*, 39*, 49*, 59*, 68*, 78* | totaux ouverture / dotations / reprises / solde par nature | 2033-D I |
| L5 TVA | familles TVA collectée (4457*) et TVA déductible sur biens et services (4456*, hors immobilisations) | totaux de l'exercice par compte ; vérifier que les comptes de TVA « sur factures non parvenues » et « à régulariser » sont exclus | 2033-D III |
| L6 Capital et associés | 101*, 1013*, 455*, 456*, 108* | lignes du capital par tiers (actionnaires), mouvements de capital de l'exercice | 2033-F, 2033-A |
| L7 Titres et participations | 26*, 27*, 50* | soldes, mouvements, tiers | 2033-G, 2033-A |
| L8 Ventes | 70* | total ventes de marchandises (707*), de services (706*), par pays si l'outil le donne | 2033-B, 2033-E |

## Sortie de chaque lot
JSON compact : comptes résolus (code, libellé, chemin parent), montants (ouverture, débits, crédits, solde), lignes détaillées seulement pour L3, et `truncated`/`next` des réponses paginées. Aucune interprétation fiscale : elle est faite par les skills `liasse-2033-*`.

## Contrôles
Soldes d'ouverture de l'exercice N = soldes de clôture de N−1 (comptes de bilan) ; Σ dotations aux amortissements des lots = comptes de dotation 681* ; Σ prix de cession = produit de cession ; tout écart est renvoyé tel quel dans `anomalies`.