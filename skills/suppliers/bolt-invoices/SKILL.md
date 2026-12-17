---
name: "bolt-invoices"
description: "Retrouver, vérifier, nommer et attacher à la transaction bancaire les factures Bolt (courses VTC) d'une société, à partir du rapport mensuel Bolt Business et des courriels de récapitulatif."
---

# Factures Bolt

Skill générique : adresse de réception et identifiants sont dans la mémoire du projet, jamais ici. Nommage/rangement : **invoice-filing**. Chargement : **stockage-justificatifs-qonto**.

## Principe
Bolt émet **une facture PDF par course**. Le paiement bancaire correspond au montant « Facturé » de la course (remises et pourboires font différer ce montant du total TTC).

## Où les trouver
1. Les courriels « Récapitulatif de votre course du <date> » (expéditeur receipts-france@bolt.eu) **n'ont pas de PDF** : ils servent à identifier la course, l'heure et le montant.
2. Le courriel mensuel « Bolt Business » joint un **CSV** avec une colonne `user_invoice_link` (lien `doclink.live.boltsvc.net/invoice/pdf?i=…&k=…`). Le texte du CSV est exposé dans `attachmentText` par la messagerie.
3. Messagerie du projet (voir mémoire), index à resynchroniser avant recherche (l'index peut être périmé).

## Téléchargement
`fetch_pdf_from_url` (s'exécute sur l'ordinateur de l'utilisateur) avec `destination_dir` = dossier `Factures reçues` de la société et `filename` imposé. Ne pas écrire hors des dossiers connectés.

## Vérification
- Lire chaque PDF : numéro de facture, date de la course, montant, société facturée.
- Rapprocher course ↔ paiement bancaire par **date et montant « Facturé »**. Les 4 derniers chiffres de carte imprimés par Bolt ne sont **pas** un critère de rapprochement : ne pas s'en servir et ne pas en tirer d'hypothèse.
- Nom : `AAAAMMJJ Bolt <n° de facture>.pdf` (date du document).

## Fin
Charger sur le paiement correspondant, vérifier la pièce jointe, puis déplacer dans `Chargées Qonto/<année>`.