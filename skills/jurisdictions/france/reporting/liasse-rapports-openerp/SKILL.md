---
name: "liasse-rapports-openerp"
description: "Groupe 1 de la liasse : lire dans OpenERP, par MCP, les rapports Balance Sheet et Profit and Loss et les soldes par compte d'un exercice, pour alimenter les annexes de la liasse fiscale."
---

# liasse-rapports-openerp (lecture seule, agent peu coûteux)

Organisation : `compta-outils-abstraits`. Un exercice, une société. Toutes les requêtes : `{"params":{...}}`. Les exercices sont tous à l'état brouillon (jamais clôturés dans l'outil) : l'exercice se désigne par son identifiant.

## Entrée
`{"company_id":4,"fiscalyear_id":N}` (identifiant obtenu par `openerp-lookup` L5 à partir d'une date de clôture).

## 1. Rapports financiers
1. Racine du plan : `account.account` `[["company_id","=",C],["parent_id","=",false]]` ; une seule racine sinon `PLAN_AMBIGU`.
2. Identifier les rapports : `account.financial.report` `[["parent_id","=",false]]` champs `name,sign,children_ids` ; retenir « Balance Sheet » et « Profit and Loss » (les rapports « Compte de résultat », « TVA » existent aussi ; ne les utiliser que si l'orchestrateur le demande).
3. Lire les montants : `openerp_call` `account.financial.report` `read` `args:[[ids],["name","debit","credit","balance","children_ids"]]`, `kwargs:{"context":{"fiscalyear":N,"state":"posted","chart_account_id":<racine>}}`. Répéter pour les enfants (Assets, Liability, Income, Expense) pour obtenir les sous-totaux.
4. **Contrôle obligatoire** : Σ débit et Σ crédit du rapport P&L = `read_group` de `account.move.line` (société, `period_id.fiscalyear_id`, `move_id.state=posted`, `account_id.code` `=like` `6%` ou `7%`, group_by `account_id`) à 0,005 près. Écart → `RAPPORT_DIVERGENT` avec les deux totaux. Balance Sheet : Σ débit = Σ crédit.
5. Le résultat de l'exercice = solde du P&L (signe : produits − charges).

## 2. Soldes par compte
`openerp_call` `account.account` `read` sur les comptes de la société (liste d'ids obtenue par `search` avec `type != view`, active ou non), champs `code,name,debit,credit,balance,parent_id`, contexte `{"fiscalyear":N,"state":"posted"}` : cumul de l'exercice, ouverture comprise. Par paquets de 200 ids. Rendre `{code,name,debit,credit,balance}` pour les comptes dont le solde ou les mouvements sont non nuls (zéro omis, nombre de comptes zéro indiqué).

## Sortie
`{"ok":true,"company_id":..,"fiscalyear":{id,name,date_start,date_stop},"balance_sheet":{...},"profit_and_loss":{income,expense,result},"accounts":[...],"controls":{"pl_vs_ledger":"ok","bs_balanced":true}}`

## Erreurs
`PARAM_MANQUANT`, `PLAN_AMBIGU`, `RAPPORT_INTROUVABLE`, `RAPPORT_DIVERGENT`, `OPENERP_INDISPONIBLE` (une relance). Aucune écriture.

## Remarque
Les rapports sont par type de compte, pas par ligne de liasse. Le rattachement compte → ligne se fait dans les skills `liasse-2033-*`.