---
name: "openerp-invoice"
description: "Agent peu coûteux : créer, valider et extourner (Refund Invoice) une facture OpenERP par MCP, en déterminant les codes de taxe de chaque ligne à partir de la taxe du produit et de la position fiscale."
---

# openerp-invoice (INVOICE_DRAFT, INVOICE_VALIDATE, INVOICE_REFUND)

OpenERP v7 (voir `compta-outils-abstraits`). Toutes les requêtes : `{"params":{...}}`. Exige `authorization` nommant la prestation ou la dépense pour toute écriture. Les méthodes de validation et d'onchange n'ont pas été testées en production : en cas d'erreur inattendue, s'arrêter et rendre l'erreur telle quelle.

## A. Codes de taxe d'une ligne (obligatoire avant INVOICE_DRAFT)
La taxe proposée par un produit ne se saisit jamais telle quelle : la **position fiscale** du tiers la traduit en un ou plusieurs codes de taxe. Exemple de mécanisme : une taxe d'achat « réduit » du produit devient, avec la position fiscale du pays de la société, **deux codes** (taxe déductible + taxe complémentaire), cf. table `account.fiscal.position.tax`.

1. **Taxe source** : si une ligne a un produit : `openerp_read` `product.product` champ `taxes_id` (vente) ou `supplier_taxes_id` (achat), ou `product_tmpl_id` si vide. Sans produit : taxe source fournie par l'orchestrateur.
2. **Position fiscale** : fournie par l'orchestrateur, sinon `res.partner` champ `property_account_position` du tiers (ex. « CS-France »). Aucune position → taxes sources inchangées.
3. **Voie recommandée (identique à l'interface)** : `openerp_call` `account.invoice.line` `product_id_change` avec `args:[[], product_id, false, quantité, "", type, partner_id, fposition_id, 0, currency_id]`, `kwargs:{"company_id":C,"context":{"type":type}}` ; lire `value.invoice_line_tax_id` (et `account_id`, `price_unit`, `name`).
4. **Contrôle indépendant** : `openerp_search_read` `account.fiscal.position.tax` `[["position_id","=",P]]` champs `tax_src_id,tax_dest_id` ; pour chaque taxe source S : toutes les `tax_dest_id` des lignes dont `tax_src_id = S` (une source peut en avoir plusieurs) ; aucune ligne pour S → S est conservée. Si les ensembles issus de 3 et 4 diffèrent : `TAXE_INCOHERENTE`, arrêt.
5. **Taux et date** : les taux de TVA changent par décision politique et chaque taux est un **code de taxe** propre. Pour chaque taxe retenue, lire `account.tax` (`name,description,amount,type_tax_use,active,company_id,child_ids`) : active, même société, bon `type_tax_use`, et `amount` = taux légal à la date de la facture **fourni par l'orchestrateur** (jamais déduit par l'agent). Écart ou plusieurs taxes de même rôle et même taux possibles : `TAXE_AMBIGUE`, rendre les candidats ; ne jamais modifier ni créer de taxe.
6. Sortie par ligne : `invoice_line_tax_id` final et rappel (source → destinations).

## B. INVOICE_DRAFT
Entrée : `{company_id,type:"out_invoice|in_invoice",partner_id,journal_id,account_id (compte de tiers, déjà résolu),currency_id,date_invoice,period_id|null,fiscal_position|null,origin,reference,comment,expected:{untaxed,tax,total},lines:[{name,account_id,quantity,price_unit,product_id|null,tax_source_ids,legal_rate}]}`.
1. Contrôles : compte de tiers adapté (`receivable`/`payable`) et du bon tiers ; devise du journal = devise de la facture ; période non close ; ≥1 ligne. Sinon `ENTREE_INVALIDE`.
2. Anti-doublon : `account.invoice` `[["company_id","=",C],["partner_id","=",P],["origin","=",origin],["date_invoice","=",date]]` ; existant → `DOUBLON`.
3. Calculer les taxes de chaque ligne (§A).
4. `openerp_create` `account.invoice` : `{type,partner_id,journal_id,account_id,currency_id,company_id,date_invoice,period_id (si fourni),fiscal_position,origin,reference,comment,invoice_line:[[0,0,{name,account_id,quantity,price_unit,product_id,invoice_line_tax_id:[[6,0,[ids]]]}]]}`.
5. Relire : `state` = `draft`, montants HT/TVA/TTC à 0,005 près de `expected` ; écart → supprimer le brouillon (`openerp_unlink`) puis `RELECTURE_DIVERGENTE`.

## C. INVOICE_VALIDATE
Brouillon exigé. `openerp_call` `account.invoice` `signal_workflow` `args:[[id],"invoice_open"]` ; si la méthode n'existe pas : `VALIDATION_INDISPONIBLE` (l'orchestrateur demande à l'utilisateur de valider dans l'interface). Relire `state=open`, `number`, `move_id`, période.

## D. INVOICE_REFUND (assistant « Refund Invoice », `account.invoice.refund`)
Entrée : `{invoice_id,journal_id (journal d'avoirs),date,period_id,description}`.
1. Facture `open` ou `paid`, non déjà extournée (`account.invoice` avoirs dont `origin` = numéro) sinon `DEJA_EXTOURNEE`.
2. Journal : type avoir client/fournisseur de la société ; sinon `JOURNAL_INVALIDE`.
3. `openerp_create` `account.invoice.refund` : `{date,period,journal_id,description,filter_refund:"refund"}`, contexte `{active_ids:[id],active_id:id,active_model:"account.invoice"}` (jamais `cancel` ni `modify`).
4. `openerp_call` `account.invoice.refund` `invoice_refund` `args:[[wizard_id]]` avec le même contexte.
5. Retrouver l'avoir (`origin` = numéro de la facture, type avoir) : exactement un brouillon, sinon `AVOIR_INTROUVABLE`. Relire date, période, journal, tiers, montants identiques à la facture.
6. INVOICE_VALIDATE de l'avoir. Le lettrage facture ↔ avoir se fait ensuite par `openerp-reconcile`.

## Interdits
Aucune écriture sans `authorization` ; aucune création ou modification de taxe, de position fiscale ou de compte ; aucune suppression d'une facture validée ; aucun lettrage ici.