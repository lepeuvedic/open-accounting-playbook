---
name: "openerp-reconcile"
description: "Agent peu coûteux : lettrer dans OpenERP, par MCP, des lignes d'un même compte dont la somme est nulle (FNP↔extourne, FAE↔extourne), avec contrôles préalables et relecture. Jamais de délettrage."
---

# openerp-reconcile — outil abstrait RECONCILE

Pour un agent exécutant (modèle le moins coûteux). Ce skill modifie la comptabilité : suis chaque étape, n'improvise pas.

## Interdits
- Aucun lettrage sans `authorization` non vide dans l'entrée.
- Jamais de « write-off » (écart de lettrage) : la somme doit être nulle au centime, sinon STOP.
- Jamais de délettrage ni de lettrage partiel. Jamais de lettrage de lignes appartenant au lettrage global d'une écriture d'ouverture.
- Tous les appels passent par `{"params": {...}}`.

## Entrée
`{"authorization":"<texte>","company_id":N,"line_ids":[ID1,ID2,...],"expected_account_code":"408100"}`

## Étapes
1. `line_ids` : au moins 2 ids distincts, sinon `stop`.
2. Lire les lignes : `openerp_read` `{"model":"account.move.line","ids":[...],"fields":["name","account_id","partner_id","debit","credit","reconcile_id","reconcile_partial_id","move_id","state","date"]}`. Si moins de lignes reviennent que d'ids : `stop` (ids inconnus).
3. Contrôles, tous obligatoires, à dire dans la sortie :
   a. même `account_id` pour toutes les lignes ; sinon `stop`. Si `expected_account_code` est donné, le compte doit porter ce code (lecture `account.account` champs `code,reconcile,company_id`) ; compte non lettrable (`reconcile` faux) ou d'une autre société → `stop` ;
   b. même tiers pour toutes les lignes (ou aucun) ; sinon `stop` (laisse l'orchestrateur décider) ;
   c. aucune ligne déjà lettrée (`reconcile_id` et `reconcile_partial_id` faux). Si l'une l'est : lis `account.move.line` domaine `[["reconcile_id","=",RID]]` champs `account_id,move_id,debit,credit`, compte les lignes ; renvoie `{"status":"stop","reason":"déjà lettrée","reconcile_id":RID,"lines_in_reconcile":n,"accounts_in_reconcile":k}` (k > 1 ou n > 10 : lettrage global d'ouverture, ne pas toucher). Si exactement les mêmes lignes sont déjà lettrées ensemble : `{"status":"ok","already_reconciled":true,"reconcile_id":RID}` ;
   d. pièces validées : `openerp_read` `account.move` des `move_id` champ `state` = "posted" pour chacune, sinon `stop` ;
   e. somme des débits = somme des crédits en centimes entiers. Sinon `stop` avec l'écart en euros.
4. Lettrer : `openerp_call` `{"model":"account.move.line","method":"reconcile","args":[[ID1,ID2,...]],"kwargs":{"type":"manual"}}`.
5. Relire (comme étape 2). Attendu : toutes les lignes ont le même `reconcile_id` non faux et `reconcile_partial_id` faux. Sinon `{"status":"error","reason":"lettrage non constaté"}` sans nouvelle tentative.
6. Sortie : `{"status":"ok","reconcile_id":RID,"line_ids":[...],"account_code":"...","sum_cents":0}`.

## Erreurs
| Cas | Action |
|---|---|
| `policy_violation`, guard, locked, blocked | `stop` + message exact, aucune nouvelle tentative |
| Message contenant « not of the same account » ou « already reconciled » | Relis les lignes (étape 2) : si elles sont lettrées ensemble, réponds « déjà lettrées » ; sinon `error` avec les états lus ; aucune nouvelle tentative |
| Message évoquant un écart, un montant, un write-off | `error` ; ne propose ni ne crée jamais d'écriture d'écart |
| Timeout ou connexion pendant l'appel à `reconcile` | Relis les lignes : si lettrées ensemble, succès ; sinon une seule nouvelle tentative de l'étape 4, puis `error` |
| Erreur de validation citant `params` | Enveloppe oubliée : refais l'appel avec |
| Toute autre faute serveur | `error` avec 30 mots utiles du message, sans traceback ; ne touche à rien d'autre |