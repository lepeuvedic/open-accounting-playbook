---
name: "methode-recuperation-justificatifs"
description: "Méthode pas à pas pour retrouver, vérifier, nommer, attacher à Qonto et classer les factures d'un fournisseur pour une liste de transactions sans justificatif."
---

# Méthode de récupération de justificatifs (générique)

Ce skill est générique. Les éléments propres au déploiement (société, TVA, identifiants de compte, comptes Qonto) sont dans la mémoire du projet « Automatisation de la comptabilité ». Les skills de fournisseur (github-invoices, proton-invoices, openai-invoices…) complètent ce skill.

## 0. Garde-fous
- Vérifier la société Qonto connectée (get_organization) avant tout. Si ce n'est pas la bonne, demander à l'utilisateur de reconnecter l'extension.
- Source de vérité des paiements : Qonto. Lire la note de la transaction. Une facture peut couvrir plusieurs paiements, un paiement peut être groupé.
- Ne jamais saisir de mot de passe ni de clé de sécurité. Si un portail affiche un écran de connexion, s'arrêter, le dire, attendre l'utilisateur.
- Pas de suppression ni de retrait de pièce sans accord explicite de l'utilisateur.
- Ne pas tirer de chiffres d'un comptage manuel : donner les comptes issus d'une requête Qonto unique, avec son filtre.

## 1. Lister les transactions à justifier
1. list_transactions sur le compte principal (sort_by settled_at:asc, with_attachments=false, side=debit pour les paiements). Ne pas demander une page énorme (per_page=1000 produit un fichier illisible) : per_page=60 suffit en général pour une année.
2. Retenir : montant non nul, attachment_required=true, attachment_lost=false, aucune pièce.
3. Regrouper par fournisseur. Les frais Qonto (operation_type qonto_fee) sont à traiter à part : pas de facture, voir le relevé mensuel.

## 2. Chercher d'abord en local
- Dossier de la société : Comptabilité/Factures reçues (racine, Chargées Qonto/<année>, Traitées/<période>).
- Comparer par empreinte (md5sum) pour détecter les doublons : un nom différent ne prouve rien, une empreinte identique prouve l'identité.
- Lire chaque PDF (PDF Tools read_pdf_content) : émetteur, date de facture, numéro, montant TTC, entité facturée (nom, adresse, n° TVA FR88 de la société).
- Rapprocher transaction et facture par fournisseur, montant et date (la date de facture peut précéder le paiement). Un écart de montant, même de 1 €, bloque l'attachement : le signaler, ne pas charger.

## 3. Récupérer sur le portail du fournisseur (si absent en local)
- Utiliser le navigateur déjà connecté de l'utilisateur. Si l'écran de connexion apparaît : arrêt, demander la connexion.
- Les pages à connexion ouverte en continu bloquent get_page_text (« document idle »). Utiliser javascript_tool pour lire le DOM et les URL.
- Pour télécharger : un lien <a download> déclenché dans la page, ou le bouton de téléchargement du site. Un clic sur un lien sans l'attribut download ouvre seulement un aperçu.
- Déplacer ensuite le fichier avec move_download (fichier de moins de 5 min, nom exact). Un second téléchargement du même nom reçoit le suffixe « (1) » : utiliser ce nom.
- Vérifier le PDF obtenu (étape 2) avant tout chargement. Un PDF peut être très lourd (ex. 1,5 Mo) : sans importance.

## 4. Nommer et classer (skill invoice-filing)
- Nom : AAAAMMJJ <Fournisseur> <n° de facture>.pdf, avec la date lue sur le document.
- Avant chargement : Factures reçues (racine). Après chargement Qonto : Chargées Qonto/<année de la facture>. Après saisie OpenERP : Traitées/<AAAA>Q<t>.
- Avant tout déplacement, vérifier l'absence de collision (ne jamais écraser). Ne rien supprimer : mettre les doublons dans « _doublons à confirmer » et demander.

## 5. Charger dans Qonto (skill stockage-justificatifs-qonto)
1. list_transaction_attachments : s'il y a déjà une pièce, comparer (nom, taille, contenu) avant d'ajouter.
2. request_attachment_upload (file_name, content_type application/pdf, size_bytes). L'URL présignée expire en 15 min.
3. PUT des octets via device_bash avec curl : mettre l'URL dans un fichier par heredoc 'EOF' puis curl -X PUT -H 'Content-Type: application/pdf' --data-binary @fichier "$(cat url.txt)". Attendre HTTP 200. Ne pas écrire l'URL entre apostrophes dans la ligne de commande.
4. upload_attachment (target=transaction, transaction_id, idempotency_key UUID).
5. Vérifier avec list_transaction_attachments : nom (les espaces deviennent des underscores) et taille identiques.
6. Si la transaction porte déjà une pièce qui ne correspond pas (autre date, autre numéro), la signaler sans la retirer.

## 6. Rapport
Par fournisseur : chargé / ignoré (doublon + raison) / bloqué (portail, montant, connexion). Chiffres issus d'une requête Qonto. Proposer les doublons à supprimer, ne pas les supprimer.

## Pièges rencontrés
- Index de messagerie périmé : vérifier la date de dernière synchronisation avant de conclure qu'un mail n'existe pas.
- Les dossiers Téléchargements ne sont pas toujours accessibles : demander à l'utilisateur de déposer les fichiers dans Factures reçues.
- Les appels de messagerie peuvent expirer (80 s) : ils sont en lecture seule, on peut les relancer.