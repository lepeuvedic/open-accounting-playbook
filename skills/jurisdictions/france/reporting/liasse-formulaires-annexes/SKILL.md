---
name: "liasse-formulaires-annexes"
description: "Formulaires 2065, 2065-BIS, 2059-H, 2059-I et 2069-RCI de la liasse BIC IS : identification, récapitulation de l'imposition, néants, crédits d'impôt, à partir des annexes 2033 et de la mémoire projet."
---

# liasse-formulaires-annexes – 2065, 2065-BIS, 2059-H, 2059-I, 2069-RCI

Agent lancé par `liasse-orchestrateur` après les annexes 2033 (il en dépend). Les versions applicables des formulaires sont celles listées en première page de la liasse de l'exercice.

## 2065 – Impôt sur les sociétés
- **A – Identification** : adresse du siège (numéro, voie, complément de distribution, code postal, ville, pays), SIREN, période déclarée (dates de l'exercice), date limite de dépôt (mémoire projet ou notice : ne pas supposer).
- **C – Récapitulation des éléments d'imposition**, « 1 – résultat fiscal » : bénéfice imposable au taux normal, bénéfice imposable à 15 %, **déficit** (report du 2033-B) — reprendre le résultat fiscal après imputation de `liasse-2033-b`. Les taux et plafonds sont des paramètres légaux à lire sur la notice officielle de l'exercice, jamais de mémoire.
- **H – Comptabilité informatisée** : oui ; logiciel utilisé : indiqué dans la mémoire projet (nom et version).

## 2065-BIS
Formulaire « néant » (case à cocher) sauf si l'orchestrateur indique une information à y porter.

## 2059-H et 2059-I
Obligations de certains contribuables de la direction des grandes entreprises (composition du capital, filiales et participations) : « néant » (case à cocher) sauf indication contraire de l'orchestrateur.

## 2069-RCI – Réductions et crédits d'impôt
- Cocher la qualité de PME au sens communautaire si les critères sont remplis (effectif, chiffre d'affaires ou total de bilan, indépendance — voir la notice ; l'agent vérifie avec 2033-A et 2033-B et signale les doutes).
- Section « précisions sur l'utilisation des crédits d'impôt » : si un déficit a été reporté en arrière (2033-B), mentionner le crédit d'impôt correspondant avec le texte de la liasse N−1 (mémoire projet). Crédits d'impôt recherche, innovation ou autres : `A_RENSEIGNER`, jamais déduits.

## Sortie
`{"forms":{"2065":{..},"2065-BIS":{"neant":true},"2059-H":{"neant":true},"2059-I":{"neant":true},"2069-RCI":{..}},"a_renseigner":[..],"a_confirmer":[..]}`