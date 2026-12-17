---
name: "compte-provision-jetons"
description: "Résoudre le compte à six chiffres de provision pour pertes sur jetons détenus (famille 1517) d'un actif donné, en validant le code d'actif."
---

# Compte de provision pour jetons détenus (famille 1517xx)

Une seule question : **quel est le compte de provision 1517 de cet actif ?**

## Forme du compte
`1517` + code d'actif sur deux chiffres (positions 5-6) : six chiffres exactement. Exemples : code 04 donne 151704 ; code 10 donne 151710. Si le code construit n'a pas six chiffres, c'est une erreur de la skill : ne rien proposer.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- résultat de `compte-actif-identifier` (actif et code). Si `NON APPLICABLE`, le renvoyer tel quel sans interroger OpenERP.

## Procédure
1. Construire le code attendu.
2. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","1517%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
3. Trouver le compte de l'actif par son libellé (« Provisions pour pertes sur jetons détenus <actif> »).
4. Appliquer la validation.

Ne pas confondre avec les provisions pour pertes de change d'une autre famille (par exemple `1515`), qui ne concernent pas les jetons.

## Validation (obligatoire)
- **Code** : le code lu en positions 5-6 doit être celui du registre pour l'actif.
- **Libellé** : il doit désigner le même actif. Le libellé « EUR » de cette famille désigne le stablecoin EUR (code 02), pas l'euro comptable.
- **Devise secondaire** : cette famille n'en porte aucune ; un `currency_id` renseigné est une `ANOMALIE`.
- **Compte attendu absent** : si un compte de la famille porte le libellé de l'actif sous un autre code, `ANOMALIE` ; sinon `ABSENT`. Un compte absent n'est pas une erreur : il n'a peut-être jamais été nécessaire (151705 ou 151710 par exemple sont des codes valides même s'ils n'existent pas encore).
- Compte obsolète (selon sa `note`) : jamais retenu, rendre `OBSOLÈTE`.
- Contrôle croisé avec `compte-dotation-jetons` : un même actif doit avoir le même code dans les deux familles ; sinon `ANOMALIE`.
- Les jetons DeFi suivent les mêmes règles que les autres.

## Sortie
Code, id, nom, type, code lu et attendu. Statuts : `ABSENT`, `AMBIGU`, `ANOMALIE`, `OBSOLÈTE`, `NON APPLICABLE`.

## Règles
- Ne jamais déduire le code d'un actif d'un autre actif ni d'une autre société.
- Ne jamais créer de compte. Si `ABSENT`, donner seulement le code attendu comme proposition à valider.
- Source de vérité : plan comptable OpenERP. Si OpenERP est inaccessible, le dire et diagnostiquer.