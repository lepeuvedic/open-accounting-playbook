---
name: "liasse-2033-g"
description: "Annexe 2033-G (filiales et participations) : lister les titres de participation à partir d'OpenERP et des documents, ou cocher la déclaration néant."
---

# liasse-2033-g – Filiales et participations

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : lot L7 de `liasse-donnees-ledger` (comptes de titres de participation 26*, 27* à résoudre par `compta-resolution-compte`) et documents de l'entreprise.

1. Si les comptes de participations sont tous à solde et mouvements nuls sur l'exercice (ouverture comprise) : **déclaration « néant »** (case à cocher). L'agent le dit et s'arrête.
2. Sinon, pour chaque participation : dénomination, SIREN, forme juridique, adresse, montant du capital de la société détenue, quote-part détenue (%), valeur d'inventaire et valeur comptable des titres (L7), date d'acquisition, capitaux propres et résultat de la participation (documents de la participation ; absents → `A_RENSEIGNER`). Distinguer filiales (plus de 50 %) et participations (10 à 50 %) selon la notice de l'exercice.
3. Les titres de placement (jetons, valeurs mobilières de placement) **ne sont pas** des participations : ne pas les lister ici.

## Sortie
`{"form":"2033-G","neant":true|false,"participations":[..],"a_renseigner":[..]}`