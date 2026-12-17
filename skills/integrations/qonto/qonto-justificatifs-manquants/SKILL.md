---
name: qonto-justificatifs-manquants
description: >
  Scanne les transactions Qonto d'une société (l'une des sociétés
  suivies dans le projet) pour produire la liste complète et à jour des transactions
  de montant non nul dont le justificatif est manquant (ni facultatif, ni
  marqué perdu), regroupée par fournisseur, afin d'alimenter des agents de
  récupération de factures. Utiliser ce skill dès que l'utilisateur demande
  un état des justificatifs manquants, veut relancer les fournisseurs en
  masse, veut préparer une campagne de récupération de factures, ou
  demande "qu'est-ce qu'il nous manque comme factures", même sans
  mentionner explicitement "justificatif" ou "Qonto". Ne s'occupe que du
  repérage ; la récupération des factures elle-même relève du skill
  invoice-recovery (ou de onshape-ptc-invoices pour ce fournisseur en
  particulier).
---

# Scan des transactions Qonto sans justificatif

Objectif : produire un fichier JSON regroupant, par fournisseur, toutes
les transactions Qonto encore sans justificatif valable, pour que la
conversation principale puisse ensuite distribuer le travail de
récupération à plusieurs agents (un agent par fournisseur, puisqu'un
agent peut retrouver toutes les factures d'un même tiers au même endroit
sur le web ou dans la même boîte mail).

Ce skill ne cherche ni ne récupère aucune facture lui-même — il se
contente de produire la liste de travail. Une fois le fichier produit, la
conversation principale s'en sert pour lancer des sous-agents (skill
`invoice-recovery` généraliste, ou `onshape-ptc-invoices` pour ce
fournisseur précis) et n'a besoin de connaître que leur résultat final.

## Pourquoi pas de filtre serveur

L'API Qonto (`list_transactions`) n'expose pas de filtre sur les
justificatifs (voir la description du tool : "status / side /
operation_type / attachment filters aren't surfaced yet"). Chaque
transaction porte cependant `attachment_ids`, `attachment_required` et
`attachment_lost` : le filtrage doit donc se faire côté client, après
récupération des transactions.

Une transaction est retenue si et seulement si :
```
amount != 0
AND attachment_required == true
AND attachment_lost == false
AND attachment_ids == []
```

## Étape 0 — comptes et point de reprise

1. `Qonto:get_organization` pour lister les comptes bancaires actifs de la
   société (ignorer les comptes `status: "closed"` uniquement s'ils ont
   0 transaction — vérifier avec un `list_transactions per_page=1`, ne
   jamais supposer qu'un compte fermé est vide sans vérifier).
2. Lire dans la mémoire le point de reprise (`scan_from`) pour cette
   société : la date de la transaction manquante la plus ancienne connue
   lors du dernier scan (voir mémoire `project-justificatifs-manquants`).
   S'il n'existe pas encore de point de reprise pour cette société, partir
   du début (pas de `settled_at_from`).
3. Le point de reprise n'est valable que parce qu'il correspond à une
   date : *tout ce qui est strictement avant cette date a déjà été
   vérifié comme ayant un justificatif ou étant exclu (montant nul,
   facultatif, perdu)*. Il est donc inutile de rescanner l'historique
   antérieur à chaque fois.

## Étape 1 — forcer systématiquement la sortie en fichier

Quand une réponse d'outil dépasse la limite de tokens de la conversation,
elle est automatiquement sauvegardée dans un fichier sur disque et
l'appel retourne un pointeur vers ce fichier plutôt que le JSON lui-même.
C'est en réalité le chemin le **plus économe en tokens** : le JSON des
transactions n'entre jamais dans le contexte, seul un court message
pointant vers le fichier y entre. Le chemin *inefficace* serait au
contraire de demander des petites pages qui passent en ligne : chacune
charge alors son contenu complet dans le contexte, et il en faut
beaucoup pour couvrir des centaines de transactions.

Donc, à l'inverse d'une pagination prudente : demander délibérément une
page large pour **forcer** à coup sûr le passage en fichier, plutôt que
d'espérer rester dessous.

1. Appeler `Qonto:list_transactions` avec `sort_by=settled_at:asc`,
   `settled_at_from` = point de reprise, et un `per_page` volontairement
   très élevé (ex. `1000` — largement au-dessus de tout ce qui tiendrait
   en ligne, et au-dessus du volume total de transactions attendu sur une
   société). Cela garantit que la réponse dépasse systématiquement le
   seuil et parte en fichier, sans dépendre de la taille exacte des
   transactions ce jour-là.
2. Récupérer le chemin du fichier renvoyé par le message d'erreur/pointeur
   (ne pas essayer de lire le JSON en ligne — il n'y en aura pas).
3. Filtrer ce fichier avec `jq` (voir filtre ci-dessous) pour ne garder
   que les transactions sans justificatif.
4. Regarder `meta.next_page` dans le fichier obtenu. S'il n'est pas
   `null` (cas rare, seulement si le volume dépasse le `per_page` choisi),
   répéter l'appel avec le même `settled_at_from` et `per_page`, mais
   `page` = cette valeur de `meta.next_page`, et continuer jusqu'à
   obtenir `next_page: null`. Concaténer les transactions filtrées de
   toutes les pages ainsi obtenues avant de passer à l'étape 2 : un même
   fournisseur peut avoir des transactions sur plusieurs pages, le
   regroupement serait incomplet si chaque page était traitée isolément.
5. Répéter les points 1 à 4 pour chaque compte bancaire actif identifié à
   l'étape 0, puis fusionner l'ensemble des transactions retenues (tous
   comptes confondus) avant de passer à l'étape 2.

Exemple de filtre jq (à adapter au chemin du fichier retrouvé) :
```bash
jq -c '.transactions[] | select((.attachment_ids|length)==0 and .attachment_required==true and .attachment_lost==false and .amount!=0)' fichier-page.json
```

## Étape 2 — regroupement par fournisseur

Pour que chaque agent de récupération puisse traiter tout un fournisseur
d'un coup, regrouper les transactions retenues par fournisseur normalisé :

- Utiliser `clean_counterparty_name` quand il est renseigné (plus fiable
  et déjà nettoyé), sinon retomber sur `label`.
- Normaliser la casse et les variantes connues en s'appuyant sur les noms
  de fournisseurs déjà établis dans le skill **invoice-filing**
  (`references/exemples-noms.md`) — par exemple "ONSHAPE INC" et
  "Onshape" doivent tomber dans le même groupe "OnShape". Ne pas créer un
  nouveau nom de fournisseur si un nom canonique existe déjà dans
  invoice-filing ; sinon, en choisir un court et stable en suivant le même
  style, pour qu'il puisse être réutilisé tel quel par invoice-filing lors
  du classement du fichier une fois la facture récupérée.

## Étape 3 — fichier de sortie

Écrire un fichier JSON unique récapitulatif, par exemple
`justificatifs-manquants-<société>-<AAAAMMJJ>.json` :

```json
{
  "company": "<société>",
  "generated_at": "2026-07-09T12:00:00Z",
  "scan_from": "2024-11-13T16:24:56.157Z",
  "new_watermark": "2024-11-13T16:24:56.157Z",
  "total_missing": 3,
  "missing_by_supplier": {
    "OnShape": [
      {
        "id": "01931fd1-0781-73f2-91c7-3545989f1f57",
        "settled_at": "2024-11-13T16:24:56.157Z",
        "emitted_at": "2024-11-12T10:00:12.776Z",
        "amount": 2352.28,
        "currency": "EUR",
        "label": "ONSHAPE INC"
      }
    ]
  }
}
```

`new_watermark` = date de règlement de la transaction manquante la plus
ancienne parmi tous les résultats retenus ce scan. S'il n'y a plus aucune
transaction manquante, régler `new_watermark` sur la date/heure du scan
lui-même (tout est propre jusqu'à maintenant).

Ce champ `id` (UUID interne Qonto) est destiné à un usage interne : les
agents de récupération en ont besoin pour leurs appels d'outils
(`get_transaction`, etc.), mais il ne doit jamais apparaître tel quel
dans un texte lu par un humain — voir le détail des trois audiences
(outils / employés / correspondants extérieurs) dans `invoice-recovery`.
Cela ne veut pas dire qu'il faille cacher toute référence à l'utilisateur autorisé :
le numéro de transaction ou de facture, quand il existe, reste une
information utile pour faire le 