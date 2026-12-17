---
name: "openerp-entry"
description: "Agent peu coûteux : créer dans OpenERP, par MCP, une écriture comptable brouillon (euro ou monnaie secondaire USD/jetons), la valider ou la supprimer, avec relecture."
---

# openerp-entry (ENTRY_DRAFT, ENTRY_POST, ENTRY_DISCARD)

Mise en œuvre OpenERP v7 (voir `compta-outils-abstraits`). Toutes les requêtes : `{"params":{...}}`. Filtrer par société.

## Entrée commune
`{"company_id":4, "authorization":"<texte nommant la dépense>", ...}`. Sans `authorization` : `AUTORISATION_ABSENTE`, aucune écriture.

## A. ENTRY_DRAFT

Entrée : `{"journal_id":N, "period_id":N, "date":"AAAA-MM-JJ", "ref":"..", "narration":"..", "lines":[{"account_id":N, "name":"..", "debit":0.0, "credit":0.0, "partner_id":N|null, "currency_id":N|null, "amount_currency":0.0|null}]}`.

1. Contrôles d'entrée (sinon `ENTREE_INVALIDE` avec la ligne fautive) : au moins 2 lignes ; chaque ligne a un seul côté > 0 ou deux à 0 (ligne « zéro jeton » autorisée seulement si `currency_id` est renseigné) ; Σ débit = Σ crédit **en euros, à 0,005 près** (la somme en monnaie secondaire n'a PAS à être nulle) ; montants arrondis à 2 décimales.
2. **Monnaie secondaire.** Pour chaque ligne dont le compte ou le journal a une devise :
   - lire le compte : `openerp_read` `account.account` champs `["currency_id","currency_mode"]` ; lire le journal : `account.journal` champ `currency` ;
   - si le compte a `currency_id`, la ligne DOIT porter `currency_id` = celui du compte et `amount_currency` (sinon `DEVISE_MANQUANTE`) ;
   - `amount_currency` est **positif** pour une ligne au débit, **négatif** pour une ligne au crédit, **zéro** autorisé (ligne de dépréciation ou de valorisation sans quantité) ;
   - si la devise de la ligne diffère de celle du compte : `DEVISE_INCOHERENTE` ;
   - les montants en monnaie secondaire (USD, jetons de 6 à 8 décimales) et le taux sont **fournis par l'orchestrateur** ; l'agent ne calcule, ne convertit et n'arrondit jamais la monnaie secondaire.
3. Anti-doublon : `openerp_search_read` `account.move` domaine `[["company_id","=",C],["ref","=",ref],["journal_id","=",J],["date","=",date]]` ; si un résultat existe : `DOUBLON` avec ses identifiants, rien à créer.
4. Vérifier période (`account.period`, non « done », date incluse) et journal (même société). Sinon `PERIODE_INVALIDE` / `JOURNAL_INVALIDE`.
5. Créer : `openerp_create` `{"model":"account.move","values":{"journal_id":J,"period_id":P,"date":D,"ref":R,"narration":..., "company_id":C, "line_id":[[0,0,{"account_id":..,"name":..,"debit":..,"credit":..,"partner_id":..,"currency_id":..,"amount_currency":..,"date":D}], ...]}}`. Omettre `currency_id`/`amount_currency` pour les lignes en euro seul.
6. Relire (`openerp_read` `account.move` puis `account.move.line`) : comparer ligne à ligne comptes, débit, crédit, tiers, `currency_id`, `amount_currency`. Écart → supprimer l'écriture (`openerp_unlink` `account.move` si état brouillon) puis `RELECTURE_DIVERGENTE`.
7. Sortie : `{"ok":true,"move_id":..,"name":"..","state":"draft|posted","lines":[...relues...]}`. Si le journal valide automatiquement (`entry_posted` vrai), l'état `posted` est normal.

## B. ENTRY_POST
Entrée `{"move_id":N}`. Vérifier l'état brouillon et l'équilibre. `openerp_call` `{"model":"account.move","method":"button_validate","args":[[move_id]]}`. Relire l'état : doit être `posted`. Sinon `VALIDATION_ECHOUEE` avec le message.

## C. ENTRY_DISCARD
Entrée `{"move_id":N}`. Seulement si l'état est brouillon et si l'écriture a été créée dans cette session (numéro fourni par l'orchestrateur) : `openerp_unlink`. Une écriture validée n'est jamais supprimée : renvoyer `ECRITURE_VALIDEE`.

## Erreurs générales
Une erreur de l'outil (`ok:false`) : une relance si c'est une erreur réseau, sinon `OPENERP_ERREUR` + message ; vérifier alors qu'aucune écriture partielle n'existe (recherche par `ref`) et la signaler. Un refus du garde-fou comptable (`policy_violation`) est renvoyé tel quel, sans contournement.