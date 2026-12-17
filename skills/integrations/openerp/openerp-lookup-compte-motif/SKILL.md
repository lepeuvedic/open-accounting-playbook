---
name: "openerp-lookup-compte-motif"
description: "Agent peu coûteux : chercher dans OpenERP, par MCP, les comptes d'une société correspondant à des motifs glob et mots-clés, et rendre les candidats sans jamais choisir."
---

# openerp-lookup-compte-motif (lecture seule)

Mise en œuvre OpenERP de LOOKUP.account avec motifs. Complète `openerp-lookup` (résolution par code exact). Voir `compta-outils-abstraits` §4.

## Entrée (JSON)
`{"company_id": <int>, "patterns": ["4081*", "4084*"], "keywords": ["non parvenues"], "date": "AAAA-MM-JJ" (facultatif)}`

## Étapes

1. Vérifier que `company_id` est un entier fourni par l'appelant. Sinon renvoyer `{"ok":false,"error":{"code":"PARAM_MANQUANT"}}`.
2. Pour chaque motif : remplacer chaque `*` par `%` et construire un seul domaine :
   `[["company_id","=",<company_id>],["code","=like","<motif%>"]]`.
   Un motif sans `*` est un code exact (`=`).
3. Appeler `openerp_search_read` avec `{"params":{"model":"account.account","domain":<domaine>,"fields":["code","name","type","parent_id","currency_id","reconcile","active"],"order":"code","limit":200}}`. Plusieurs motifs : un appel par motif (appels indépendants, à lancer ensemble).
4. Si `keywords` est fourni : un appel supplémentaire avec `["name","ilike","<mot>"]` par mot-clé, en plus du filtre société, puis fusionner (dédoublonner par `id`). Marquer chaque candidat `source`: `motif`, `mot-clé` ou `les deux`.
5. Retirer les comptes `type = "view"` (regroupements) ou `active = false` en les comptant dans `ecartes`.
6. Si l'appel renvoie `ok:false` : relancer UNE fois ; si l'erreur persiste, renvoyer `{"ok":false,"error":{"code":"OPENERP_INDISPONIBLE","message":<message>}}`.
7. Ne JAMAIS choisir : l'agent n'interprète pas, il rend les candidats.

## Sortie
`{"ok":true,"company_id":4,"candidats":[{"id":..,"code":"..","name":"..","type":"..","currency_id":null|[id,nom],"reconcile":true,"source":"motif"}],"ecartes":2}`

Zéro candidat : `ok:true` avec liste vide (la décision revient à l'orchestrateur).

## Interdits
Aucune écriture. Aucune requête sans filtre société. Pas de vérification des comptes supposés : la liste des candidats est le seul résultat.