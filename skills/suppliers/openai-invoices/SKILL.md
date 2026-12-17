---
name: "openai-invoices"
description: "Retrouver, vérifier, télécharger, nommer et attacher à la transaction bancaire les factures ChatGPT / OpenAI (abonnement Plus, etc.) via le portail Stripe, sans jamais dialoguer avec ChatGPT."
---

# Particularités OpenAI / ChatGPT

Skill générique : Société, n° de TVA et carte de paiement sont dans la mémoire du projet ; les demander et les mémoriser s'ils manquent. Nommage : `invoice-filing`. Upload : `stockage-justificatifs-qonto`.

## Règle absolue
Lire uniquement les pages de facturation. Ne jamais écrire dans une conversation ChatGPT, ne pas ouvrir d'historique de chats.

## Ce qui rend OpenAI différent
- Émetteur : OpenAI OpCo, LLC (Californie), TVA EU OSS. Facturation en **USD** (ex. 20,00 $), TVA 0 % en **autoliquidation** (« Tax to be paid on reverse charge basis »). Vérifier « Bill to » = la Société et son n° de TVA FR.
- La banque convertit en EUR : le montant EUR varie chaque mois (ex. 17,29 à 18,05 € pour 20 $) et une petite ligne `fx_card` suit. Rapprocher par `local_amount` = 20 USD + libellé « OPENAI *CHATGPT SUBSCR » + jour du mois, pas par le montant EUR.
- Une facture par mois, au même jour du mois (ici le 12). Numéros `E23E5236-00NN` consécutifs.
- Deux documents Stripe par paiement (facture et reçu). La facture suffit comme justificatif ; le reçu est optionnel.

## Accès (ce qui a fonctionné)
1. La page chatgpt.com/settings/billing ne passe jamais « idle » : captures d'écran et `find` expirent. `javascript_tool` en lecture (`document.body.innerText`) fonctionne et donne l'historique des transactions (date, statut, montant).
2. Le menu du profil ne s'ouvre pas par script ; un appel API avec le jeton de session est refusé par les garde-fous. **Faire ouvrir le portail Stripe par l'utilisateur** (Paramètres > Compte/Facturation > Gérer), un onglet par facture dans le groupe Chrome.
3. Chaque onglet `invoice.stripe.com/i/...` se lit par `document.body.innerText` : n°, date de paiement, carte, boutons « Télécharger la facture » / « Télécharger le reçu » (des `<button>`, pas de lien).

## Téléchargement
- Clic JS sur le bouton « Télécharger la facture » puis `move_download` immédiat. Nom imposé par Stripe : `Invoice-<n° avec tiret>.pdf` (ex. `Invoice-E23E5236-0041.pdf`), déposé en <1 s.
- Lire chaque PDF (date d'émission, n°, « Bill to », TVA, montant USD) avant renommage.

## Nommage et rangement
`AAAAMMJJ OpenAI E23E5236-00NN.pdf` (date d'émission de la facture), puis upload sur la transaction bancaire (vérifier d'abord que la transaction n'a pas de pièce), puis `Chargées Qonto/<année>`. Vérification finale par une seule requête `list_transactions` (attachment_ids non vides).

## Pièges
- Ne pas confondre les abonnements ChatGPT (Stripe, E23E5236) avec la facturation API OpenAI (platform.openai.com), qui a un autre portail.
- Si un mois manque dans l'historique, il y a peut-être eu un changement de plan ou de carte : vérifier avant de conclure.
- Ne jamais saisir de mot de passe ni de code ; session expirée = demander à l'utilisateur de se reconnecter.