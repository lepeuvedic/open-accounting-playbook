---
name: "compte-banque-devises"
description: "Résoudre le compte bancaire OpenERP d'une société pour une devise : monnaie nationale lue dans la mémoire projet, devises étrangères validées par le code d'actif."
---

# Compte bancaire selon la devise

Une seule question : **quel compte de banque (512) pour cette société et cette devise ?**

## Sociétés en euros uniquement
Une société que la mémoire du projet décrit comme gérant uniquement des euros (et qui utilise des codes à cinq chiffres) n'a pas de compte en devises. Pour elle, seule la monnaie nationale est applicable ; toute demande de devise étrangère renvoie `NON APPLICABLE`, sans interroger OpenERP et sans construire de code à six chiffres.

## Cas 1 : monnaie nationale
Le compte n'est pas déduit d'un motif : il est propre à chaque société, et sa longueur suit la convention de la société (cinq ou six chiffres). Le lire dans la mémoire persistante du projet (ou le fichier d'instructions), puis le vérifier dans OpenERP : il existe pour la société, son type est `liquidity`, c'est le compte par défaut du journal de banque.
- Ne jamais rallonger ni raccourcir le code lu en mémoire.
- Si la mémoire n'en contient pas, ne rien supposer : demander à l'utilisateur.
- Aucun code d'actif à valider ici.

## Cas 2 : devise étrangère (sociétés à six chiffres)
Forme : `5124` + chiffre de l'actif + `0`, six chiffres. Le chiffre de l'actif est le chiffre des unités de son code à deux chiffres (code 04 donne 512440).
1. Obtenir de `compte-actif-identifier` l'actif et son code ; `NON ASSIGNÉ` si la devise n'a pas de code.
2. Code supérieur à 09 (code 10 par exemple) : ce schéma ne peut pas le porter, rendre `NON PRÉVU`. Stablecoin libellé en euro (code 02) : pas de compte bancaire en devise, rendre `NON APPLICABLE`.
3. Construire le code attendu et vérifier qu'il a six chiffres.
4. `openerp_search_read` sur `account.account` : `[["company_id","=",<ID>],["code","=like","5124%"]]`, champs `code`, `name`, `note`, `type`, `currency_id`, ordre `code`. Écarter les `view`.
5. Retenir le compte dont la devise correspond, recoupé avec le libellé et le compte par défaut du journal de banque de cette devise (`account.journal`, champs `currency`, `default_debit_account_id`).

## Validation (devise étrangère)
- Le chiffre lu en position 5 doit correspondre au code du registre pour la devise.
- La devise secondaire est obligatoire sur ce compte et égale à celle de l'actif.
- Le libellé doit désigner la même devise.
- Le compte du code attendu doit exister ; sinon `ABSENT`.
- Compte obsolète (selon sa `note`) : jamais retenu, rendre `OBSOLÈTE`.
- Toute contradiction → `ANOMALIE` (compte, chiffre lu, chiffre attendu, libellé, devise), sans choix silencieux.

## Entrées
- société (`company_id`, donné par la mémoire projet ou le fichier d'instructions) ;
- devise (code ISO ou `currency_id` d'OpenERP).

## Sortie
Code, id, nom, type, devise, chiffre lu et attendu (devise étrangère), source de chaque indice. Statuts : `ABSENT`, `AMBIGU`, `ANOMALIE`, `OBSOLÈTE`, `NON PRÉVU`, `NON ASSIGNÉ`, `NON APPLICABLE`, `NON RENSEIGNÉ EN MÉMOIRE`.

## Règles
- La source de vérité des soldes du compte bancaire est la banque (Qonto pour les opérations en euros), pas OpenERP. Cette skill ne résout que le numéro de compte.
- Ne jamais créer de compte.
- Si OpenERP est inaccessible, ou ne renvoie aucun compte pour une société, le dire et diagnostiquer (OpenERP ou serveur MCP).