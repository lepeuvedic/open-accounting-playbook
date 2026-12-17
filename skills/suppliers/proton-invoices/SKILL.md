---
name: "proton-invoices"
description: "Retrouver, vérifier, télécharger, nommer et attacher à la transaction bancaire une facture Proton (Mail, Drive, VPN…) depuis le portail account.proton.me, pour une société donnée."
---

# Particularités Proton

Skill générique : les éléments propres au déploiement (Société, n° de TVA, carte utilisée, compte Proton à connecter) sont dans la mémoire du projet ; s'ils manquent, les demander puis les mémoriser. Pour le nommage/rangement voir `invoice-filing`, pour l'upload voir `stockage-justificatifs-qonto`.

## Ce qui rend Proton différent
- Émetteur : Proton AG (Suisse). TVA : « Export from Switzerland @ 0% » ; le n° de TVA de la Société figure sous « BILLED TO ». Vérifier ce n° et le montant, pas le nom du compte.
- Paiement par carte, libellé bancaire « PROTON AG* PROTON AG », en EUR (pas de ligne de change).
- Abonnements annuels : une facture par an, le même jour que le renouvellement. Un montant différent des autres années (ex. 119,76 € vs 83,88 €) = autre produit ou autre compte Proton : ne pas forcer le rapprochement.
- Les factures n'existent que dans le compte Proton qui a payé : si le portail ne liste pas le montant, essayer l'autre onglet (Utilisateur / Organisation), puis un autre compte Proton, puis les e-mails de reçu.

## Procédure testée
1. Chrome connecté : naviguer vers https://account.proton.me/u/0/mail/dashboard#invoices (onglets « Utilisateur » et « Organisation »). Lire la liste (ID, montant, type, date).
2. Rapprocher chaque ligne d'une transaction bancaire (montant, date de paiement, carte). Lire la note de la transaction.
3. Cliquer « Afficher » : le PDF s'ouvre dans un `<embed src=blob:…>`. Les outils de capture d'écran peuvent expirer ; utiliser javascript_tool.
4. Télécharger avec le nom de classement voulu (le nom est honoré car URL blob) :
   `const b=await (await fetch(document.querySelector('embed').src)).blob(); const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download='AAAAMMJJ Proton Mail <n°>.pdf'; document.body.appendChild(a); a.click(); a.remove();`
5. `move_download` immédiatement (fichier < 5 min, nom exact) vers `Factures reçues`.
6. Lire le PDF (read_pdf_content) : date, n°, montant, n° de TVA « BILLED TO », 4 derniers chiffres de la carte.
7. Upload sur la transaction bancaire : lister les pièces de la transaction, request_attachment_upload, PUT curl (HTTP 200), upload_attachment avec idempotency_key, puis vérifier (espaces → underscores).
8. Ranger dans `Chargées Qonto/<année>`.

## Nommage
`AAAAMMJJ Proton Mail <n° de facture>.pdf` (date de la facture, pas celle du paiement bancaire).

## Pièges
- Page dashboard parfois lente : un javascript_tool qui échoue (« Detached ») signifie souvent que la visionneuse s'est ouverte ; relire l'état du DOM avant de recliquer.
- Ne pas utiliser Gmail : la messagerie du projet est Proton Mail ; la Bridge IMAP peut expirer, privilégier le portail.
- Ne jamais saisir de mot de passe ; si la session est expirée, demander à l'utilisateur de se reconnecter.