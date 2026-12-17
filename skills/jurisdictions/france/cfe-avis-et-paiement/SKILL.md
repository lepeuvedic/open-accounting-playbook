---
name: "cfe-avis-et-paiement"
description: "Saisir dans OpenERP l'avis de CFE (écriture d'OD) et son paiement bancaire Qonto, puis lettrer le compte 447 (autres impôts). À utiliser dès qu'un avis ou un prélèvement de CFE apparaît."
---

# CFE : avis puis paiement

Deux écritures, une pour l'avis (charge à payer), une pour le paiement (sortie de banque), lettrées entre elles sur le compte 447 (Autres impôts, taxes et versements assimilés). Les spécificités de la société (identifiants OpenERP, tiers, compte bancaire) se trouvent dans la mémoire du projet « Automatisation de la comptabilité » ; le compte bancaire en monnaie nationale se résout avec le skill `compte-banque-devises`.

## 1. Rassembler les données
1. Transaction Qonto : `list_transactions` (filtrer par date et montant, `includes: attachments`). Relever `transaction_id` (valeur exacte de l'API), date de règlement (`settled_at`), montant, note éventuelle.
2. **Lire l'avis** (le PDF attaché à la transaction Qonto) pour obtenir la **date d'établissement de l'avis** (et non la date de mise en recouvrement ni la date de prélèvement), son numéro, l'année d'imposition et le montant. Ne jamais déduire cette date du relevé bancaire.
3. Si l'avis n'est pas attaché à la transaction : le chercher dans le dossier des justificatifs ; à défaut, demander à l'utilisateur.
4. Vérifier que le montant de l'avis égale le montant prélevé. S'il diffère (dégrèvement, deux échéances, acompte), s'arrêter et soumettre la situation avant de saisir.
5. Vérifier par recherche dans OpenERP (compte 447000, écritures de la société) qu'aucune écriture n'existe déjà pour cet avis ni pour ce paiement.
6. Le tiers : reprendre celui des écritures de CFE précédentes sur le compte 447000 (et le signaler si les années précédentes en ont utilisé plusieurs).

## Résolution des comptes (avant toute écriture)
Les numéros de ce skill sont des **préfixes du plan comptable général**, pas des numéros complets : **447** (Autres impôts, taxes et versements assimilés) et **63511** (Contribution économique territoriale, dans la famille 6351 des impôts directs). La longueur du numéro dépend du plan de la société : certaines utilisent 6 chiffres, d'autres 5.
1. Dans le plan de la société, chercher les comptes de mouvement (type différent de « view ») dont le code commence par ce préfixe : `account.account`, filtre sur la société et sur `code =like <préfixe>%`.
2. Retenir celui dont l'intitulé correspond (447 : autres impôts, taxes et versements assimilés ; 6351 : contribution économique territoriale). Si le résultat est vide ou ambigu, s'arrêter et le soumettre à l'utilisateur.
3. Ne jamais compléter un préfixe par des zéros pour fabriquer un numéro, et ne pas copier le numéro d'une autre société : voir la convention de numérotation dans la mémoire projet.

## 2. Écriture de l'avis (journal des opérations diverses, en euros)
- Date = date d'établissement de l'avis ; période = celle qui contient cette date ; `ref` = « Impôt CFE AAAA » (AAAA = année d'imposition) ; narration = date et numéro de l'avis, mode de règlement.
- Ligne 1 : compte **447** (Autres impôts, taxes et versements assimilés), **crédit** du montant, libellé « CFE », même `ref`, tiers.
- Ligne 2 : compte **63511** (Contribution économique territoriale), **débit** du montant, libellé « CFE », même `ref`, tiers.

## 3. Écriture du paiement (journal de banque, en euros)
- Date = date de règlement Qonto (`settled_at`) ; période correspondante.
- `ref` de l'écriture **et de chaque ligne** = référence Qonto selon le skill `reference-transaction-qonto-openerp` (préfixe abrégé `CS1xac-` si le `transaction_id` dépasse 64 caractères). Les lignes ne reprennent pas la `ref` de l'écriture : l'écrire explicitement.
- Ligne 1 : compte **447**, **débit** du montant, libellé « CFE », même tiers que l'avis.
- Ligne 2 : compte bancaire de la société, **crédit** du montant, libellé « CFE », même tiers.

## 4. Validation et lettrage
1. Valider (poster) les deux écritures : méthode `post` sur `account.move`.
2. Lettrer les deux lignes du compte 447 (le crédit de l'avis et le débit du paiement) : méthode `reconcile` sur `account.move.line`. Le solde du compte 447 doit revenir à zéro pour cet avis.

## 5. Contrôles (par programme, marquer ✓)
- Les deux écritures sont postées, dans le bon exercice et la bonne période.
- Les deux lignes du compte 447 portent le même identifiant de lettrage.
- Σ débits = Σ crédits pour chaque écriture.
- Le solde du compte bancaire à la fin du trimestre varie exactement du montant payé ; le comparer au solde Qonto (`settled_balance` de la transaction) si le trimestre est par ailleurs à jour.

## 6. Côté Qonto
Le label « Comptabilité » de la transaction passe à « Paiement enregistré » une fois le paiement saisi (voir la mémoire projet sur les labels). Si aucun outil ne permet de poser un label, le dire à l'utilisateur plutôt que de laisser croire que c'est fait.

## Pièges
- Avis et paiement tombent parfois dans des trimestres, voire des exercices, différents : choisir la période de chaque date séparément.
- Un dégrèvement ou une exonération se constate sur un compte de produits distinct : ne pas l'inventer, le soumettre à l'utilisateur.
- Ne pas modifier d'écritures déjà postées d'années précédentes pour « harmoniser » le tiers ou les libellés.