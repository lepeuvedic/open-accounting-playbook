---
name: "liasse-2033-d"
description: "Annexe 2033-D : relevé des provisions et amortissements dérogatoires, déficits reportables, TVA collectée et TVA déductible sur biens et services, à partir des lectures OpenERP L4 et L5."
---

# liasse-2033-d – Provisions, déficits reportables, divers

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : lots L4 et L5 de `liasse-donnees-ledger`, résultat fiscal de `liasse-2033-b`, liasse N−1 (déficits restant à reporter). Comptes à résoudre par `compta-resolution-compte`.

## I – Relevé des provisions et amortissements dérogatoires
Colonnes : montant au début | augmentations (dotations) | diminutions (reprises) | montant à la fin. Rattachement par nature (familles du plan, à confirmer) : provisions réglementées / amortissements dérogatoires 14* ; provisions pour risques et charges 15* ; provisions pour dépréciation : sur immobilisations 29*, sur stocks 39*, sur comptes de clients 491*, autres 59*, y compris dépréciations de jetons si inscrites en provisions (voir `compte-provision-jetons` pour la résolution des comptes de jetons). Lignes dans l'ordre du formulaire (rubrique 1.1 à 1.3 selon la nature) ; lignes vides omises mais liées aux comptes sources. **Contrôle** : dotations = débit des comptes 681*/686*/687* de nature provision ; reprises = crédit des comptes 781*/786*/787* ; début + dotations − reprises = fin.

## II – Déficits reportables
Déficit de l'exercice = valeur absolue du résultat fiscal après imputation si déficitaire (`liasse-2033-b`) ; déficits antérieurs restant à reporter (liasse N−1, mémoire projet, jamais devinés) ; total des déficits restant à reporter. Tout déficit reporté en arrière (créance d'impôt) est détecté dans 2033-B et signalé à `liasse-formulaires-annexes`.

## III – Divers
- Montant de la TVA collectée de l'exercice : total des crédits des comptes de TVA collectée (hors TVA à régulariser et TVA sur factures à établir non exigible, selon le plan de la société), nets des débits d'extourne de la même famille.
- Montant de la TVA déductible sur biens et services (sauf immobilisations) : total des débits des comptes de TVA déductible sur autres biens et services, hors TVA sur factures non parvenues et hors TVA sur immobilisations.
- **Contrôle** : rapprocher des totaux des déclarations de TVA de l'exercice (si les déclarations sont présentes dans OpenERP ou dans le dossier de comptabilité, sources de vérité du projet) ; écart signalé en `anomalies`, jamais corrigé.

## Sortie
`{"form":"2033-D","I":[..],"II":{..},"III":{"tva_collectee":..,"tva_deductible_bs":..,"comptes":[..]},"controls":{..},"anomalies":[..],"a_renseigner":[..]}`