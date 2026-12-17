---
name: invoice-recovery
description: "Retrouve ou relance, pour UN fournisseur donné, l'ensemble des factures correspondant à une liste de transactions déjà identifiées comme sans justificatif (par exemple produite par le skill qonto-justificatifs-manquants), pour l'une des sociétés suivies dans le projet. Utiliser ce skill dès qu'un agent doit traiter en une seule session tout un lot de factures d'un même fournisseur (dossier de comptabilité, puis portail web du fournisseur via connecteur MCP dédié ou Claude in Chrome), afin de mutualiser l'accès au même endroit plutôt que de le refaire pour chaque transaction séparément. Ne pas utiliser pour Onshape/PTC — ce fournisseur a son propre skill dédié, onshape-ptc-invoices, qui s'appuie sur celui-ci pour la partie commune. Ne pas utiliser non plus pour l'intégration d'une facture déjà obtenue dans Qonto (skill séparé), ni pour décider si un justificatif est manquant (c'est le rôle de qonto-justificatifs-manquants, en amont)."
---

# Récupération de factures par fournisseur (générique)

Ce skill traite **un fournisseur à la fois**, pour **un lot de
transactions** déjà identifiées comme sans justificatif par un skill en
amont (généralement `qonto-justificatifs-manquants`, regroupées sous
`missing_by_supplier`). L'idée : puisque toutes les factures d'un même
fournisseur se trouvent au même endroit (même portail web), autant les
traiter toutes dans la même session plutôt que de rouvrir la même
recherche pour chaque transaction.

## Ne pas revérifier Qonto

Ce skill fait confiance à la liste reçue en entrée : il ne relit **pas**
les transactions Qonto pour revérifier si le justificatif est vraiment
manquant. C'est le rôle du skill qui a produit la liste
(`qonto-justificatifs-manquants`), qui peut être plus rigoureux qu'un
simple test "y a-t-il un fichier attaché" — par exemple détecter qu'un
document déjà présent est un placeholder ou un justificatif inapproprié.
Refaire ce travail ici serait redondant et sortirait du périmètre de ce
skill. Si un doute survient en cours de route (ex. un fichier trouvé ne
correspond visiblement pas), le signaler dans le résultat plutôt que de
relancer une vérification Qonto complète.

## Contrat d'entrée / sortie

**Entrée attendue** : le nom du fournisseur (normalisé, cf.
`invoice-filing`), la société concernée, et la liste des transactions à
couvrir (date d'émission, date de règlement, montant, devise — voir le
format produit par `qonto-justificatifs-manquants`).

**Sortie attendue** : *uniquement* un résultat par transaction, sous une
forme exploitable par qui a lancé cette session (conversation principale
ou orchestrateur) :

- le chemin du fichier de facture trouvé et rangé (voir
  `invoice-filing`), ou
- un brouillon de relance préparé et son identifiant/emplacement (jamais
  envoyé sans confirmation), ou
- une erreur explicite si rien n'a pu être fait (ex. fournisseur
  introuvable dans aucune source).

Ne pas remonter le détail des recherches intermédiaires (quels dossiers
regardés, quelles pages visitées) — ce sont des détails d'implémentation
qui n'intéressent pas l'appelant. Comme dans `onshape-ptc-invoices`, ne
jamais afficher d'identifiants internes (ID de
pièce jointe, ID d'enregistrement dans une table de la base de données d'OpenERP) dans un résultat destiné à être lu par un
humain ; les garder en usage interne pour les appels d'outils.

## Ordre de recherche (par fournisseur, pas par transaction)

Traiter toutes les transactions du lot ensemble à chaque étape, pas une
par une : c'est le bénéfice principal de regrouper par fournisseur.

### 1. Dossier de projet — recherche groupée

L'utilisateur traite lui-même une partie des factures: il est donc
fréquent qu'un fichier existe déjà 
localement ou dans Qonto sans qu'aucune recherche active n'ait été nécessaire. Commencer systématiquement par là.

Une seule recherche récursive sur le nom du fournisseur (insensible à la
casse, cf. heuristiques de `invoice-filing`) dans
`<société>/Comptabilité/Factures reçues` (racine, `Chargées Qonto`,
`Traitées/<période>`) remonte généralement tous les fichiers déjà
classés pour ce fournisseur. Faire correspondre chaque fichier trouvé à
la transaction dont la date est la plus proche (en tenant compte du délai
possible entre date de facturation et date de règlement Qonto), plutôt
que de relancer une recherche par transaction.

Consulter la compétence dédiée au fournisseur ou au client pour connaître la forme des noms de fichier associés à ce tiers et affiner la recherche.

Toute transaction dont la facture est trouvée ici sort du lot restant.

### 2a. Portail du fournisseur — connecteur MCP dédié

La quasi-totalité des fournisseurs (hors auto-entrepreneurs) distribuent
leurs factures via un espace client en ligne (HTTPS), pas par email.
S'il existe un connecteur MCP dédié à ce fournisseur, l'utiliser en
priorité pour télécharger directement toutes les factures manquantes du
lot en une seule visite.

La mémoire persistante contient la liste des tiers qui ont des connecteurs MCP dont les fonctionnalités n'incluent pas le téléchargement des factures. Dans ce cas, passer à la méthode suivante.

Si l'exploration des outils laisse penser que le fournisseur n'expose pas les factures, demander à l'utilisateur de confirmer et mémoriser la réponse pour pouvoir sauter cette méthode à l'avenir.

### 2b. Portail du fournisseur — Claude in Chrome

La navigation web sur le portail du fournisseur nécessite que l'utilisateur soit présent et puisse s'authentifier sur le site. Cette méthode semi-automatique n'est utllisable qu'avec un skill dédié au fournisseur. 
ce fournisseur existe, l'utiliser avec Claude in Chrome pour se connecter
et télécharger les factures manquantes du lot.

Ne jamais deviner des identifiants de connexion ni improviser une
navigation sur un site sans un skill dédié ou un accès déjà établi — dans
ce cas, traiter la transaction comme non trouvée et le signaler dans le
résultat plutôt que de tenter une connexion à l'aveugle.

#### Récupération du fichier téléchargé

Le clic déclenche un téléchargement direct du PDF vers l'ordinateur de
l'utilisateur (pas d'affichage dans l'onglet, pas de fichier accessible côté
assistant) :

- **Cas normal** : le fichier arrive dans le dossier de téléchargement
  local. Il faut utiliser l'outil move_download pour le déplacer de ce dossier à un dossier Cowork accessible. L'outil limite les destinations possibles à une liste de dossiers Cowork définie. 
- **Cas bloquant observé** : si Chrome est configuré pour demander où
  enregistrer chaque fichier ("Ask where to save each file before
  downloading"), une boîte de dialogue native apparaît et bloque toute
  interaction ultérieure de Claude in Chrome (ce n'est pas un élément de
  page, impossible à fermer par les outils de navigation). Si ça arrive,
  demander à l'utilisateur d'annuler cette boîte de dialogue
  et de désactiver ce réglage dans `chrome://settings/downloads`
  pour que les téléchargements suivants se fassent sans interruption.

### 3a. Voies non explorées

En avant dernier recours, examiner si les outils MCP ont évolué  et tenter les voies non explorées sur la base d'informations mémorisées, qui peuvent être fausses ou périmées.

### 3b. Boîte mail (Proton ou GMail) — dernier recours seulement

**Ne pas fouiller la boîte mail par défaut.** L'email n'est la bonne
source que pour de rares fournisseurs, pour lesquels un skill dédié donne des indications sur la manière de rechercher (expéditeur, mots clés, etc.).

N'utiliser la recherche email (`search_indexed_emails`, `search_emails`,
`find_document_threads`) qu'après avoir épuisé les étapes 1, 2a, 2b et 3a
pour un fournisseur, et seulement si rien dans le contexte ne suggère un
portail en libre-service et si un skill dédié à ce fournisseur dit que la facture peut se trouver dans les mails.

Le skill du fournisseur donnera des détails importants, comme les adresses email d'émetteurs susceptibles d'envoyer la facture.

### 4. Rien trouvé pour certaines transactions → une seule relance groupée

C'est principalement utile lorsque la méthode pour récupérer les factures est claire, mais qu'une partie des factures n'ont pas été trouvées car trop récentes ou trop anciennes.

Pour les transactions du lot qui restent sans facture après les étapes
précédentes, préparer **un seul brouillon d'email par fournisseur** (pas
un par transaction) listant toutes les factures manquantes de ce
fournisseur, avec `Proton Mail Bridge:create_draft` — jamais d'envoi
direct.

- Adapter l'adresse et la langue au fournisseur.