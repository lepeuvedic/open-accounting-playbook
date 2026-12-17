---
name: "liasse-2033-e"
description: "Annexe 2033-E (valeur ajoutée et effectifs, CVAE) : déterminer si elle est néant selon le chiffre d'affaires et le seuil légal à vérifier, sinon calculer la valeur ajoutée à partir d'OpenERP."
---

# liasse-2033-e – Valeur ajoutée et effectifs

Agent d'annexe lancé en parallèle par `liasse-orchestrateur`. Entrées : lot L8 (ventes) de `liasse-donnees-ledger`, soldes par compte, comptes à résoudre par `compta-resolution-compte`.

1. **Seuil** : le seuil de chiffre d'affaires qui rend le formulaire obligatoire (CVAE) est un paramètre légal qui change : le lire sur un site officiel (impots.gouv.fr, notice du formulaire de l'exercice) à l'aide de la recherche web, l'année de l'exercice ; ne pas l'inscrire de mémoire. Ne pas trouver la source officielle → `SEUIL_NON_VERIFIE` et question à l'utilisateur.
2. **Chiffre d'affaires** de l'exercice (en année pleine si l'exercice dure autre chose que 12 mois) = ventes de marchandises et de services (70*, hors produits annexes selon la notice), issu de L8.
3. Si CA ≤ seuil : **formulaire « néant »** (case à cocher), aucune ligne à remplir.
4. Sinon : calculer les lignes de la notice : chiffre d'affaires, production stockée, achats et variation de stocks, services extérieurs (61*, 62*), impôts et taxes (63*), autres charges et produits de gestion courante (65*, 75*), valeur ajoutée par différence, et **effectifs** (salariés : 0 si aucun compte 64* ; sinon `A_RENSEIGNER`). Chaque ligne cite ses comptes.

## Sortie
`{"form":"2033-E","neant":true|false,"seuil":{"valeur":..,"source":".."},"ca":..,"lignes":[..],"effectifs":..,"a_renseigner":[..]}`