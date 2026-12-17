---
name: "manychat-invoices"
description: "Retrouver, vérifier, nommer et attacher à la transaction bancaire les factures ManyChat (abonnement Pro) d'une société, depuis le portail ManyChat ou les courriels de facture."
---

# Factures ManyChat

Skill générique : aucune adresse e-mail, aucun identifiant de compte ni numéro de TVA n'est écrit ici. Les adresses de connexion et de facturation de la Société, ainsi que le dossier de réception du lien de connexion, sont dans la **mémoire persistante du projet** (« Automatisation de la comptabilité »). S'ils n'y sont pas, les demander à l'utilisateur et les mémoriser.

Pour le nommage/rangement, voir **invoice-filing**. Pour l'attache à la transaction bancaire, voir **stockage-justificatifs-qonto**. Pour la méthode générale, voir **methode-recuperation-justificatifs**.

## Ce qui rend ManyChat différent

- Abonnement **mensuel en USD** (ex. 15 USD), payé par carte, TVA à 0 (prestataire hors UE). La banque ajoute une petite ligne de frais de change `fx_card` : rapprocher la transaction par **montant en USD + jour + libellé**, pas par le montant en euros.
- Les factures sont **numérotées en séquence** : `<identifiant de compte>-<n>`, un numéro par mois, sans trou. Une liste de n° manquants se déduit donc des mois sans pièce.
- **Il n'y a pas de PDF téléchargeable** : le portail affiche une page HTML « Invoice » (adresse `.../billing/viewInvoice?invoice_id=<n>`). Les PDF existants ont été obtenus par **impression du navigateur en PDF** (Skia/PDF, titre « <Société> - Manychat Invoice »).
- Chaque mois ManyChat envoie aussi un **courriel « <Société> - Manychat Invoice »** à l'adresse de facturation, avec le détail dans le corps (pas de pièce jointe). Il sert de contrôle (n°, date, montant), pas de justificatif d'origine.
- **L'adresse de facturation n'est pas forcément l'adresse de connexion.** Si ManyChat répond « This email isn't registered », ne **pas** créer de compte : utiliser l'adresse de connexion notée en mémoire.

## Accès au portail

1. Ouvrir le portail dans Chrome (l'onglet peut déjà être connecté). Sinon, saisir l'adresse de connexion (mémoire) : ManyChat envoie un **lien de connexion à usage unique** par e-mail.
2. Récupérer ce lien dans Proton Mail (**jamais Gmail**), dans le dossier de tri associé à l'adresse de connexion (voir mémoire). Le dossier INBOX peut être vide à cause des règles de tri : lister d'abord les dossiers (`get_folders`) puis lire le dossier concerné. Pour lire le courriel, utiliser `get_email_by_id` avec le paramètre `emailId`.
3. Ouvrir le lien dans l'onglet ManyChat, puis cliquer sur « Sign In » s'il demande une confirmation. Le lien expire vite et ne sert qu'une fois.
4. Aller dans **Settings → Billing → Invoices → View Billing History**. La liste « Subscription Invoices » donne n°, date, montant, taxe et un lien « View Invoice ».

## Lecture de la liste (JavaScript dans la page)

`document.body.innerText` donne la liste. Les liens se lisent par `Array.from(document.querySelectorAll('a')).filter(a=>/View Invoice/i.test(a.innerText)).map(a=>a.getAttribute('href'))`.
⚠ Un `fetch` dont le résultat renvoie des en-têtes ou des cookies est bloqué par l'outil : ne renvoyer que le type de contenu, la taille et le statut.

## Vérification avant nommage

Sur la page de chaque facture : **Billed to = la Société**, n° de TVA de la Société, **Invoice ID**, **Invoice Date** (date du document), montant et période. La date de facturation est celle du document (le 17 du mois), pas la date d'impression.

## Nommage et rangement

`AAAAMMJJ Manychat <identifiant de compte>-<n>.pdf` (date = Invoice Date), dans `Factures reçues` puis `Chargées Qonto/<année>` une fois attachée (skill invoice-filing).

## Obtenir le PDF

Méthode fiable : **impression en PDF depuis Chrome** de la page de facture (Ctrl+P → Enregistrer au format PDF), puis `move_download` vers le dossier. Cette étape se fait dans le Chrome de l'utilisateur : l'extension Claude in Chrome ne sait pas imprimer.
À éviter : la conversion locale de la page HTML en PDF par LibreOffice donne une mise en page dégradée (2 pages, tableaux éclatés) ; ne pas l'utiliser comme justificatif sans accord de l'utilisateur. L'installation de paquets (pip) sur la machine de l'utilisateur peut être refusée.

## Attacher à la transaction bancaire

Skill **stockage-justificatifs-qonto** : `list_transaction_attachments` d'abord (éviter les doublons), puis envoi, puis contrôle. Rapprocher chaque facture à la transaction du même jour (17 du mois) et du même montant en USD.