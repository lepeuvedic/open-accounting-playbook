---
name: "freemobile-invoices"
description: "Retrouver, vérifier, nommer et attacher à la transaction bancaire les factures mensuelles Free Mobile d'une société, depuis l'espace abonné via Claude in Chrome."
---

# Factures Free Mobile

Skill générique : identifiants et numéro d'abonné sont dans la mémoire du projet, jamais ici. Nommage/rangement : **invoice-filing**. Chargement : **stockage-justificatifs-qonto**.

## Ce qu'on cherche
- Une facture par mois, datée vers le 3 du mois. Le **prélèvement SEPA** bancaire (libellé « FREE MOBILE ») suit de 2 à 4 jours, parfois davantage ; chercher la facture dans la fenêtre de quelques jours avant le débit.
- Le montant du prélèvement = le total TTC de la facture. Il varie (forfait seul, option, achat ponctuel) : toujours lire le PDF.
- Nom de fournisseur : « Freemobile » (graphie historique à respecter, voir exemples d'invoice-filing). Nom : `AAAAMMJJ Freemobile <n° de facture>.pdf`.

## Accès
L'espace abonné doit être ouvert dans **Claude in Chrome** (le navigateur intégré n'a pas les sessions de l'utilisateur). Si la session n'est pas ouverte, s'arrêter et demander à l'utilisateur de se connecter ; ne jamais saisir de mot de passe.

## Récupération
1. Ouvrir la liste des factures de l'espace abonné. Si `get_page_text` renvoie vide, utiliser `javascript_tool` pour lire les liens.
2. URL du PDF d'une facture : `/account/v2/api/SI/invoice/<id>?display=1`. Les identifiants sont dans les liens de la liste.
3. Téléchargement : dans la page, `fetch` du PDF, blob, lien `<a download="nom.pdf">` cliqué par script (le nom choisi est honoré pour un blob). Puis `move_download` (nom exact, chemin Windows absolu du dossier `Factures reçues`) dans les 5 minutes.
4. Variante assistée : l'utilisateur clique le lien de la facture voulue et indique le mois ; lire alors le nom proposé par le navigateur (ou le demander) avant `move_download`.

## Vérification (lire le PDF)
- Numéro de facture, date d'émission, montant TTC, titulaire = la société, abonnement concerné.
- Si le même numéro est déjà présent (dans `Chargées Qonto` ou `Traitées`), c'est un doublon : le mettre dans `_doublons à confirmer`, sans suppression.
- Contrôler la continuité mensuelle : un mois sans facture correspond à un prélèvement sans justificatif à chercher.

## Fin
Charger sur le prélèvement correspondant (voir stockage-justificatifs-qonto), vérifier, puis déplacer dans `Chargées Qonto/<année>`. Comparer le numéro du nom de fichier avec le numéro imprimé : un même numéro répété sur plusieurs mois est une erreur à corriger.