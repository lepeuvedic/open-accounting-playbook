# Supervision humaine

Brouillon. Cette page liste ce que les skills interdisent à un agent de faire seul, ce qui en fait des tâches de l'utilisateur. Le modèle complet à trois niveaux (seul, avec accord, réservé) reste à définir.

## Réservé à l'utilisateur

L'agent ne clôture ni ne rouvre jamais un exercice ou une période, car c'est difficilement réversible. Il ne crée ni ne modifie jamais un compte, un journal ou un tiers : il peut seulement proposer le code ou le nom attendu. Il ne valide jamais une facture, c'est l'utilisateur qui le fait dans le logiciel comptable. Il ne saisit jamais un mot de passe, un code ou une clé de sécurité, et quand un portail ou la banque affiche un écran de connexion, il s'arrête et attend que l'utilisateur se connecte, ou connecte la bonne société. Il ne choisit jamais entre plusieurs candidats (comptes, tiers) quand le choix est incertain, et ne devine aucune valeur, comme une date, un taux de change, un montant de taxe, un déficit reportable ou une répartition du capital : il la prend dans les documents, ou il demande. Quand un portail empêche d'automatiser un téléchargement, l'utilisateur clique lui-même sur le lien.

## Seulement avec un accord explicite

Un agent n'écrit une écriture que si la demande de l'utilisateur nomme la dépense concernée, et les régularisations (factures non parvenues, factures à établir) ne sont faites que sur une telle demande. Annuler ou supprimer une écriture validée, délettrer des lignes, contourner un refus du logiciel comptable, modifier le total de contrôle d'une facture, créer un fournisseur, charger un script tiers dans le navigateur, supprimer ou remplacer un fichier (y compris un doublon présumé, qui est mis de côté et soumis) exigent d'abord l'accord explicite de l'utilisateur.
