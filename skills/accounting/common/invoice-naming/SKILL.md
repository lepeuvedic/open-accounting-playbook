---
name: "invoice-naming"
description: "Convention de nommage des factures PDF (AAAAMMJJ Fournisseur n°) et contrôle de conformité d'un nom de fichier, avant tout renommage ou déplacement de facture."
---

# Nommage des factures et contrôle de conformité

Une convention unique pour toutes les sociétés : le nom commence par la date, donc le tri alphabétique est chronologique, et un fichier se retrouve à partir d'une date et d'un fournisseur approximatifs. Les spécifiques d'une société (graphies historiques de ses fournisseurs) sont dans la mémoire du projet ; ce skill reste générique.

## Convention

```
AAAAMMJJ <Fournisseur>[-]<n° de facture>[ complément libre].pdf
```

- **AAAAMMJJ** : date de facturation *telle qu'elle figure sur le document*, jamais la date du paiement bancaire (écart possible d'un jour à plusieurs mois). Ne jamais la déduire de la seule transaction : lire la facture.
- **Fournisseur** : nom court et stable. Conserver la graphie et la casse historiques d'un fournisseur déjà connu (ex. « OnShape » même après rachat par PTC) plutôt que d'en inventer une.
- **N° de facture** : tel qu'imprimé, sans le standardiser. Son absence du nom est un défaut à signaler (nom non conforme), sauf pour un fournisseur dont les factures n'ont réellement aucun numéro.
- **Complément libre** (optionnel) : quand le numéro ne suffit pas (trajet, nom de domaine, objet d'un achat).
- Un seul espace entre la date et le fournisseur ; extension `.pdf` en minuscules ; aucun des caractères `\ / : * ? " < > |`.

### Free Mobile
Le n° de facture est obligatoire : un nom `AAAAMMJJ Freemobile.pdf` sans numéro est non conforme et doit être signalé (lire le PDF pour le retrouver). Le complément libre est les **4 derniers chiffres du numéro de téléphone** concerné par la facture, pour distinguer plusieurs lignes.

### Marketplaces
Ouvrir le PDF et lire l'émetteur légal (raison sociale, SIREN/TVA, adresse). Si c'est un vendeur tiers, son nom est le « Fournisseur » ; si c'est la marketplace elle-même (cas courant d'Amazon EU), garder « Amazon ».

## Contrôle de conformité d'un nom existant

Expression de référence (à compléter par la validité calendaire de la date) :

```
^(\d{4})(\d{2})(\d{2}) (\S(?:[^\\/:*?"<>|]*\S)?)\.pdf$
```

Résultat à produire pour chaque nom :

1. **Conforme** : l'expression correspond et la date est un jour valide. Aucune action.
2. **Corrigeable sans ambiguïté** : défaut purement typographique, corrigé sans ouvrir le PDF : extension `.PDF`/`.Pdf`, espaces doubles ou en fin de nom, date écrite `AAAA-MM-JJ` ou `AAAAMMJJ_` (même date, séparateur différent). Proposer le nom corrigé.
3. **Non conforme et non corrigeable** : date absente ou invalide, nom sans fournisseur, etc. Lire le PDF : si la date de facturation et le fournisseur y sont lisibles sans doute possible, proposer le nom complet ; sinon rendre « non conforme » **sans rien inventer**.

Le contrôle est syntaxique et systématique ; la relecture du PDF n'est requise que pour le cas 3, ou si l'on doute de la date (ex. date du nom manifestement égale à celle d'un paiement différé).

## Exemples observés (gabarits)

Reproduire le style déjà utilisé pour un fournisseur connu.

| Fournisseur | Exemple | Remarque |
|---|---|---|
| OnShape (PTC) | `20221103 OnShape INV00018415-CCA.pdf` | toujours « OnShape » |
| Qonto | `20240131 Qonto 01-24-invoice-14924544.pdf` | n° `MM-AA-invoice-NNNNN` ; même n° = même facture |
| OpenAI | `20240112 OpenAI-E23E5236-0012.pdf` | préfixe de compte + n° séquentiel |
| Canva | `20240204 Canva 04051-48622598.pdf` | deux nombres |
| Porkbun | `20250416 porkbun 7353742 exemple.com.pdf` | n° + domaine renouvelé |
| JetBrains | `20240527 Jetbrains_INVCZ7779349.pdf` | préfixe pays dans le n° |
| Free Mobile | `20250803 Freemobile 123456789 0123.pdf` | n° de facture obligatoire ; complément = 4 derniers chiffres du n° de téléphone concerné ; n° absent = à signaler |
| Manychat | `20250117 Manychat 409384375591137-6.pdf` | |
| Amazon (vendeur = Amazon EU) | `20210622 Amazon AEU-INV-FR-2021-93633882 Konyks Priska.pdf` | complément = objet |
| Amazon (import, TVA) | `20210703 Amazon DS-ASL-INV-FR-2021-877 import.pdf` | |
| Voyage | `20240402 Easyjet K76H2TQ ORY-NCE 20240404.pdf` | complément = trajet/dates |
| Anthropic | `20260325 Anthropic D2HP5TL9-0001 Claude Pro 1an.pdf` | |

## Voir aussi
- `invoice-filing` : orchestration du rangement ; `invoice-filing-agent` : exécution des déplacements/renommages.