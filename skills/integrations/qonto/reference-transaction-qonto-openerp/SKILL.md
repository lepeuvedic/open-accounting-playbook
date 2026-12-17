---
name: "reference-transaction-qonto-openerp"
description: "Comment noter la référence d'une transaction Qonto dans les champs OpenERP (paiement, écriture, lignes, facture) pour la retrouver par la recherche Qonto, pour chaque société suivie dans le projet."
---

# Référence de transaction Qonto dans OpenERP

But : depuis une référence lue dans OpenERP, retrouver instantanément la transaction dans la boîte « Rechercher une transaction… » de Qonto. Sources de vérité : la valeur exacte du champ `transaction_id` de l'API Qonto (`list_transactions` / `get_transaction`) ; ne jamais la reconstituer à partir d'un UUID ni la recopier d'une facture.

## Ce que la recherche Qonto accepte (testé le 02/12/2026, une des sociétés suivies)
La recherche exige la valeur **complète** de `transaction_id`, préfixe compris. Elle ignore la casse.

| Saisie | Résultat |
|---|---|
| `transaction_id` complet, minuscules ou majuscules | trouvé |
| `transaction_id` complet de 72 caractères (forme longue) | trouvé |
| même valeur tronquée à 64 caractères | rien |
| préfixe partiel, ou suffixe seul (`1906c7-e1cf4`) | rien |
| UUID Qonto brut (`id`) ou UUID tronqué | rien |
| numéro nu (`273`) | ne tombe que sur un montant, pas sur la transaction |

Pour tester : ouvrir `https://app.qonto.com/organizations/<slug>/transactions?query=<valeur>` dans le navigateur intégré et lire le résultat (le slug de l'organisation figure dans `get_organization`). Vérifier d'abord que Qonto est connecté à la bonne société.

## Formes de `transaction_id` rencontrées (le préfixe est propre à la société, de la forme `<slug-organisation>-<rang du compte>-transaction-`, 35 caractères dans l'exemple observé)
- numérique : préfixe + `273` (transactions anciennes) ;
- courte : préfixe + `1906c7-e1cf4` (6 + 5 caractères, jusqu'à mi-août 2024) ;
- longue : préfixe + 37 caractères, soit 72 au total (UUID dont le dernier groupe est coupé par un tiret, à partir de septembre 2024).

L'UUID `id` de la transaction n'est pas dérivable de la forme courte : toujours lire `transaction_id` dans l'API, et rapprocher la transaction par son UUID ou par date et montant.

## Règle de saisie
Les champs OpenERP (`reference` du paiement, `ref` de l'écriture et de ses lignes) sont limités à 64 caractères.
1. Si le `transaction_id` complet tient en 64 caractères : le copier **tel quel** (pas d'abréviation inutile ; ne pas réécrire ce qui fonctionne déjà).
2. Sinon (forme longue, 72 caractères) : remplacer le préfixe par une abréviation prévisible et conserver tout le reste, tirets compris :
   - `<initiales de la société><rang du compte>xac-`, par exemple `AB1xac-` (« AB » = initiales du slug de la société, « 1 » = rang du compte, « xac » = transaction), soit 7 + 37 = 44 caractères ;
   - chaque société a son propre slug Qonto : le lire dans un `transaction_id` de cette société avant la première utilisation et vérifier la recherche.
3. Pour chercher dans Qonto une référence abrégée, la réexpanser mécaniquement (`AB1xac-` devient `<slug-organisation>-1-transaction-`) avant de la coller dans la recherche.

## Où l'écrire
- paiement (`account.voucher.reference`) ;
- écriture de paiement et compensations (`account.move.ref`) ;
- **lignes** d'écriture (`account.move.line.ref`) : elles ne reprennent pas la modification de l'écriture, les écrire explicitement ;
- champ Payment Reference de la facture, pour les paiements isolés ; pour une facture groupée, une valeur par paiement (la facture porte « multiple »).

## Pièges
- Une référence recopiée de la facture ou du nom de fichier (UUID tronqué à 64 caractères) ne retrouve rien dans Qonto : elle ne doit jamais remplacer le `transaction_id` de l'API.
- Après correction, contrôler par comptage (`search_count`) que les nouvelles références couvrent tous les paiements, écritures et lignes attendus, puis tester quelques références dans la recherche Qonto.
- Les skills de saisie qui parlent de « transaction_id tronqué à 64 caractères » sont à lire avec cette règle : une troncature rend la référence introuvable.