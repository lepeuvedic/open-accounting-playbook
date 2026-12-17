---
name: "liasse-2033-f"
description: "Annexe 2033-F (composition du capital social) : associés détenant au moins 10 % du capital, nombre de parts, à partir du capital OpenERP et des PV d'assemblée générale, source de vérité du capital."
---

# liasse-2033-f – Composition du capital social

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Source de vérité des décisions et du capital : **PV d'assemblée générale signé** et registre des mouvements de titres (dossier de comptabilité de la société) ; OpenERP sert de contrôle (lot L6 de `liasse-donnees-ledger`, comptes à résoudre par `compta-resolution-compte`).

1. Lire dans le dossier de comptabilité (par l'outil fichiers de l'orchestrateur, jamais par supposition) le dernier PV ou statuts donnant : nombre total de titres, valeur nominale, liste des associés, titres par associé. Documents absents → `A_RENSEIGNER`, ne rien déduire.
2. Contrôle OpenERP : capital souscrit (101*) = nombre de titres × valeur nominale ; lignes de capital par tiers (L6).
3. Remplir : nombre total d'associés personnes morales et nombre de titres correspondants ; nombre total d'associés personnes physiques et titres ; **pour chaque associé détenant au moins 10 %** (personnes morales d'abord) : forme juridique, SIREN, dénomination, nombre de parts, pourcentage de détention, adresse (numéro, voie, code postal, commune, pays). Les données d'identité viennent des documents ou de la fiche du tiers dans l'outil ; les champs absents sont `A_RENSEIGNER`.
4. **Contrôles** : Σ titres des associés = total ; pourcentages calculés à deux décimales et Σ = 100 % ; capital OpenERP = capital des documents.

## Sortie
`{"form":"2033-F","personnes_morales":{"nombre":..,"titres":..},"personnes_physiques":{"nombre":..,"titres":..},"associes":[{...}],"controls":{..},"a_renseigner":[..]}`