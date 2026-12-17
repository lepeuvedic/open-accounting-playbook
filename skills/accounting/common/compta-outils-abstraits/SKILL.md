---
name: "compta-outils-abstraits"
description: "Organisation commune des skills comptables : orchestrateur, agents peu coûteux, outils abstraits (LOOKUP, LEDGER, ENTRY, INVOICE, RECONCILE), résolution des comptes par motif, autorisations."
---

# Organisation commune et outils abstraits (indépendant du logiciel comptable)

Ce skill est la référence unique citée par les skills de procédure (factures non parvenues, factures à établir, etc.). Les procédures ne le répètent pas.

## 1. Rôles

- **Orchestrateur** (modèle principal) : dialogue avec l'utilisateur, décide, formule les questions, calcule les montants, rédige l'autorisation. Il ne fait AUCUN appel direct à l'outil comptable quand un agent peut le faire.
- **Agents d'exécution** (modèle le moins coûteux, ex. paramètre `model: haiku` de l'outil Agent) : exécutent UN skill d'outil (`<logiciel>-*`) pas à pas, rendent un JSON compact, ne prennent aucune décision comptable.

## 2. Règles d'organisation

1. **Lectures en parallèle** : LOOKUP, LEDGER (lecture) indépendants sont lancés dans un même message (un agent par demande).
2. **Écritures une à une**, jamais en parallèle : ENTRY_DRAFT, ENTRY_POST, INVOICE_*, RECONCILE. Attendre le JSON de retour et le vérifier avant la suivante.
3. **Prompt d'agent** : (a) nom du skill à appliquer, (b) paramètres en JSON, (c) société/identifiant de société, (d) pour une écriture : le champ `authorization` (voir §5), (e) consigne « réponds uniquement par le JSON défini dans le skill ».
4. **Retour compact** : l'agent ne renvoie ni journal de travail ni données brutes volumineuses ; au plus les lignes demandées et leurs identifiants.
5. **Erreur** : un retour `{"ok":false,"error":{"code":...}}` arrête la chaîne. L'orchestrateur n'enchaîne pas sur une hypothèse ; il corrige ou questionne l'utilisateur.
6. **Relecture** : toute écriture est relue par l'agent après création (montants, comptes, tiers, période, état) et la relecture figure dans le retour.

## 3. Outils abstraits

| Outil | Fonction | Entrée | Sortie |
|---|---|---|---|
| LOOKUP.account | Trouver un compte d'une société à partir de motifs et d'un libellé | société, motifs glob, mots-clés | candidats (id, code, libellé, type, devise) |
| LOOKUP.period / .journal / .partner / .fiscalyear | Résoudre période, journal, tiers, exercice (dates de début et de fin) | société, critère | identifiant(s) |
| LEDGER | Lire les lignes d'écritures d'un compte ou d'un tiers : 100 lignes au plus par réponse, triées, avec nombre total et consigne de pagination en zones disjointes (voir `openerp-ledger-query`) | société, filtres | lignes ou comptages ou totaux |
| ENTRY_DRAFT | Créer une écriture non validée (monnaie principale ou secondaire) | journal, période, date, lignes | identifiant, état, lignes relues |
| ENTRY_POST / ENTRY_DISCARD | Valider / supprimer une écriture brouillon | identifiant | état final |
| INVOICE_DRAFT | Créer une facture (client ou fournisseur) en brouillon | type, tiers, journal, date, lignes | identifiant |
| INVOICE_VALIDATE | Valider la facture (génère l'écriture) | identifiant | numéro, écriture |
| INVOICE_REFUND | Créer l'avoir (extourne) d'une facture validée, à la date/période voulue | identifiant, journal d'avoir, date, période, motif | identifiant de l'avoir |
| RECONCILE | Lettrer des lignes de même compte et de même tiers dont la somme est nulle | identifiants de lignes | état de lettrage |

Chaque outil abstrait est mis en œuvre par un skill `<logiciel>-*` (pour OpenERP : `openerp-lookup`, `openerp-lookup-compte-motif`, `openerp-ledger-query`, `openerp-entry`, `openerp-invoice`, `openerp-reconcile`).

## 4. Résolution des comptes : jamais de numéro en dur (voir `compta-resolution-compte`)

Un plan comptable dépend de la société et de l'exercice (plusieurs plans coexistent ; changements parfois incompatibles ; particularités propres à l'entreprise). Donc :

1. Les procédures désignent un compte par son **rôle** (ex. « fournisseurs – factures non parvenues ») avec des **motifs glob indicatifs** (ex. `4081*`), qui ne sont que des pistes.
2. L'orchestrateur applique le skill `compta-resolution-compte` : un compte est défini par son préfixe ET le chemin des libellés de ses parents, vérifiés dans le plan comptable associé à la date de l'opération (agent `openerp-compte-chemin`), pas par son libellé seul. Dérive de libellé : avertissement ; écart de sens : erreur et mise à jour du skill exigée. Les motifs glob ne servent qu'à la recherche initiale.
3. Règle de décision : exactement un candidat de type non « vue » dont le libellé est cohérent avec le rôle → retenu. Plusieurs → l'orchestrateur départage par le libellé, l'usage constaté dans l'historique de la société (LEDGER sur un compte voisin ou une écriture comparable) ou la mémoire projet ; s'il n'est pas **certain**, il s'arrête avec l'erreur `CONTEXTE_INSUFFISANT` et pose la question à l'utilisateur avec la liste des candidats. Aucun candidat → même erreur.
4. Le choix de compte (code, libellé, raison) est rappelé dans l'autorisation soumise à l'utilisateur.

## 5. Autorisation et langue

- Toute écriture exige un champ `authorization` : texte de l'utilisateur (ou sa reprise fidèle) qui **nomme la dépense ou la prestation concernée**. Sans cela, l'agent renvoie `AUTORISATION_ABSENTE` et n'écrit rien.
- Les questions à l'utilisateur sont **toujours posées dans sa langue** (celle de ses derniers messages), jamais dans la langue de ce skill si elle diffère.
- Les écritures ne sont jamais supprimées ni délettrées sans demande explicite ; la clôture d'un exercice n'est jamais lancée par ces skills.
- Les taux de change viennent de la source de vérité de la société (mémoire projet), jamais calculés ou devinés par l'agent.