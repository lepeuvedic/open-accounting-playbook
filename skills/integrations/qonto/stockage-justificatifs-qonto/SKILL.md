---
name: stockage-justificatifs-qonto
description: >
  À utiliser pour CHARGER (attacher) un ou plusieurs justificatifs déjà
  obtenus — facture, reçu, bordereau de paiement — sur les transactions Qonto
  correspondantes : « charge la facture dans Qonto », « attache le
  justificatif à la transaction », « mets les reçus dans Qonto », « upload le
  justificatif », ou tout usage direct de request_attachment_upload /
  upload_attachment. Déclencher dès qu'un fichier local doit devenir la pièce
  jointe d'un paiement Qonto. PRÉREQUIS : les fichiers doivent déjà être
  renommés et classés (skill invoice-filing). Ne PAS utiliser pour retrouver
  ou récupérer les pièces (invoice-recovery et skills fournisseurs), pour les
  nommer/ranger (invoice-filing), ni pour repérer les justificatifs manquants
  (qonto-justificatifs-manquants).
---

# Chargement de justificatifs sur Qonto

Ce skill couvre uniquement l'étape « faire d'un fichier local la pièce jointe
d'une transaction Qonto », sans doublon. Il suppose le travail amont déjà
fait.

## Prérequis

- Fichiers déjà **nommés et classés** via `invoice-filing` (jamais charger un
  fichier au nom brut).
- **Bonne société Qonto connectée** (le connecteur ne voit qu'une société à la
  fois — vérifier avec `Qonto:get_organization`).
- Rapprochement transaction ↔ pièce déjà fait. Au moindre doute, **lire la
  note de la transaction** (une facture peut couvrir plusieurs paiements, les
  paiements peuvent être groupés — Qonto est la source de vérité des
  paiements).

## Contrat entrée / sortie

- **Entrée** : liste de couples `(transaction_id, chemin_fichier[, type])`, où
  `type` ∈ {facture, reçu} si connu.
- **Sortie par transaction** : `chargé` / `ignoré (doublon + raison)` /
  `erreur`. Ne pas détailler les téléchargements intermédiaires.

## Mécanique d'upload (3 étapes + vérification)

1. `Qonto:request_attachment_upload({file_name, content_type, size_bytes})`
   → renvoie `blob_ref` + `upload_url` (S3 présigné, **expire ~15 min**).
   Types acceptés : `application/pdf`, `image/jpeg`, `image/png` ; **≤ 15 Mo**.
   Toujours passer `size_bytes`.
2. **PUT** des octets bruts vers `upload_url` avec l'en-tête `Content-Type`
   correspondant, p. ex. :
   `curl -X PUT -H 'Content-Type: application/pdf' --data-binary @fichier "$URL"`
   → attendre **HTTP 200**. Le bucket d'upload (région eu-west-3) est joignable
   depuis le sandbox de code. Stocker l'URL présignée dans une variable/fichier
   (heredoc `'EOF'`) pour éviter les soucis d'échappement shell (`&`, `%`,
   espaces).
3. `Qonto:upload_attachment({blob_ref, target:"transaction", transaction_id})`.
   Traitement **asynchrone**. Passer un `idempotency_key` (UUID) pour éviter un
   doublon si l'appel est rejoué.
4. **Vérifier** avec `Qonto:list_transaction_attachments({id: transaction_id})` :
   le fichier (nom + taille) doit apparaître. Qonto **normalise les espaces en
   underscores** dans le nom stocké — c'est normal.

## Éviter les doublons (le cœur du skill)

Avant tout upload, appeler `list_transaction_attachments` sur la transaction :

- **Aucune pièce** → uploader.
- **Une ou plusieurs pièces présentes** → décider si le nouveau fichier est un
  vrai ajout ou un doublon :
  - Une transaction peut légitimement porter **plusieurs justificatifs** : une
    **facture** (`INV…`) ET un **reçu / bordereau de paiement** sont deux
    documents distincts qui ont chacun leur place — l'un n'est **pas** un
    doublon de l'autre.
  - **Doublon** = le **même document** est déjà présent (même type + même
    contenu) → **ignorer**, ne pas ajouter une 2ᵉ copie (Qonto est une archive
    notariée).
  - **Signaux rapides, sans téléchargement** : nom de fichier identique, taille
    en octets identique.
  - **Si ambigu** (noms/tailles différents mais peut-être le même document, ou
    type incertain) → il faut **comparer le contenu** en téléchargeant la/les
    pièce(s) déjà attachée(s).
- Ne jamais ajouter en aveugle une copie d'un document déjà là ; ne jamais
  ignorer un justificatif réellement différent (p. ex. la facture alors que
  seul le reçu est présent).

## Télécharger les pièces existantes = lent → déléguer et paralléliser

`list_transaction_attachments` renvoie, pour chaque pièce, une **url présignée**
(région eu-central-1, **expire 30 min**). Ce téléchargement est lent et souvent
impossible en direct :

- le sandbox de code **ne joint pas** le bucket de download (restrictions
  egress → HTTP 403 via curl) ;
- ces URLs présignées sont **trop longues pour `web_fetch`**.
- **Méthode qui fonctionne** : le connecteur **PDF Tools** `fetch_pdf_from_url`
  (il s'exécute sur la **machine de l'utilisateur**, accès réseau complet) →
  chemin local → `read_pdf_content` pour lire le contenu.

Comme la déduplication implique **beaucoup** de téléchargements dans les deux
sens, chaque téléchargement S3 doit être **délégué à un sous-agent (outil
Agent) et les sous-agents lancés EN PARALLÈLE** (plusieurs appels Agent dans le
même tour, un par pièce ou par petit lot). Chaque sous-agent :

- reçoit une url présignée (ou l'`emailId`+pièce si la source est un email) et
  les **critères attendus** (date, montant, n° de facture, type attendu) ;
- télécharge via `fetch_pdf_from_url`, lit le contenu ;
- renvoie **uniquement une synthèse courte** — type (facture / reçu), date,
  montant, n° de facture, et **verdict** (doublon du candidat / document
  différent) — **jamais le fichier brut**.

L'agent principal collecte les verdicts puis décide, par transaction :
uploader ou ignorer. Regrouper les comparaisons d'un lot dans une même passe ;
si une url présignée a expiré, en régénérer via un nouvel appel
`list_transaction_attachments`.

## Après upload

- Confirmer via `list_transaction_attachments`.
- **Rendre la main à `invoice-filing`** pour déplacer le fichier local vers
  `Chargées Qonto/<année>` (puis `Traitées/<période>` selon le label Qonto
  « Comptabilité »).
- Les métadonnées analytiques (label « Origin », note de période couverte) sont
  **spécifiques au fournisseur** (skills fournisseurs) et, de toute façon, le
  connecteur Qonto MCP ne pose pas de label ni de note sur une transaction —
  hors périmètre de ce skill.

## Voir aussi

- `invoice-filing` (nommage/rangement — prérequis et étape aval).
- `invoice-recovery`, `onshape-ptc-invoices`, `github-invoices` (obtention des
  pièces, en amont).
- `qonto-justificatifs-manquants` (repérage des transactions sans justificatif).
