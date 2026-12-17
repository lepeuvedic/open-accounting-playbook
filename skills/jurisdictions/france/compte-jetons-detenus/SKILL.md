---
name: "compte-jetons-detenus"
description: "Résoudre le numéro à six chiffres du compte de jetons détenus (famille 522) d'un actif donné, en validant le code d'actif et la devise secondaire."
---

# Compte de jetons détenus (famille 522xx0)

Une seule question : **quel est le compte 522 de cet actif, pour cette société ?**

## Forme du compte
`522` + code d'actif sur deux chiffres (positions 4-5) + `0` : six chiffres exactement. Exemples : code 04 donne 522040 ; code 10 donne 522100. Si le code construit n'a pas six chiffres, c'est une erreur de la skill : ne rien proposer.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- résultat de `compte-actif-identifier` (actif et code). Si `NON APPLICABLE`, le renvoyer tel quel sans interroger OpenERP.

## Procédure
1. Construire le code attendu.
2. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","522%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
3. Trouver le compte de l'actif par son libellé (« Jetons détenus - <actif> ») et ses indices.
4. Appliquer la validation.

## Validation (obligatoire)
- **Code** : le code lu en positions 4-5 doit être celui du registre pour l'actif.
- **Libellé** : il doit désigner le même actif.
- **Devise secondaire** : obligatoire et égale à celle de l'actif pour 522010, 522030, 522040, 522050 ; aucune pour 522020 (stablecoin EUR, contre-valeur en euro). Pour les autres codes (522100 par exemple) le tableau de référence est muet : rapporter la devise lue, sans anomalie.
- **Compte attendu absent** : si un compte de la famille porte le libellé de l'actif sous un autre code, rendre `ANOMALIE` (compte trouvé, code lu, code attendu), pas `ABSENT`. Sinon `ABSENT` : le compte n'a peut-être jamais été nécessaire.
- **Obsolète** : un compte dont la `note` l'abandonne (par exemple 520201, remplacé par 522010) n'est jamais retenu ; rendre `OBSOLÈTE` et son successeur si la note l'indique.
- Toute contradiction → `ANOMALIE`, en donnant compte, code lu, code attendu, libellé et devise. Aucun choix silencieux entre deux comptes.
- Les jetons DeFi suivent les mêmes règles que les autres.

## Sortie
`code`, `id`, nom, type, devise, code lu et attendu, indices concordants. Statuts : `ABSENT`, `AMBIGU`, `ANOMALIE`, `OBSOLÈTE`, `NON APPLICABLE`.

## Règles
- Jamais de code déduit d'un autre actif ni d'une autre société.
- Ne jamais créer de compte. Si `ABSENT`, donner seulement le code attendu comme proposition à valider.
- Source de vérité : plan comptable OpenERP. Si OpenERP est inaccessible, le dire et diagnostiquer.