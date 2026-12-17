---
name: invoice-filing
description: "Range les factures PDF d'une société (renommage, Chargées Qonto, Traitées par trimestre) en déléguant les opérations sur fichiers à un agent, à partir d'une liste de chemins et de leur stade."
---

# Rangement des factures : orchestration

Ce skill ne touche pas lui-même au système de fichiers. Il prépare **une commande** pour un agent, la lui envoie, et relaie le **compte rendu** des déplacements et renommages. Les règles de nommage sont dans `invoice-naming`, les consignes d'exécution dans `invoice-filing-agent`.

## Cycle de vie d'une facture

1. **Brute** : téléchargée (automatiquement par move-download, ou à la main) à la racine de `Factures reçues/` ; elle est nommée selon `invoice-naming` avant tout chargement Qonto (sauf factures émises par la banque elle-même).
2. **Chargée Qonto** : attachée comme justificatif ; le fichier va dans `Factures reçues/Chargées Qonto/<année>/`.
3. **Traitée** : écriture saisie dans OpenERP ; le fichier va dans `Factures reçues/Traitées/<AAAA>Q<n>/` (trimestre de la **date de facturation**). Un fichier « Traitée » n'est plus jamais déplacé ni renommé.

Le label Qonto « Comptabilité » donne le stade : aucun label → « Chargée Qonto » (si le justificatif est chargé) ; « Facture saisie » ou « Paiement enregistré » → « Traitée ».

## Entrée du skill

- la **société** ;
- une liste de fichiers PDF, chemins **relatifs au dossier Comptabilité** de la société (le nom de la société n'est pas répété) ;
- le **stade** de chaque fichier : `Chargée Qonto` ou `Traitée`.

Un fichier encore brut (non chargé) ne relève pas de cette délégation : le nommer avec `invoice-naming`, puis revenir ici une fois le chargement Qonto fait.

## Déroulement

1. Retrouver le chemin du dossier Comptabilité de la société dans la mémoire du projet, s'il y est.
2. Lancer **un agent** (type general-purpose, qui dispose de `device_bash`) avec le prompt ci-dessous, rempli. Un seul agent pour toute la liste.
3. Relayer son compte rendu tel quel (une ligne par fichier : chemin reçu → chemin final, statut), puis signaler les anomalies. Ne pas refaire les opérations soi-même ; si une anomalie demande une décision (conflit, nom non conforme), la poser à l'utilisateur.

### Prompt à envoyer à l'agent

```
Tâche : classer des factures PDF, rien d'autre. Applique le skill invoice-filing-agent (et invoice-naming pour les noms).
Société : <société>
Dossier Comptabilité : <chemin, ou « à localiser parmi les dossiers connectés »>
Chemins relatifs à ce dossier. Fichiers :
[Chargée Qonto] <chemin>
[Traitée] <chemin>
...
Règles impératives : ne jamais déplacer ni renommer un fichier situé sous Traitées/ ; ne jamais écraser ni supprimer ; ne pas déplacer un fichier dont le nom n'est pas conforme à invoice-naming ; ne rien faire hors du dossier Comptabilité.
Réponse : une ligne par fichier « <chemin reçu> → <chemin final complet> [statut] », puis les anomalies.
```

## Retrouver un fichier existant

Le nom commence par la date de facturation, donc :

1. Fenêtre de dates autour de la transaction : facture possible de J−45 à J+3 par rapport au paiement.
2. Chercher d'abord dans le dossier indiqué par le label Qonto (Chargées Qonto ou Traitées/<période>), puis dans l'autre.
3. Recherche insensible à la casse sur le fournisseur.

```bash
find "Factures reçues" \( -iname "*onshape*" -o -iname "*ptc*" \) 2>/dev/null
find "Factures reçues/Traitées/2024Q4" -iname "*onshape*"
```

## Voir aussi
`invoice-naming` (convention et contrôle de nom), `invoice-filing-agent` (exécution), `stockage-justificatifs-qonto` (chargement Qonto, étape amont).