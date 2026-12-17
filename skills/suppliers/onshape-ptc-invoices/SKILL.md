---
name: onshape-ptc-invoices
description: >
  Use this skill whenever the authorized user asks about a PTC / Onshape invoice or
  billing for the company — phrases like "facture Onshape", "facture
  PTC", "où est la facture Onshape", "Onshape invoice", "PTC billing",
  "récupérer la facture Onshape du mois", "relancer PTC pour la facture",
  or any request to find, check, chase, or request an Onshape/PTC invoice
  or its payment status. Always trigger this skill for such requests even
  if the user doesn't mention "invoice" explicitly (e.g. "est-ce qu'on a
  payé Onshape ce mois-ci ?"). Do NOT use this skill for invoices from
  other suppliers, or for entering an already-obtained invoice into the bank
  (that is a separate skill).
---

# Particularités PTC / Onshape

Ce skill ne documente que ce qui est **spécifique** à PTC/Onshape. Pour
tout le reste (recherche dans le dossier de projet, nommage/rangement du
fichier, règle sur les identifiants internes), appliquer le skill
générique **invoice-recovery**, qui couvre la logique commune à tous les
fournisseurs — ne pas la dupliquer ici.

## Ce qui rend Onshape différent des autres fournisseurs

Contrairement à la plupart des fournisseurs, **PTC/Onshape n'a pas de
portail en libre-service permettant de retélécharger une facture
passée**. Cela signifie que dans le flux d'`invoice-recovery`, les étapes
2a (connecteur MCP dédié) et 2b (Claude in Chrome sur le portail
fournisseur) ne s'appliquent pas — il n'existe rien à ce fournisseur pour
ces étapes. La seule voie de récupération, une fois le dossier de projet
vérifié, est la **relance par email**, directement à l'étape 4
d'`invoice-recovery`, mais avec le gabarit et le contact spécifiques
ci-dessous plutôt que le gabarit générique.

Autres particularités à connaître :

- Prélèvement **annuel**, autour du 12-13 **novembre** (émission proche
  du 12 novembre, règlement bancaire généralement le lendemain) — vérifié sur
  trois années consécutives (2022, 2023, 2024). Ne pas chercher de
  transaction Onshape tous les mois : il n'y en a qu'une par an.
- Le fournisseur est toujours nommé **"OnShape"** dans les noms de
  fichier (voir `invoice-filing`), même si Onshape a été racheté par PTC
  — c'est un poste de coût logiciel identifié comme tel depuis toujours.

## Déroulé pour ce fournisseur

1. Dossier de projet (étape 1 d'`invoice-recovery`) : chercher "onshape"
   ou "ptc", insensible à la casse, dans `Factures reçues` (racine,
   `Chargées Qonto/<année>`, `Traitées/<AAAA>Q<trimestre>`).
2. Si rien trouvé : passer directement à la relance par email
   ci-dessous (pas d'étape portail, voir ci-dessus).
3. Une fois une facture trouvée ou obtenue par email, appliquer
   `invoice-filing` pour la nommer/ranger, puis appliquer les
   métadonnées ci-dessous si elle doit être saisie sur la transaction bancaire.

## Métadonnées à appliquer sur la transaction bancaire

- **Label analytique "Origin"** : **"Non-EU"** (PTC facture depuis les
  États-Unis).
- **Note** : indiquer la **période couverte** par la facture (utile pour
  la charge constatée d'avance à la clôture), par exemple « Période
  couverte : 01/03/2026 – 28/02/2027 ».

## Relance par email — gabarit spécifique

- **À** : `onshape-billing@ptc.com`
- **Adresse d'envoi** : configurer si possible l'adresse d'expédition (ou
  au minimum le champ `replyTo`) sur l'adresse du titulaire du compte — c'est
  l'adresse enregistrée chez PTC pour ce compte Onshape (dans la mémoire du projet), ce qui aide la
  demande à passer les filtres anti-spam du fournisseur.
- Rédiger l'email en anglais (destinataire américain) — utiliser le
  gabarit ci-dessous, en remplissant les champs entre `<>`. Pour un lot
  de plusieurs mois manquants, lister chaque transaction dans le corps
  plutôt que d'envoyer un email par mois.

  ```
  Subject: Request for invoice copy — Onshape account, <company>

  Hello,

  We have not received the copy of the Onshape invoice corresponding to
  the following charge on our company card:

  - Company: <company>
  - Transaction date: <issue date> (settled on <settlement date>)
  - Amount charged: <amount> USD (i.e. <amount in euros> EUR)
  - Payment reference: ONSHAPE INC

  Could you please send us a copy of the corresponding invoice (PDF)?

  Thank you in advance,

  <signatory name>
  <title>, <company>
  <registered address>
  ```

- Préparer le brouillon avec `Proton Mail Bridge:create_draft` (jamais
  d'envoi direct) et attendre la confirmation explicite de l'utilisateur autorisé
  avant tout `send_draft`.
