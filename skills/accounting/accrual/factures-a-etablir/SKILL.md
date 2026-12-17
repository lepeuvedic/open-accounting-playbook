---
name: "factures-a-etablir"
description: "Traiter une facture à établir (FAE) à une échéance de TVA ou à la clôture, sur demande explicite : proposer la vraie facture ; sinon FAE en vraie facture client puis annulation de facture."
---

# Factures à établir (FAE)

Organisation, outils, autorisations et langue : `compta-outils-abstraits`. Comptes : `compta-resolution-compte`. Factures, taxes et position fiscale : `openerp-invoice`. Spécificités de la société : mémoire projet.

## Quand
- À chaque échéance de TVA (fin de trimestre) pour des services déjà réalisés : la TVA sur les services est exigible immédiatement, donc la TVA collectée **normale** est utilisée (elle majore la TVA collectée de la période ; l'extourne crée une TVA collectée négative au début de la période suivante).
- À la clôture de l'exercice.
- **Uniquement sur demande explicite.** Une FAE n'a pas de trace comptable propre : toujours proposer d'établir la vraie facture à la place.

## Principe : toujours une vraie facture, extournée par annulation de facture
Pas d'écriture de journal des ventes ni d'opérations diverses : le rapport de TVA ne tient pas compte d'une écriture équivalente dans les journaux d'ouverture ou d'opérations diverses. La FAE est une **facture client** (produits de vente de services standard) dont seul le **compte de tiers est le compte « clients – factures à établir »**. Son extourne est une **annulation de facture** (« Refund Invoice ») dans le journal des avoirs clients.

## Spécifications de comptes (à résoudre par `compta-resolution-compte`)
| Rôle | Préfixe indicatif | Chemin attendu (parents) |
|---|---|---|
| Clients – factures à établir (compte de tiers de la facture) | 4181 | Clients et comptes rattachés › Clients – factures à établir |
| Produit | celui des ventes de services habituelles du client (LEDGER) | déduit de l'historique |
| TVA collectée | portage par la taxe de vente normale (pas de compte à saisir) | — |
| Produits constatés d'avance (part postérieure à la clôture) | 487 | Comptes de régularisation › Produits constatés d'avance |

## Phase 1 – Analyse de l'existant (toujours en premier)
Les phases d'émission et d'extourne ne se suivent jamais immédiatement. Commencer par :
1. lister les **FAE déjà enregistrées** : factures client dont le compte de tiers est le compte FAE résolu, état validé ; pour chacune chercher l'avoir d'extourne (origine = numéro de la FAE) ;
2. classer : FAE **non extournées** (à traiter), extournées mais **non lettrées** (compléter par RECONCILE), complètes ;
3. pour chaque FAE non extournée, appliquer la règle de la phase 4.

## Phase 2 – Proposer d'abord la vraie facture
Question (dans la langue de l'utilisateur) : « Puis-je établir la facture réelle maintenant plutôt qu'une facture à établir ? » Si oui : la facture réelle suffit (TVA comprise), arrêt. Sinon continuer.

## Phase 3 – FAE
Questions : client, prestation, période réalisée, montant HT et base, taxes selon la position fiscale du client (`openerp-invoice`), date de la FAE (fin de trimestre ou d'exercice), part postérieure à la clôture (PCA). Récapitulatif (comptes avec chemin complet) pour l'`authorization` nommant la prestation. Puis :
1. INVOICE_DRAFT : facture client, compte de tiers = compte FAE résolu, lignes en produits de services, taxes calculées par `openerp-invoice`, date = date de la FAE, référence « FAE <exercice>/<n> ».
2. **Commentaire obligatoire** de la facture : « FACTURE À ÉTABLIR (FAE) au <date> pour <prestation> (<période>), base de calcul : <base>. Ce n'est pas une facture définitive. Elle sera extournée par une annulation de facture (avoir, fonction Refund Invoice) datée du <date d'extourne : premier jour de la période suivante>. La facture réelle sera émise en totalité. »
3. INVOICE_VALIDATE. Part postérieure à la clôture : produit constaté d'avance associé selon le précédent de la société, extourné de la même façon.

## Phase 4 – Extourne : conditions
- FAE à une échéance **intermédiaire** (fin de trimestre dans l'exercice) : l'extourne peut être écrite dès que la période suivante existe et est ouverte.
- FAE à la **date de clôture de l'exercice** : l'extourne ne peut être écrite qu'après la clôture et l'ouverture de l'exercice suivant (écriture d'ouverture existante et validée). Sinon erreur claire et arrêt : `EXERCICE_NON_OUVERT : continuer le traitement de clôture jusqu'à la clôture de l'exercice et l'ouverture de l'exercice suivant avant d'écrire l'extourne de la FAE`.

## Phase 5 – Extourne
1. INVOICE_REFUND : journal des avoirs clients, date = date d'extourne indiquée dans le commentaire, période correspondante, motif « Extourne FAE <n> », avoir en brouillon puis INVOICE_VALIDATE.
2. RECONCILE facture FAE ↔ avoir (compte FAE, même tiers).
3. La vraie facture est émise **en totalité** plus tard.

## Compte rendu
FAE (numéro, trimestre de TVA), avoirs, lettrages, avertissements de dérive de comptes, points à valider.

## Interdits
Aucune FAE sans demande explicite et sans autorisation nommée ; aucune écriture directe de ventes, d'opérations diverses ou d'ouverture à la place de la facture et de l'avoir ; aucun compte en dur ; jamais de clôture d'exercice.