---
name: "liasse-2033-c"
description: "Annexe 2033-C : tableaux des immobilisations, des amortissements et des plus-values et moins-values de cession d'un exercice, à partir des lectures OpenERP L1, L2 et L3."
---

# liasse-2033-c – Immobilisations, amortissements, plus-values et moins-values

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : lots L1, L2, L3 de `liasse-donnees-ledger`. Comptes à résoudre par `compta-resolution-compte`. Rappel de la règle du projet sur les amortissements : l'outil OpenERP de tableau d'amortissement est bugué hors exercice au 31/12 ; priorité aux montants effectivement amortis dans les écritures (mémoire projet).

## I – Immobilisations (colonnes : valeur brute début | augmentations | diminutions | valeur brute fin | réévaluation légale | valeur d'origine fin)
Lignes dans l'ordre du formulaire : incorporelles autres ; corporelles : installations techniques, matériel et outillage industriels ; autres immobilisations corporelles ; total. Rattachement par regroupement de comptes (familles du plan, à confirmer) : incorporelles 20* ; installations, matériel et outillage 215* ; autres corporelles 21* hors 215*, 22*, 23* selon la nature.
- Début = soldes d'ouverture ; augmentations = débits de l'exercice hors ouverture ; diminutions = crédits de l'exercice hors ouverture (cessions, sorties) ; fin = solde de fin. **Contrôle** : début + augmentations − diminutions = fin.
- Les immobilisations en cours (23*) sont rattachées à la ligne du bien futur (incorporelles ou corporelles) : suivre le choix précédent (mémoire projet).

## II – Amortissements (début | dotations | diminutions | fin)
Mêmes lignes ; comptes 280*, 281* ; dotations = crédits de l'exercice sur ces comptes ; diminutions = amortissements des biens sortis (débits). **Contrôle** : début + dotations − diminutions = fin ; dotations = débit des comptes 681* de l'exercice ; total II ≤ total brut I.

## III – Plus-values et moins-values de cession
Une ligne par bien ou groupe cédé (nature, valeur d'actif, amortissements, valeur résiduelle, prix de cession) à partir de L3 : écritures des comptes de sortie (675*) et de produit de cession (775*) liées par le numéro d'écriture ou la référence ; plus ou moins-value = prix − valeur résiduelle. **Contrôle** : Σ valeurs d'actif des lignes = diminutions du I ; Σ amortissements des lignes = diminutions du II ; Σ prix de cession = produit de cession de 2033-B.

## Sortie
`{"form":"2033-C","I":[..],"II":[..],"III":[{nature,valeur_actif,amortissements,valeur_residuelle,prix_cession,plus_moins_value,ecritures:[..]}],"controls":{..},"anomalies":[..],"a_renseigner":[..]}`