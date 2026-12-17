---
name: "openerp-modification-notes"
description: "Modifier le champ note (ou tout champ texte libre) d'un enregistrement OpenERP par MCP : toujours lire, modifier, puis réécrire, sans jamais reconstituer le texte."
---

# Modification des notes dans OpenERP

Le champ note (fiche d'actif, facture, partenaire, etc.) est un champ texte libre. Une écriture le remplace en entier, et OpenERP n'en garde aucun historique (pas de suivi des modifications). Un texte perdu n'est récupérable que par une sauvegarde de la base.

## Règle : lire, modifier, écrire

1. **Lire** : relire la note de l'enregistrement par `openerp_read` (champ `note` ou équivalent) dans l'étape qui précède immédiatement l'écriture. Ne jamais se fier à un contexte antérieur, à un résumé de conversation ou à la mémoire : ils peuvent être tronqués ou périmés.
2. **Modifier** : construire le nouveau texte à partir du texte lu, octet pour octet, en ajoutant, remplaçant ou supprimant uniquement ce qui est demandé (en général : ajouter en fin de note). Conserver les numéros de série, références, noms et dates déjà présents.
3. **Écrire** : écrire le texte complet par `openerp_write`, puis relire pour vérifier que le texte d'origine est intact et que seule la modification voulue a changé.

## Garde-fous

- Jamais d'écriture d'une note dont le texte d'origine n'a pas été lu dans la même séquence d'actions.
- Pour plusieurs enregistrements, lire chaque note individuellement : ne pas appliquer un même texte à plusieurs fiches (même modèle ou même lot ne veut pas dire même note).
- Avant une série d'écritures de notes, sauvegarder les textes lus (fichier de travail dans le dossier du projet) pour pouvoir restaurer.
- Si le texte d'origine est illisible ou perdu, ne rien écrire et le dire à l'utilisateur.
- Ne pas inventer ni « reconstituer » un contenu : numéros de série, noms d'acheteurs, références doivent venir de la note lue ou des pièces justificatives.
- Consigner la modification dans le journal des corrections comptables.