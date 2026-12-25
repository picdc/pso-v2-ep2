# 534 — Gallon's Shop : le lot de l'échange (phase 424)

_2026-12-24. Suite de [517](517-boutique-gallon.md) et du constat de [482](482-test-global-2.md) §6._

## 1. Réponse

**Le jeu donne bien le lot. L'essai de la 392 lisait le sac trop tôt.** Aucun code de jeu changé, aucune image à refaire.

## 2. Pourquoi 18 Photon Drops

- Le père remercie d'abord, puis le script retire les Photon Drops, **un par image** ([517](517-boutique-gallon.md) §2) ; en une seule image depuis la phase 428b ([538](538-coupure-gallon.md) §6).
- Le lot est créé (`item_create2`) après la dernière pièce, pas avant.
- L'essai appuyait six fois sur A, puis lisait le sac. La boucle n'en était qu'à 81 pièces : 99 − 81 = 18. Sa dernière photo montre
  encore la scène, sans la question « Is there anything else you'd like to exchange? » qui suit le lot.

## 3. Mesure

Flycast en ligne, image de la phase 422, serveur local, 99 Photon Drops au départ. Trois échanges, un par partie.

| Partie | Photon Drops, lecture après lecture | Lot | Erreurs du serveur |
|---|---|---|---|
| a | 99, 99, 99, 99, 77, 0 | 01023D (BLUE BARRIER) | aucune |
| b | 99, 99, 99, 99, 77, 0 | 030E6A (Heart Key) | aucune |
| c | 99, 99, 99, 99, 77, 0 | 030100 (Monofluid) | aucune |

Le reste du sac ne change pas. Le compteur 2 reste à 0x60.

## 4. Essai

`tests/jeu/boutique417.py … --qui hopkins --etapes 1,0,0,1,1 --lot` relit le sac jusqu'au lot. Il échoue s'il reste des Photon Drops
ou s'il n'y a pas exactement un objet neuf. Le contrôle est testé hors ligne (`tests/test_quest417.py`, `Echange`).
Les touches par défaut suivent le nouveau guichet : « Shops », puis la deuxième quête.

## 5. Pas vérifié

- Console. Chaque lot un par un : quatre vus (Monomate en 417, les trois d'ici).
- Joueur qui quitte ou coupe **pendant** la boucle : les pièces déjà parties seraient perdues sans lot. La scène bloque le joueur environ
  deux à trois secondes ; seule une coupure est possible. Non essayé.
