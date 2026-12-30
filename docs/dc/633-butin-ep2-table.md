# 633 — Butin de l'épisode 2 en jeu libre : une adresse fausse (phase 487)

## 1. Le défaut

- En jeu libre de l'épisode 2, `ext190_drop_area` (phase 190) donne la zone de butin de l'étage, puis appelle la fonction de zone d'ItemDLL.
- Le jeu d'origine lit la table de fonctions au mot **+4** de `item_dll_file` (8C4EBD5C ; lecture en 8C1642D2), puis la fonction au mot +8.
- Notre code la lisait au mot **+0**. Il y a là le début du code d'ItemDLL : l'« adresse » appelée était 62506340, des instructions.
- Touchés : les trois appels du tirage (variations, caisses, monstres), en jeu libre de l'épisode 2, hors ligne, et en ligne quand le client
  tire. Pas touchés : l'épisode 1, le défi et les quêtes, qui passent par la fonction du jeu.
- Vu par le Flycast strict : exception 0E0, PC 625F6812, PR 8CFBDD1A, à la mort d'un Dimenian (image i3). Le Flycast ordinaire
  continuait, et l'essai de la phase 481 y avait réussi. Sur la console, un plantage est attendu ; il n'a pas été constaté.
- Le test de la phase 190 imitait la même erreur : il plaçait la table au mot +0.

## 2. La correction

- `DropContext` a maintenant ses deux mots : le code, puis la table.
- La vraie fonction laisse les zones 1 à 10 telles quelles (11 → 3, 12 → 6, 13 → 8, au-delà → 10, moins de 1 → 1). L'extension donne 1 à 9.
  La zone du tirage est donc celle du doc 310, comme voulu depuis la phase 190.

## 3. Revue des autres appels dans `ext/`

- `item_dll_file` n'est lu nulle part ailleurs.
- Les appels par table de méthodes (`vt[2 + n]`) sautent tous les deux mots d'en-tête.
- Les autres pointeurs de fonctions (`ext365_boss_net`, `ext190_quest_hook`, couples `load` / `release`…) sont à nous. La table des opcodes de
  quête (`ext/quest323`) est lue au second mot de chaque paire.
- Revue par recherche dans le texte, pas par une preuve.

## 4. Contrôles

- `tests/test_zone190.py` : le mot +0 contient du code, la table est au mot +4. Plante sur le code d'avant, réussit après.
- Banc `tests/jeu/butin487.py`, Flycast strict, joueur seul, Normal hors ligne. Chances de lâcher forcées dans la mémoire du banc. Image d'essai :
  `scratch/p487/i1`.

| Essai | Étages | Résultat |
|---|---|---|
| Hors ligne | 1 à 9 | à chaque étage, des monstres tués et des caisses cassées laissent des objets ; 0 faute |
| En ligne, butin tiré par le client | 1, 3, 6 | de même ; 0 faute |
| Témoin, image i3 (sans la correction) | 1 | le jeu s'arrête à la même adresse fausse dès le premier appel |

- Zone du tirage aux étages 1 à 9 : 1, 2, 3, 4, 8, 5, 6, 7, 8, comme au doc 310. La fonction d'ItemDLL, appelée en jeu, rend 1 à 10 pour 1 à 10.
- Un rare ajouté qui tombe et se ramasse (`sections460.py ajoute`, chance forcée) : RED PARTISAN (épisode 1, hors ligne) et VICTOR AXE
  (épisode 2, en ligne) ; 0 faute.

## 5. Pas fait

- La vraie console.
- Les trois arènes (étages 12, 14, 16) : même code, butin des boss non essayé ici.
- Au Vaisseau, deux passages hors ligne ont frappé une cinquantaine de caisses : environ la moitié ont donné un objet. Rien n'indique un lien avec
  cette phase ; la cause n'a pas été cherchée.
