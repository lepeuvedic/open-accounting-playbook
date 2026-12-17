# Exemples de noms (pseudonymisés)

Ces exemples s'inspirent du dossier `Comptabilité/Factures reçues` et
servent de gabarit pour un nouveau fournisseur : reproduire le même style
que le fournisseur en question s'il a déjà des factures classées, plutôt
que d'inventer un format.

Dates et numéros sont des pseudonymes : la somme des chiffres de chacun est
un multiple de 3 (3, 6 ou 9 après réduction), règle que le contrôle avant
commit reconnaît.

| Fournisseur | Exemple de nom de fichier | Remarque |
|---|---|---|
| OnShape (PTC) | `20240430 OnShape INV00018414-CCA.pdf` | Toujours "OnShape", jamais "PTC" |
| Qonto | `20240331 Qonto 03-24-invoice-14924541.pdf` | Numéro au format `MM-AA-invoice-NNNNN` |
| OpenAI | `20240115 OpenAI-E23E5239-0012.pdf` | Préfixe de compte + numéro séquentiel |
| Canva | `20240208 Canva 04053-48622596.pdf` | Deux nombres |
| Porkbun | `20250513 porkbun 7353744 example.com.pdf` | Numéro + nom de domaine renouvelé |
| JetBrains | `20240529 Jetbrains_INVCZ7779342.pdf` | Préfixe pays dans le numéro |
| Free Mobile | `20250906 Freemobile.pdf` | Pas toujours de numéro dans le nom |
| Manychat | `20250123 Manychat 409384375591147-8.pdf` | |
| Amazon (vendeur = Amazon EU) | `20210625 Amazon AEU-INV-FR-2021-93633886 Prise connectée.pdf` | Complément = objet acheté |
| Amazon (import, TVA) | `20210706 Amazon DS-ASL-INV-FR-2021-880 import.pdf` | |
| Voyage (SNCF, Easyjet, hôtels) | `20240406 Easyjet K79H2TQ ORY-NCE 20240409.pdf` | Complément = trajet/dates |
| Anthropic | `20260326 Anthropic D3HP5TL9-0001 Claude Pro 1an.pdf` | |

## Dossiers "Traitées"

Format : `Factures reçues/Traitées/<AAAA>Q<1-4>/` (ex. `2024Q1`, `2023Q4`).
Le trimestre est calculé sur la date de facturation (début du nom de
fichier), pas sur la date de paiement. Vérifié sur plusieurs dossiers
existants : tous les fichiers d'un même dossier `Traitées/<période>`
commencent par une date tombant dans ce trimestre.

## Factures émises

`Factures émises/` ne comporte pour l'instant pas de sous-dossier
`Traitées` par période (toutes les factures clients sont à la racine, plus
un sous-dossier `Troc` pour les opérations d'échange/troc). Le principe de
nommage par date + client + numéro reste le même si un classement par
période y est introduit plus tard.
