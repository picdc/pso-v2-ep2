# 573 — Objets tombés sur les planchers hauts (phase 441)

2026-12-26. Code : `ext/items176/core.json`. Tests : `tests/test_plancher441.py`, `tests/jeu/plancher441.py`, `tests/jeu/plancher441_gc.py`.

## 1. Résultat

- **Au Vaisseau, le butin des planchers hauts se pose sur le plancher.** Avant, il tombait à la hauteur 0, sous le sol. On ne pouvait pas
  le ramasser.
- Rien d'autre ne change de place, dans aucun des deux épisodes.
- Extension : 0 octet. Serveur et cartes inchangés.

## 2. Cause

Un objet qui tombe naît à la hauteur 0. `item_object_drop_to_floor` (8C074148) cherche alors le sol sous un point placé 100 plus haut. Un
plancher à plus de 100 n'est pas vu, et l'objet reste à 0. L'épisode 1 n'a aucun plancher si haut. Le GC (80101FAC) part de 300.

Le mot 8C0741A0 passe de 100,0 (42C80000) à 300,0 (43960000). Seule cette fonction le lit.

## 3. Pourquoi rien d'autre ne bouge

Calcul sur les fichiers de collision, sans le jeu, avec le masque des objets posés (0x41) :

| Contrôle | Épisode 1 | Épisode 2 |
|---|---|---|
| Sol bas qui a un autre sol entre 100 et 300 au-dessus (grille de 10 unités) | 0 point | 0 point |
| Caisses et monstres placés : même sol trouvé avec 100 et 300 | 25 814 sur 25 814 | 2 428 |
| Placés sur un plancher manqué avec 100, trouvé avec 300 | 0 | 73 caisses, 94 monstres : toutes au Vaisseau |
| Aucun sol dans les deux cas | 22 | 9 |

Les 73 caisses sont dans trois cartes : `map_space01_01` (16 sur 54), `map_space02_00` (31 sur 52), `map_space02_01` (26 sur 53).

Essais dans le jeu. Chaque objet doit être posé sur le sol que le jeu trouve de 300 ; là où 100 trouve un sol, il doit être le même.

| Cas | Image d'avant | Maintenant |
|---|---|---|
| Vaisseau hors ligne, étage 4, variante 16 | **21 sur 38** ; les 17 autres à la hauteur 0, sous le plancher | 37 sur 37, dont 14 sur un plancher haut |
| Vaisseau à deux, étage 4 | — | 6 sur 6, dont 5 sur un plancher haut ; même hauteur sur les deux consoles |
| Jungle hors ligne, étage 8, carte `map_jungle04_01_01` | — | 20 sur 20 |
| Jungle à deux, étage 8 | — | 20 sur 20 |
| Épisode 1 hors ligne, étages 1 et 3 | — | 69 objets, aucun déplacé |
| Épisode 1 à deux, étages 1 et 3 | — | 31 sur 31 |

- Épisode 1 hors ligne : le banc a d'abord compté deux fautes, qui n'en sont pas. Un objet est tombé hors de tout sol et reste à 0, comme
  avant. Pour l'autre, les deux recherches diffèrent de 0,01, l'arrondi du calcul. Le critère du banc a été corrigé, puis appliqué aux
  mêmes relevés.
- Dans la Jungle, le sol le plus haut touché est à 100 : la recherche d'origine le trouvait déjà.

## 4. Monstres tués sur un plancher haut

**Sur le GC, un monstre tué sur un plancher à plus de 100 ne lâche jamais d'objet.** Avant de demander l'objet, le jeu cherche un sol à partir
de la hauteur 100 (GC 80105728, DC 8C1633A0) ; sans sol, il ne demande rien. Nous faisons pareil, et cette phase n'y touche pas.

Vu en jeu dans Dolphin (`plancher441_gc.py`, Vaisseau, étage 4, Normal, hors ligne). Seuls les loups sont comparés : ils sont présents en haut
et en bas, et leur mort est certaine. « Chances forcées » : en mémoire, chaque monstre a 100 chances sur 100 de lâcher quelque chose.

| Loups tués | À plus de 100 de haut | À 80 de haut ou moins |
|---|---|---|
| Chances du jeu | 5 tués, 0 objet | 6 tués, 1 objet |
| Chances forcées, premiers réglages | 7 tués, 0 objet | 5 tués, 2 objets |
| Chances forcées, réglages finaux | 10 tués, 0 objet | 11 tués, **9 objets** |

- En tout, **22 loups tués en haut, aucun objet**. Cinq Chaos Sorcerer tués en haut : aucun objet non plus.
- Premiers réglages : un tirage sur trois pouvait encore donner « rien », et le banc attendait trop peu dans une partie des essais.
- Une seule des deux cartes de l'étage a servi : sur l'autre, le banc n'a fait sortir aucun monstre.
- **Le test exact** : ce n'est pas « plancher à plus de 100 », mais « aucun sol sous le point (x, 100, z) », hauteur absolue. Un monstre sur une
  plateforme haute lâche donc quand même quelque chose s'il y a un sol plus bas à sa verticale. Les 94 monstres ci-dessous sont un maximum :
  aucun n'a de sol plus bas sous sa place de départ (calcul sur les cartes), mais un monstre qui a marché peut en avoir un.
- **Adresses** : celles de ce doc viennent du DOL PAL (GPOP8P). Pour la version USA, le coordinateur indique : demande de butin 0x80105538,
  pose sur le sol 0x80101DBC, `csnVecterUnder` 0x8007A544 (pas revérifié ici).
- Source publique concordante, signalée par le coordinateur : https://github.com/zeroz41/pso-decomp. Faits seulement, aucun code copié.
- Étendue : 94 monstres sont placés sur ces planchers, 22 à 37 sur environ 80 par carte. **Décision de l'utilisateur
  (2026-12-26) : on garde la règle du GC.** Le nombre qui la changerait (8C163510) reste à 100.

## 5. Limites

- Hors ligne et en ligne, seul l'étage 4 du Vaisseau a été joué. L'étage 3 est couvert par le calcul.
- Les quêtes n'ont pas été recomptées ; elles emploient les mêmes cartes, donc les mêmes sols.
