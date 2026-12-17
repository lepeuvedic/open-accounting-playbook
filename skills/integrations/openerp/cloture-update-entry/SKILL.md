---
name: "cloture-update-entry"
description: "Supprimer puis recréer, par MCP OpenERP, l'écriture de clôture/ouverture (journal OPEJ) d'un exercice : Cancel Closing Entries, puis Generate Opening Entries, puis validation."
---

# Mettre à jour l'écriture de clôture d'un exercice (journal OPEJ)

Équivalent par MCP des menus OpenERP « Cancel Closing Entries » puis « Generate Opening Entries » (Accounting > Periodic Processing > End of Period). Utiliser quand l'écriture OPEJ d'un exercice doit être refaite parce que les écritures des périodes précédentes ont changé.

Le MCP travaille avec des id, pas avec des menus : ne jamais coder un id en dur, les déterminer à chaque fois par requête.

## Règles absolues

- **Ne jamais clôturer un exercice toi-même** (changement d'état de `account.fiscalyear` ou de période) : c'est difficilement réversible. Ce skill ne fait que supprimer et recréer l'écriture OPEJ.
- Toutes les requêtes sont filtrées par société (`company_id`, ids dans les instructions du projet / la mémoire projet). Ne jamais mélanger les sociétés.
- Ne jamais contourner un refus d'OpenERP (par exemple en modifiant `opening_reconciliation` sur un lettrage) sans demande explicite de l'utilisateur.

## 1. Déterminer l'exercice à clôturer (`fy_id`)

1. Si l'utilisateur indique l'exercice (« 22-23 »), chercher son id : `account.fiscalyear`, domaine `company_id` = société, champs `name, code, date_start, date_stop, state, end_journal_period_id`.
2. Sinon, le contexte peut indiquer l'exercice dont la clôture est prête à être actée par une écriture (période précédente de l'exercice suivant déjà ouverte, travaux de clôture terminés, etc.).
3. Si ce n'est pas clair du tout, **demander**.

## 2. Déduire les autres paramètres

- `fy2_id` : obligatoirement l'exercice suivant (`date_start` = `date_stop` de `fy_id` + 1 jour, même société). Clôture de 22-23 → 23-24.
- `period_id` : la période d'ouverture de `fy2_id` : `account.period` avec `fiscalyear_id` = `fy2_id`, `special` = true.
- `journal_id` : le journal de code **OPEJ** de la société : `account.journal`, `code` = OPEJ, `company_id` = société. Son id dépend uniquement de la société.
- `report_name` : « End of Fiscal Year Entry » (valeur par défaut de l'assistant, obtenue par `default_get`).

Si l'une de ces recherches ne renvoie pas exactement un résultat, s'arrêter et demander.

## 3. Relever l'existant avant toute suppression

1. Lire `end_journal_period_id` de `fy_id` (journal-période de fin d'exercice).
2. Si l'état de cette période est `done`, OpenERP refuse l'annulation : le dire à l'utilisateur et s'arrêter.
3. Lister les écritures concernées : `account.move`, domaine `journal_id` = OPEJ, `period_id` = période d'ouverture de `fy2_id`, société. L'annulation supprime **toutes** ces écritures. Noter leur nom, leur montant et le nombre de lignes pour comparer ensuite. Dire à l'utilisateur ce qui sera supprimé.
4. Si `end_journal_period_id` est vide ou si aucune écriture n'existe, passer directement à l'étape 5.

## 4. Cancel Closing Entries

1. `openerp_create` sur `account.open.closed.fiscalyear` avec `{"fyear_id": fy_id}` : renvoie l'id de l'assistant.
2. `openerp_call` : modèle `account.open.closed.fiscalyear`, méthode `remove_entries`, `args` = `[[id_assistant]]`.
3. Vérifier par `account.move` que l'écriture OPEJ de la période d'ouverture de `fy2_id` a disparu. L'écriture d'ouverture de `fy_id` lui-même (autre période) ne doit pas être touchée.

## 5. Generate Opening Entries

1. `openerp_create` sur `account.fiscalyear.close` avec `{"fy_id", "fy2_id", "period_id", "journal_id", "report_name"}`.
2. `openerp_call` : modèle `account.fiscalyear.close`, méthode `data_save`, `args` = `[[id_assistant]]`.
3. L'écriture créée est en **brouillon** avec le nom « / » : la retrouver par `account.move` (journal OPEJ, période d'ouverture de `fy2_id`).

## 6. Valider l'écriture

`openerp_call` : modèle `account.move`, méthode `button_validate`, `args` = `[[id_move]]`. Elle prend alors son numéro de séquence OPEJ/AAAA/NNNN.

## 7. Contrôles à rapporter

- État `posted`, journal OPEJ, période d'ouverture de `fy2_id`, date = début de `fy2_id`.
- Nombre de lignes et montant (`amount`) comparés à l'ancienne écriture ; expliquer tout écart (les écritures des périodes précédentes ont pu changer).
- Les lignes de classe 4 non soldées gardent leur partenaire individuellement dans l'écriture (c'est voulu : mémoire des créances et dettes à lettrer plus tard). Les lignes sont regroupées dans un lettrage d'ouverture (`opening_reconciliation`) : c'est le comportement normal de l'assistant.
- Ne rien écrire d'autre ; indiquer à l'utilisateur les noms et id des écritures supprimée et créée.

## Erreurs connues

- « You can only reconcile journal items with the same partner » à la validation du champ `line_id` : des lettrages d'ouverture existants mélangent des partenaires. Utiliser ce skill (annuler d'abord, puis régénérer) plutôt que délettrer à la main.
- « You cannot unreconcile journal items if they has been generated by the opening/closing fiscal year process » : un lettrage d'ouverture ne se supprime pas directement ; passer par l'annulation de la clôture.
- Le crochet de garde du MCP (`account-guard`, visible par `openerp_whoami`) peut bloquer une opération : rapporter le message tel quel.