---
name: "liasse-2033-a"
description: "Annexe 2033-A (bilan simplifié) : remplir chaque ligne (brut, amortissements et provisions, net, passif) à partir des soldes de comptes OpenERP, avec contrôle à l'actif = passif et au rapport Balance Sheet."
---

# liasse-2033-a – Bilan simplifié

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : soldes par compte (`liasse-rapports-openerp`), rapports, lots L1, L2, L4, L6, L7 (`liasse-donnees-ledger`). Comptes résolus par `compta-resolution-compte` ; montants en euros arrondis à l'unité à la fin (calcul exact avant). Valeurs absentes : `A_RENSEIGNER`.

## Lignes du formulaire (ordre de la liasse) et rattachement par défaut (familles du plan français, à confirmer par la mémoire projet)
**Actif** (colonnes : Brut | Amortissements et provisions | Net)
- Immobilisations incorporelles – Autres : brut 20* hors 201, 206, 207 (immobilisations en cours incluses) ; amortissements 280* + dépréciations 290*.
- Immobilisations corporelles : brut 21*, 22*, 23* ; amortissements 281* ; dépréciations 291*.
- Total I = somme des lignes d'actif immobilisé (y compris financières 26*, 27* si présentes).
- Stocks matières premières et approvisionnements : 31*, 32* ; marchandises 37* (autres lignes du formulaire).
- Créances – Autres : soldes **débiteurs** de 409*, 41*, 44* (TVA à récupérer), 46*, 4287*, hors comptes débités de la classe 40 pour le poste fournisseurs.
- Valeurs mobilières de placement : 50* et, selon le plan de la société, les comptes d'instruments de trésorerie et de jetons détenus (52*).
- Disponibilités : 51*, 53*, 54*.
- Charges constatées d'avance : 486*.
- Total II ; Total général I + II.
**Passif** (Net exercice clos)
- Capital social : 101* ; Primes 104* ; Écarts de réévaluation 105* ; Réserve légale 1061* ; Réserves réglementées 1062*/1063* ; autres réserves 1068* ; Report à nouveau 11* ; **Résultat de l'exercice** = résultat du P&L (jamais le solde du compte 12 avant affectation si non égal ; signaler l'écart) ; provisions réglementées 14*. Total I.
- Provisions pour risques et charges 15* (Total II).
- Dettes : Fournisseurs et comptes rattachés : soldes **créditeurs** de 40* ; Autres dettes (dont comptes courants d'associés) : créditeurs 42*, 43*, 44*, 455*, 46*, 47* ; produits constatés d'avance 487*. Total III.

Un compte au solde de sens contraire va au poste opposé (ex. fournisseur débiteur → créances). Les soldes sont ceux de **fin d'exercice, ouverture comprise**.

## Contrôles (tous obligatoires, résultats dans la sortie)
1. Total général actif = total général passif (net).
2. Total actif net = Σ des soldes d'actif du rapport Balance Sheet ; écart expliqué ligne par ligne.
3. Résultat de l'exercice du passif = résultat de 2033-B.
4. Immobilisations brutes et amortissements = totaux de 2033-C.
5. Pour chaque poste, la somme des comptes rattachés est listée (comptes, soldes) pour revue humaine.

## Sortie
`{"form":"2033-A","lines":[{"ref":"Immobilisations corporelles","brut":..,"amort_prov":..,"net":..,"comptes":[{code,libellé,solde}]}],"controls":{...},"anomalies":[...],"a_renseigner":[...]}`