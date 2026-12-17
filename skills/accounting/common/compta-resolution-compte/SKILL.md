---
name: "compta-resolution-compte"
description: "Retrouver le bon numéro de compte d'une société à partir d'une spécification (préfixe + chemin des libellés des parents) dans le plan comptable de l'exercice, avec contrôle de dérive des skills."
---

# Résolution d'un compte (indépendant du logiciel)

Les numéros et libellés changent avec les mises à jour de plan comptable et d'une société à l'autre. Les skills de procédure ne donnent donc jamais un compte seul : ils donnent une **spécification** et ce skill la résout.

## Spécification d'un compte (dans les skills de procédure)
`{role, prefix, path, label}` : `prefix` = préfixe attendu (ex. 3 à 5 chiffres) ; `path` = **liste des libellés de tous les parents**, de la racine au parent direct ; `label` = libellé propre du compte ou du nœud. Un compte se définit par tout le chemin de ses parents, jamais par son libellé seul.

## Procédure (orchestrateur ; lectures par agents, voir `compta-outils-abstraits`)
1. **Plan applicable** : identifier le plan comptable associé à la date de l'opération (outil : `openerp-compte-chemin`, étape 1). Si le logiciel ne relie pas exercice et plan, utiliser l'unique plan de la société et le dire dans le compte rendu.
2. **Rechercher** les comptes du préfixe dans ce plan, avec le chemin réel des libellés de leurs parents (agent `openerp-compte-chemin`).
3. **Comparer** le chemin et le libellé réels à la spécification (comparaison de texte normalisée faite par l'agent, jugement sémantique par l'orchestrateur) :
   - **Identiques** : poursuivre (étape 4).
   - **Identiques seulement au sens** (même notion, autre formulation) : poursuivre, mais enregistrer un **avertissement de dérive** dans le compte rendu : `DERIVE_SKILL : skill=<nom>, libellé du skill=<..>, libellé du plan=<..>, compte=<code>`. La mise à jour du skill est à proposer à l'utilisateur.
   - **Sens différent** (autre notion, parent absent, préfixe occupé par autre chose) : **erreur** `ECART_SKILL` avec les mêmes informations ; ne rien écrire ; exiger la mise à jour préalable du skill.
4. **Sous-compte** : si le nœud trouvé a des sous-comptes non vue, déterminer lequel utiliser par le contexte : actionnaire concerné (compte courant d'associé), fournisseur ou client, nature de l'achat ou de l'approvisionnement quand ils sont répartis en classes, monnaie ou actif (voir la mémoire projet), etc.
5. **Contexte historique** : consulter (LEDGER, lecture) des écritures ou factures semblables du même tiers ou de la même nature pour voir quel sous-compte a été utilisé.
6. **Incertitude** : demander confirmation à l'utilisateur, dans sa langue, avec la liste des candidats (code, libellé complet, usage constaté). Ne jamais deviner.
7. Rappeler le compte retenu (code, chemin complet, raison du choix, avertissements) dans l'autorisation soumise à l'utilisateur.

## Sorties possibles
`OK` ; `OK_AVEC_DERIVE` (avertissement joint) ; `ECART_SKILL` ; `CONTEXTE_INSUFFISANT` (question posée) ; `PLAN_AMBIGU`.