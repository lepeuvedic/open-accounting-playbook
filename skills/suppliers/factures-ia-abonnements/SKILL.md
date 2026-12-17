---
name: "factures-ia-abonnements"
description: "Retrouver, vérifier, nommer et attacher à la transaction bancaire les factures Anthropic (abonnement Pro/Max, crédits d'usage prépayés) d'une société, avec téléchargement assisté par l'utilisateur."
---

# Factures Anthropic

Skill générique : les identifiants (société, adresses, numéros de compte) sont dans la mémoire du projet, jamais ici. Pour le nommage/rangement voir **invoice-filing**, pour le chargement Qonto voir **stockage-justificatifs-qonto**.

## Ce qu'on cherche
- Émetteur : Anthropic, PBC (San Francisco). Débit par carte, un paiement bancaire par facture.
- Deux familles : abonnement (ex. « Claude Pro », annuel) et crédits prépayés (« Prepaid extra usage »). Chaque achat de crédits = une facture et un paiement distincts, parfois à un jour d'intervalle.
- Les numéros sont **séquentiels** : `Invoice-<préfixe de 8 caractères>-<NNNN>.pdf`, avec NNNN = 0001, 0002, 0003… Le préfixe est propre au compte. Un trou dans la séquence signifie qu'une facture manque : la chercher.
- TVA : prestataire hors UE, facture à 0 % avec mention d'autoliquidation (reverse charge).

## Où les trouver
1. **Courriel** : expéditeur de type `invoice+statements@mail.anthropic.com`, pièces `Invoice-*.pdf` et `Receipt-*.pdf`. Chercher dans la messagerie du projet (voir mémoire). Les crédits prépayés n'envoient pas toujours de courriel.
2. **Portail** : Réglages > Facturation du compte (et la facturation de la Console API si ce sont des crédits API). Historique des factures avec un lien de téléchargement par ligne.

## Téléchargement assisté (méthode recommandée)
Sur claude.ai, Claude in Chrome refuse d'exécuter du JavaScript sans approbation, et la page de facturation peut ne jamais devenir « idle » (captures et lecture de page en erreur). Ne pas insister :
1. Demander à l'utilisateur de cliquer sur les liens de téléchargement des factures voulues, sans qu'on lui demande d'identifiants.
2. Le nom de fichier est prévisible : `Invoice-<préfixe>-<NNNN>.pdf`. Si le préfixe est connu (mémoire ou fichier déjà rangé), appeler `move_download` avec le nom exact et le dossier `Factures reçues` de la société (chemin Windows absolu). Le fichier doit avoir moins de 5 minutes.
3. Si le nom n'est pas devinable (autre format), le lire dans la page de téléchargement avec `get_page_text` / `read_page` / `find`, ou demander à l'utilisateur le nom exact affiché dans la barre de téléchargement.
4. L'utilisateur peut cliquer sur la mauvaise ligne : toujours lire le PDF et ne pas se fier au numéro demandé.

## Vérification (toujours lire le PDF)
- `read_pdf_content` (paramètre `pdf_path`). Relever : numéro de facture, **date d'émission**, montant, description, « Bill to » = la société.
- Le numéro de facture se **copie depuis le texte du PDF**, jamais depuis un nom de fichier existant (une coquille a déjà été propagée ainsi).
- Nom : `AAAAMMJJ Anthropic <préfixe>-<NNNN>.pdf` avec la date d'émission du document. Complément libre possible (ex. « Claude Pro 1an »).

## Rapprochement avec la banque
- Un paiement ↔ une facture, même montant, même jour (attention au fuseau : un paiement tardif le soir apparaît en UTC sur le jour suivant). Lire la note de la transaction au moindre doute.
- Si deux fichiers portent le même numéro de facture, c'est un doublon même si les octets diffèrent (re-téléchargement) : ne pas le charger, le mettre dans `_doublons à confirmer` et demander validation. Pas de suppression sans accord.
- Contrôler avec `list_transaction_attachments` avant de charger (une facture et un reçu sont deux documents distincts, pas des doublons).

## Fin
Charger sur la transaction bancaire (voir stockage-justificatifs-qonto), vérifier la pièce jointe, puis déplacer le fichier dans `Chargées Qonto/<année>`.