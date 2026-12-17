---
name: "compte-dotation-jetons"
description: "Résoudre le compte à six chiffres de dotation aux provisions pour dépréciation de jetons détenus (famille 68681) d'un actif donné, en validant le code d'actif."
---

# Compte de dotation pour jetons détenus (famille 68681x)

Une seule question : **quel est le compte de dotation 68681 de cet actif ?**

## Forme du compte
`68681` + chiffre de l'actif (position 6) : six chiffres exactement. Le chiffre de l'actif est le chiffre des unités de son code à deux chiffres (code 04 donne 686814). Un code supérieur à 09 (code 10 par exemple) ne tient pas sur un seul chiffre : rendre `NON PRÉVU` et demander à l'utilisateur la forme du compte. Si le compte construit n'a pas six chiffres, c'est une erreur de la skill : ne rien proposer.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- résultat de `compte-actif-identifier` (actif et code). Si `NON APPLICABLE`, le renvoyer tel quel sans interroger OpenERP.

## Procédure
1. Construire le code attendu.
2. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","68681%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
3. Trouver le compte de l'actif par son libellé (« Dotations aux provisions pour dépréciation ... <actif> »).
4. Appliquer la validation.

Ne pas confondre avec les comptes voisins de la famille `6868` qui ne sont pas rattachés à un actif (par exemple un compte générique « Autres dotations »). Seuls les comptes sous `68681` sont des dotations de jetons.

## Validation (obligatoire)
- **Chiffre** : le chiffre lu en position 6 doit correspondre au code du registre pour l'actif.
- **Libellé** : il doit désigner le même actif. « stablecoins EUR » désigne le code 02, pas l'euro comptable.
- **Devise secondaire** : cette famille n'en porte aucune ; un `currency_id` renseigné est une `ANOMALIE`.
- **Compte attendu absent** : si un compte de la famille porte le libellé de l'actif sous un autre chiffre, `ANOMALIE` ; sinon `ABSENT` (il n'a peut-être jamais été nécessaire).
- Compte obsolète (selon sa `note`) : jamais retenu, rendre `OBSOLÈTE`.
- Contrôle croisé avec `compte-provision-jetons` : un même actif doit avoir le même code dans les deux familles ; sinon `ANOMALIE`.

## Sortie
Code, id, nom, type, chiffre lu et attendu. Statuts : `ABSENT`, `NON PRÉVU`, `AMBIGU`, `ANOMALIE`, `OBSOLÈTE`, `NON APPLICABLE`.

## Règles
- Ne jamais déduire le code d'un actif d'un autre actif ni d'une autre société.
- Ne jamais créer de compte. Si `ABSENT`, donner seulement le code attendu comme proposition à valider.
- Source de vérité : plan comptable OpenERP. Si OpenERP est inaccessible, le dire et diagnostiquer.