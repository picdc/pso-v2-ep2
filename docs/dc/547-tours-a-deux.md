# 547 — The East Tower et The West Tower à deux (phase 348)

_2026-12-25. Étape 2 du doc [544](544-ep2-plusieurs-humains.md). Parties à deux : [546](546-ep2-a-deux.md). Essai : `tests/jeu/tours348.py`.
**Aucun code de jeu : extension 0 octet, aucun mot du jeu, aucun fichier de disque.**_

## 1. Résultat

Les deux quêtes se jouent à deux, du guichet du Labo à la quête réussie. Seule la condition « un joueur » des fichiers servis est levée
(`tools/dc/quest416.py`, `META`). Il faut l'image de la phase 347 et le serveur `phase347-ep2-multi`.

## 2. Vérifié

Flycast, serveur local, Hard, deux consoles, image de la 347 avant l'arrivée de la 436.

| Quoi | The East Tower | The West Tower |
|---|---|---|
| Guichet : le chef choisit, l'autre attend à côté | quête chez les deux | quête chez les deux |
| Étages | 5 et 17 | 10 et 17 |
| B rentre au Labo pendant que A se bat, puis revient | accord | accord |
| Epsilon (PV mis à 1, tué à l'arme par A) | mort chez les deux | mort chez les deux |
| Fin (registre 254), retour au Labo, réussite (255) | les deux | les deux |
| Comparaisons | 12 sur 12 | 12 sur 12 |

## 3. À savoir

- Le guichet demande que **tous les membres soient à moins de 50 du chef** (8C25BE3C). Sinon : « Wait until all of your members are ready. »
- Après l'Epsilon, la quête attend que **chaque** joueur coure un instant.
- Un Recon blessé a tous ses PV chez un joueur qui revient, jusqu'au prochain coup : comme sur GC (doc 546 §4). Vu une fois à l'étage 10.

## 4. Pas vérifié

- Le trajet à pied, les vagues et les portes à clé : l'essai pose les joueurs près de chaque chose.
- La demande de Hopkins et de son père à deux ; la récompense en mésètas de chaque joueur.
- Trois et quatre joueurs, charge et tas compris ; départ d'un joueur en pleine quête ; mort d'un joueur ; console réelle.
