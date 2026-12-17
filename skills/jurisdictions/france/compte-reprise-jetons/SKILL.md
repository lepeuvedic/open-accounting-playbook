---
name: "compte-reprise-jetons"
description: "Résoudre le compte à six chiffres de reprise sur provisions de jetons détenus (famille 7868) d'un actif donné, en validant le code d'actif."
---

# Compte de reprise sur provisions de jetons (famille 7868xx)

Une seule question : **quel est le compte de reprise 7868 de cet actif ?** Il reçoit, à la vente des jetons, la liquidation de la provision au prorata de la quantité cédée (produit financier).

## Forme du compte
`7868` + code d'actif sur deux chiffres (positions 5-6) : six chiffres exactement (code 04 donne 786804). Cette forme est supposée par analogie avec les autres familles à code sur deux chiffres (1517xx, 7661xx) : la procédure ne cite que « 7868 ». Tant que l'utilisateur ne l'a pas confirmée, la présenter comme hypothèse. Si le compte construit n'a pas six chiffres, c'est une erreur de la skill : ne rien proposer.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- résultat de `compte-actif-identifier` (actif et code). Si `NON APPLICABLE`, le renvoyer tel quel sans interroger OpenERP.

## Procédure
1. Construire le code attendu.
2. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","7868%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
3. Si la requête ne renvoie rien, tester qu'une requête sur une famille connue de la même société renvoie bien des comptes : on écarte ainsi un problème d'accès avant de conclure.
4. Chercher aussi les familles voisines (`786`) : les comptes de reprise existants d'une autre forme (par exemple un compte générique de reprises sur provisions financières) ne sont pas des comptes d'actif et ne doivent pas être retenus.
5. Appliquer la validation.

## Validation (obligatoire)
- **Code** : le code lu en positions 5-6 doit être celui du registre pour l'actif.
- **Libellé** : il doit désigner le même actif.
- **Compte attendu absent** : si un compte de la famille porte le libellé de l'actif sous un autre code, `ANOMALIE` ; sinon `ABSENT`. La famille peut ne pas exister dans le plan parce qu'elle n'a jamais été nécessaire : ce n'est pas une anomalie.
- Compte obsolète (selon sa `note`) : jamais retenu, rendre `OBSOLÈTE`.
- Contrôle croisé avec `compte-dotation-jetons` et `compte-provision-jetons` : un même actif doit avoir le même code dans les trois familles.
- Les jetons DeFi suivent les mêmes règles que les autres.

## Sortie
Code, id, nom, type, code lu et attendu. Statuts : `ABSENT`, `AMBIGU`, `ANOMALIE`, `OBSOLÈTE`, `NON APPLICABLE`. Pour `ABSENT`, indiquer le code attendu (non créé, forme à confirmer) comme proposition à valider.

## Règles
- Ne jamais créer de compte ; la création est une décision de l'utilisateur.
- Ne jamais déduire le code d'un actif d'un autre actif ni d'une autre société.
- Source de vérité : plan comptable OpenERP. Si OpenERP est inaccessible, le dire et diagnostiquer.