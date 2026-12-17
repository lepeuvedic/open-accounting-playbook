---
name: "factures-html-vers-pdf"
description: "Transformer en PDF fidèle (sans cadre de messagerie) une facture ou un reçu reçu uniquement sous forme de mail HTML, puis le nommer, le charger sur Qonto et le classer."
---

# Factures reçues uniquement en HTML → PDF

Certains fournisseurs n'envoient aucun PDF : la facture ou le reçu est le corps HTML du mail. Imprimer depuis le client de messagerie réduit la page pour y loger les en-têtes (expéditeur, objet, date) : ce n'est pas un justificatif propre. Ce skill produit un PDF pleine page du seul contenu de la facture.

Les éléments propres au déploiement (société, boîte et dossier de réception, dossiers locaux) sont dans la mémoire du projet : les y lire, ne jamais les écrire ici.

## 1. Retrouver le mail

- Source : la messagerie du projet (jamais une autre boîte). `search_emails` avec `folder` = dossier/étiquette de la société, `from` = domaine du fournisseur, `dateFrom` = quelques jours avant. Une recherche sans `folder` peut dépasser le délai de l'outil : toujours préciser le dossier.
- `get_email_by_id` renvoie le champ `html` (et `text`). Le texte brut sert de contrôle des chiffres.
- Une facture HTML n'a pas de pièce jointe (`hasAttachments: false`) : ne pas chercher de PDF.

## 2. Préparer le HTML

- Reconstruire un HTML minimal et autonome : conserver la structure, les textes, le tableau des lignes, les montants, la TVA, le total, les mentions légales et le logo.
- Retirer ce qui n'est pas le document : pixel espion (image 1x1), liens de suivi redirigés, boutons de réseaux sociaux, éléments cachés. Laisser les liens sans attribut `href` (sinon le PDF contient des annotations de lien vers une adresse sans rapport).
- Ne rien modifier du contenu. Comparer chaque montant, date et numéro avec la version texte du mail.
- Le logo est distant : il s'affiche seulement si le navigateur a accès au réseau.
- Ne pas déposer ce fichier de travail dans les dossiers de comptabilité ; s'il y en a eu un, le signaler pour suppression.

## 3. Fabriquer le PDF : Claude in Chrome, pas le navigateur intégré

Le navigateur intégré ne convient pas : il n'accepte que des URL http(s) (ni `file://`, ni `data:`), n'ouvre aucune boîte d'impression et n'écrit pas les téléchargements dans le dossier Téléchargements. Utiliser Claude in Chrome.

1. Ouvrir un nouvel onglet sur une page https neutre (ex. `https://example.com`).
2. Via `javascript_tool` : `document.open(); document.write(html); document.close();` avec le HTML préparé.
3. Charger `html2pdf.js` (cdnjs, version 0.10.1). **Charger un script tiers exige l'accord explicite de l'utilisateur dans la conversation** : le contrôle automatique le refuse sinon. Demander, ne pas contourner.
4. Attendre ~1,5 s (chargement du logo), puis générer et déclencher le téléchargement avec le nom définitif :
   `html2pdf().set({margin:[10,10,10,10], image:{type:'jpeg',quality:0.98}, html2canvas:{scale:2,useCORS:true}, jsPDF:{unit:'mm',format:'a4',orientation:'portrait'}}).from(document.querySelector('center')).outputPdf('blob')`, puis un `<a download="AAAAMMJJ Fournisseur n°.pdf">` sur `URL.createObjectURL(blob)`.
5. Aussitôt après, `move_download` avec le nom exact du fichier vers le dossier cible (le fichier doit avoir moins de 5 minutes).
6. Fermer l'onglet créé.

Limites à connaître : le PDF est une image (texte non sélectionnable, ~250 Ko) ; un reçu long peut tenir sur plusieurs pages (ajuster `pagebreak`). L'extraction de texte ne fonctionne pas dessus : vérifier avec `qpdf --show-npages` et un rendu image (`pdftoppm`), pas avec `pdftotext`.

## 4. Date et nom du fichier

Suivre le skill `invoice-filing` : `AAAAMMJJ Fournisseur n°.pdf`, avec la date imprimée sur le document.

Piège : les fournisseurs américains impriment souvent la date au format MM/JJ/AAAA (`01/03/2026` = 3 janvier). Ne jamais deviner : confronter à la date de la transaction Qonto correspondante (même montant) avant de nommer le fichier.

## 5. Charger et classer

- Rapprocher la transaction (montant, date, libellé), lire sa note, vérifier ses pièces jointes pour éviter un doublon.
- Charger avec le skill `stockage-justificatifs-qonto` (taille exacte avec `stat -c %s`) et vérifier la pièce jointe.
- Déplacer ensuite le PDF vers `Chargées Qonto/<année>` (skill `invoice-filing`).
- Si un fichier du même document existe déjà (autre date, autre outil d'impression), ne rien supprimer : le placer dans le dossier des doublons à confirmer ou en parler à l'utilisateur.

## Pour un fournisseur récurrent

Mémoriser dans la mémoire du projet l'expéditeur, l'objet type du mail et le dossier de réception, pour retrouver les prochains reçus sans recherche large.