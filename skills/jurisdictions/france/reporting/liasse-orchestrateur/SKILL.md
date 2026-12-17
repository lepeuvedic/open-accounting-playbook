---
name: "liasse-orchestrateur"
description: "Orchestrer la liasse fiscale BIC IS d'un exercice : collecte OpenERP (groupe 1), annexes 2033-A à G remplies en parallèle par des agents (groupe 2), puis document markdown correspondant point à point à la liasse."
---

# liasse-orchestrateur

Organisation : `compta-outils-abstraits`. Aucune écriture comptable : la liasse est un document ; aucune clôture d'exercice. Société et exercice demandés à l'utilisateur s'ils manquent (vérifier la société Qonto connectée et la société OpenERP). Échéances : 3,5 mois après la clôture (mémoire projet) ; ne pas supposer la date limite de dépôt, la lire sur la liasse N−1 ou la notice.

## Préconditions (contrôle avant tout travail)
1. La liasse de l'exercice précédent est disponible (structure, valeurs N−1, choix de présentation).
2. L'exercice est fermé comptablement : écritures de clôture passées (amortissements, FNP, FAE, charges et produits constatés d'avance, dépréciations, jetons, TVA), concordance Qonto/OpenERP. Sinon : arrêt, liste de ce qui manque (rapport d'écarts).
3. Les rapports P&L et Balance Sheet de l'exercice sont lisibles et équilibrés (agent `liasse-rapports-openerp`).

## Groupe 1 – Collecte (agents en parallèle, lecture seule)
- Agent `liasse-rapports-openerp` : Balance Sheet, Profit and Loss, soldes par compte, avec contrôles.
- Agents `liasse-donnees-ledger` : lots L1 à L8, un agent par lot.
L'orchestrateur vérifie les `controls` et `anomalies`. Anomalie bloquante → arrêt et question à l'utilisateur (dans sa langue).

## Groupe 2 – Annexes (un agent par annexe, **en parallèle**)
`liasse-2033-a`, `liasse-2033-b`, `liasse-2033-c`, `liasse-2033-d`, `liasse-2033-e`, `liasse-2033-f`, `liasse-2033-g`. Chaque agent reçoit les données du groupe 1 qui le concernent (JSON compact), la liasse N−1 et les paramètres de la mémoire projet. Dépendances croisées à vérifier par l'orchestrateur après retour : résultat 2033-A = résultat 2033-B ; Σ immobilisations et amortissements 2033-A = 2033-C ; cessions 2033-C = produits et charges de cession de 2033-B ; déficit 2033-B = 2033-D II. Puis agent `liasse-formulaires-annexes` (2065, 2065-BIS, 2059-H/I, 2069-RCI), qui dépend du résultat fiscal.

## Document final (markdown)
Un fichier `Liasse <société> <exercice>.md`, structuré **point à point comme la liasse** (mêmes formulaires dans le même ordre, mêmes rubriques et libellés de lignes) :
1. En-tête : identification (société, SIREN, période, date limite de dépôt), liste des éléments déclarés avec leur version applicable.
2. Pour chaque formulaire (2065, 2065-BIS, 2033-A à G, 2059-H, 2059-I, 2069-RCI) : un titre, puis les tableaux avec les mêmes lignes et colonnes que le formulaire (brut | amortissements et provisions | net ; début | augmentations | diminutions | fin ; etc.), les cases « néant » cochées ou non, et pour chaque ligne les comptes et soldes sources.
3. Une section finale « Contrôles et points à valider » : résultats des contrôles croisés, `A_RENSEIGNER`, `A_CONFIRMER`, avertissements de dérive de comptes, écarts avec la liasse N−1 de plus de 20 % et leur explication possible.
Chiffres arrondis à l'euro à la fin, calculs vérifiés par programme. Le document est envoyé à l'utilisateur ; rien n'est déposé auprès de l'administration.

## Interdits
Aucune donnée qui ne vienne d'une source de vérité (OpenERP pour les écritures, PV d'AG pour le capital, notices officielles pour les paramètres légaux) ; aucune valeur devinée (champ vide marqué `A_RENSEIGNER`) ; aucune écriture comptable ni clôture d'exercice.