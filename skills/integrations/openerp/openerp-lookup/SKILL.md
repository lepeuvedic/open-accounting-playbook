---
name: "openerp-lookup"
description: "Agent peu coûteux : résoudre dans OpenERP, par MCP, un compte, une période, un journal, un tiers ou un exercice (lecture seule). Étape préalable des écritures FNP/FAE."
---

# openerp-lookup — outil abstrait LOOKUP

Pour un agent exécutant (modèle le moins coûteux). Applique les étapes dans l'ordre, sans improviser. Lecture seule : aucune écriture, jamais.

## Entrée (JSON reçu)
`{"company_id": <int>, "requests": [{"kind": "account|period|journal|partner|fiscalyear", ...}]}`
Si `company_id` manque : réponds `{"status":"stop","reason":"company_id manquant"}`.

## Règles générales
- Tous les appels passent par un objet `params` : `{"params": {...}}`. Un message d'erreur de validation qui cite `params` signifie que tu l'as oublié : refais l'appel avec.
- Chaque domaine contient `["company_id","=",<company_id>]`.
- Une requête = un appel `openerp_search_read`, limite 10. Ne devine jamais un résultat.
- Réponse = JSON compact ci-dessous, pas de texte autour.

## L1 — Compte par numéro (`{"kind":"account","code":"408100"}`)
Appel : `openerp_search_read` `{"model":"account.account","domain":[["company_id","=",CID],["code","=",CODE]],"fields":["code","name","type","reconcile"],"limit":5}`.
1. 1 résultat : si `type` = "view" → `{"found":false,"why":"compte de regroupement, non imputable"}` ; sinon renvoie id, code, name, type, reconcile.
2. 0 résultat : refais avec `["code","=like",<4 premiers caractères>+"%"]`, limite 20, et renvoie `{"found":false,"candidates":[{id,code,name,type}]}`. Ne choisis pas à la place de l'appelant.
3. Plusieurs résultats pour un code exact : `{"found":false,"why":"ambigu","candidates":[...]}`.
Si l'appelant a besoin de lettrer sur ce compte et que `reconcile` est faux : ajoute `"warning":"compte non lettrable"`.

## L2 — Période pour une date (`{"kind":"period","date":"AAAA-MM-JJ","opening":false}`)
- Période ordinaire (`opening` faux) : domaine `[["company_id","=",CID],["date_start","<=",D],["date_stop",">=",D],["special","=",false]]`.
- Période d'ouverture (`opening` vrai) : domaine `[["company_id","=",CID],["special","=",true],["date_start","=",D]]`. D doit être le premier jour d'un exercice.
Champs : `name, date_start, date_stop, special, state, fiscalyear_id`.
1. 1 résultat avec `state` = "draft" → renvoie-le. `state` = "done" → `{"found":true,...,"warning":"période clôturée"}`.
2. 0 résultat → `{"found":false,"why":"aucune période"}`. 2 résultats ou plus → `ambigu` avec la liste.

## L3 — Journal par code (`{"kind":"journal","code":"MISC"}`)
`account.journal`, domaine `[["company_id","=",CID],["code","=",CODE]]`, champs `name, code, type, entry_posted, update_posted`. Renvoie les champs. `entry_posted` vrai = les pièces sont créées déjà validées ; faux = elles restent brouillon jusqu'à validation.

## L4 — Tiers par nom (`{"kind":"partner","name":"..."}`)
`res.partner`, domaine `[["name","ilike",NAME],["active","=",true]]` (pas de filtre société : les tiers sont partagés ; vérifie `company_id` s'il est renvoyé et signale s'il diffère), champs `name, company_id, supplier, customer`, limite 10.
- 1 résultat → renvoie. 0 → `found:false`. Plusieurs → `ambigu` + liste. Ne choisis JAMAIS entre plusieurs tiers.

## L5 — Exercice pour une date (`{"kind":"fiscalyear","date":"..."}`)
`account.fiscalyear`, domaine `[["company_id","=",CID],["date_start","<=",D],["date_stop",">=",D]]`, champs `name, date_start, date_stop, state`. Sert aussi à trouver l'exercice suivant (D = lendemain de `date_stop`).

## Sortie
`{"status":"ok","results":[{"request":<la requête>,"found":true|false, ...}]}`

## Erreurs
| Cas | Action |
|---|---|
| `ok:false`, message contenant timeout, connection, temporarily | 1 seule nouvelle tentative après la fin des autres requêtes ; si échec : `{"status":"error","request":...,"message":<texte>}` |
| `ok:false`, `policy_violation` ou message contenant guard, locked, blocked | Aucune nouvelle tentative : `{"status":"stop","message":<texte exact>}` |
| `ok:false` autre (Fault, AccessError, champ inconnu) | Aucune nouvelle tentative : `{"status":"error","message":<30 premiers mots utiles, sans traceback>}` |
| Réponse vide inattendue | Renvoie `found:false`, ne suppose rien |