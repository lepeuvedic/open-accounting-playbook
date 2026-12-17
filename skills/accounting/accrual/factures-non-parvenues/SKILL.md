---
name: "factures-non-parvenues"
description: "Traiter une facture non parvenue (FNP) : vraie facture fournisseur à la clôture, extourne par annulation de facture à l'ouverture de l'exercice suivant. Sur autorisation explicite nommant la dépense."
---

# Factures non parvenues (FNP)

Procédure en termes d'écritures, indépendante du logiciel. Organisation, outils abstraits, autorisations et langue : `compta-outils-abstraits`. Comptes : `compta-resolution-compte` (spécification = préfixe + chemin des libellés parents ; jamais un numéro seul). Factures et taxes : `openerp-invoice` (ou l'outil équivalent). Spécificités de la société : mémoire projet.

## Principe : toujours une vraie facture
Une FNP n'est jamais une simple écriture de journal : le rapport de TVA ne tient pas compte des écritures équivalentes des journaux d'opérations diverses ou d'ouverture. La FNP est donc une **facture fournisseur** saisie à la date de clôture, et son extourne est une **vraie annulation de facture** (avoir fournisseur, fonction « Refund Invoice »), passée à la date d'ouverture de l'exercice suivant.

Consequences attendues en comptabilité : la ligne de compte de tiers de la FNP survit individuellement dans l'écriture d'ouverture, la charge est résumée dans le résultat ; à l'ouverture, l'avoir est lettré au niveau du compte de tiers, et une charge de signe opposé (charge anticipée dans le résultat précédent) apparaît dans l'exercice qui s'ouvre.

## Rôles de comptes (spécifications à résoudre ; préfixes indicatifs du plan français)
| Rôle | Préfixe indicatif | Chemin (libellés des parents) à confronter au plan |
|---|---|---|
| Fournisseurs – factures non parvenues | 4081 (immobilisations : 4084) | Fournisseurs et comptes rattachés › Fournisseurs – factures non parvenues |
| TVA sur factures non parvenues (hors déclaration) | 44586 | État – TVA › TVA sur factures non parvenues |
| Avances et acomptes versés (paiement sans facture) | 4091 | Fournisseurs – avances et acomptes |
| Charge ou immobilisation | celui des factures habituelles du fournisseur (LEDGER) | déduit de l'historique |
Les chemins sont indicatifs : la résolution compare avec le plan réel (dérive ou écart signalés).

## Phase 0 – Déclenchement
- Rare : **ne jamais lancer sans demande explicite nommant la dépense.**
- À chaque clôture, poser (dans la langue de l'utilisateur) : « Des dépenses de l'exercice ont-elles été supportées ou payées par un tiers, donc absentes des comptes, dont le fait générateur relève de l'exercice, en particulier l'électricité ou toute facturation annuelle ? »

## Phase 1 – Analyse de l'existant (lectures en parallèle)
1. FNP déjà enregistrées : factures fournisseur dont le compte de dette est le compte FNP résolu, pour l'exercice et les précédents. Pour chacune : existe-t-il l'avoir d'extourne ? sont-ils **lettrés** (compte FNP et compte de TVA sur FNP) ? Compléter le lettrage manquant (RECONCILE) après accord.
2. Candidats : paiements non lettrés en comptes de tiers (fournisseurs, avances, notes de frais, associés) sur l'exercice (LEDGER `reconciled: no`).
3. Situation de l'exercice suivant : l'**écriture d'ouverture** de l'exercice qui suit existe-t-elle et est-elle validée ?
Présenter l'existant ; ne rien écrire.

## Phase 2 – Questions (langue de l'utilisateur)
1. Dépense concernée (nom, fournisseur, période couverte) ; 2. rechercher la facture **ou** traiter en FNP ? **Exception** : si l'usage ou la loi fait que la facture n'existe pas à la clôture (énergie annuelle), ne pas proposer de la rechercher ; demander seulement la confirmation de traiter en FNP ; 3. montant HT estimé et base d'estimation, taux de TVA à la date de clôture, comptes retenus.

## Phase 3 – Facture FNP (fin d'exercice)
Résumé soumis pour `authorization` (comptes résolus avec chemin complet, montants, date, journal, taxes). Puis, une écriture à la fois :
1. INVOICE_DRAFT : facture fournisseur ; tiers = fournisseur (ou pratique précédente de la société) ; compte de dette = compte FNP résolu ; date et période = clôture ; lignes sur le compte de charge ou d'immobilisation ; **taxe = la taxe dont le compte de TVA est le compte TVA sur FNP** (trouvée par `openerp-invoice` ; si introuvable ou ambiguë : `CONTEXTE_INSUFFISANT`, ne pas en créer) ; référence fournisseur « FNP <exercice>/<n> » ; origine = document d'estimation ; commentaire : « FNP au <date> : <dépense>, estimation <base>. Facture non parvenue à extourner par annulation de facture à l'ouverture de l'exercice suivant. »
2. INVOICE_VALIDATE.
3. Biens stockables : écritures de stock associées (ENTRY_*) et leur extourne d'abord à l'ouverture.

## Phase 4 – Extourne à l'ouverture
**Précondition vérifiée** : l'écriture d'ouverture de l'exercice suivant existe et est validée. Sinon erreur claire : `EXERCICE_NON_OUVERT : continuer le traitement de clôture jusqu'à la clôture de l'exercice et l'ouverture de l'exercice suivant avant d'écrire l'extourne de la FNP`. Ne rien écrire.
Sinon :
1. INVOICE_REFUND de la FNP : avoir fournisseur, date = premier jour de l'exercice suivant, période d'ouverture, motif « Extourne FNP <n> ». Journal : un journal lu par le rapport de TVA à cette date. Si possible le journal d'ouverture, **mais seulement s'il est lu par le rapport de TVA** (à confirmer par la mémoire projet ou l'utilisateur) ; sinon le journal des avoirs d'achat.
2. INVOICE_VALIDATE de l'avoir.
3. RECONCILE : ligne de tiers de la FNP ↔ ligne de tiers de l'avoir (compte FNP) ; lettrer aussi les lignes du compte de TVA sur FNP si le compte l'autorise.
4. Arrivée de la vraie facture : la saisir **en totalité** ; la FNP et son avoir se compensent.

## Compte rendu
FNP traitées (numéros), avoirs, lettrages faits et restants, avertissements de dérive de comptes, points à valider.

## Interdits
Aucune FNP sans autorisation nommée ; aucune simple écriture à la place de la facture ; aucun compte en dur ; aucune extourne avant l'ouverture de l'exercice suivant ; aucun délettrage ; jamais de clôture d'exercice.