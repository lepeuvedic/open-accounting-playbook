---
name: "liasse-2033-b"
description: "Annexe 2033-B (compte de résultat simplifié et résultat fiscal) : lignes de produits et de charges par comptes OpenERP, puis réintégrations, déductions, déficits antérieurs et résultat fiscal."
---

# liasse-2033-b – Compte de résultat simplifié et résultat fiscal

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : soldes par compte et rapport Profit and Loss (`liasse-rapports-openerp`), lots L3, L8 (`liasse-donnees-ledger`), paramètres fiscaux fournis par l'orchestrateur (mémoire projet, liasse N−1). Montants en euros arrondis à l'unité à la fin.

## A – Résultat comptable (lignes dans l'ordre du formulaire ; rattachement par défaut, familles du plan français à confirmer par la mémoire projet)
**Produits d'exploitation** : ventes de marchandises (707*, y compris livraisons intracommunautaires et export) ; production vendue – services (706*) ; total (I).
**Charges d'exploitation** : achats de marchandises (607*) ; variation de stock marchandises (6037*) ; achats de matières premières et approvisionnements (601*, 602*, 606*) ; variation de stock matières (6031*, 6032*) ; autres charges externes (604*, 605*, 61*, 62*) ; impôts, taxes et versements assimilés (63*), dont CFE/CVAE (635*) ; salaires et charges sociales (64*) ; dotations aux amortissements (681*) et aux provisions (6815*, 686*) ; autres charges (65*) ; total (II).
**Résultat d'exploitation** (I − II). Produits et charges divers : financiers (66*, 76*), exceptionnels (67*, 77*), impôts sur les bénéfices (69*, y compris 699* produits de report en arrière : montant net).
**Traitement des cessions d'immobilisations** : c'est un choix de présentation à reprendre de la liasse précédente (mémoire projet) : le prix de cession (775*) et la valeur nette comptable (675*) sont soit en exceptionnel, soit en ventes et achats de marchandises. Ne pas choisir : `A_CONFIRMER` si la mémoire projet est muette.
**Bénéfice ou perte** = produits − charges, égal au résultat du rapport Profit and Loss (contrôle).

## B – Résultat fiscal
1. Résultat comptable (bénéfice ou déficit).
2. **Réintégrations** : impôts et taxes non déductibles (impôt sur les sociétés 695*), amortissements non déductibles, amendes, fraction non déductible de charges, écart de valorisation de jetons non déductible (voir la mémoire projet), provisions non déductibles ; liste fournie par l'orchestrateur ; l'agent propose les candidats (comptes 6571*, 6578*, 695*, 4*) à valider.
3. **Déductions** : produit de report en arrière (699*), plus-values et produits non imposables, quote-part, etc.
4. Résultat fiscal avant imputation des déficits antérieurs = résultat comptable + réintégrations − déductions.
5. Déficits antérieurs imputés et déficit reporté en arrière : montants et dispositions à reprendre de la liasse N−1 et de la mémoire projet (jamais de calcul d'impôt par l'agent) ; sinon `A_RENSEIGNER`.
6. Résultat fiscal après imputation des déficits.

## Contrôles
Résultat = P&L ; total produits = Σ comptes 7* ; total charges = Σ comptes 6* ; CFE du formulaire = comptes de CFE (voir `cfe-avis-et-paiement`) ; 2033-A résultat identique. Chaque ligne cite ses comptes et soldes.

## Sortie
`{"form":"2033-B","produits":[..],"charges":[..],"resultat_exploitation":..,"resultat_comptable":..,"fiscal":{"reintegrations":[..],"deductions":[..],"avant_imputation":..,"deficits_imputes":..,"apres_imputation":..},"controls":{..},"a_confirmer":[..],"a_renseigner":[..]}`