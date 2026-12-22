# 427 — Décors des cartes de l'épisode 2 (phase 307)

_2026-12-23. Suite du doc 426 (§5). Code : `ext/zone307/`, `tools/dc/zone307.py`. Test : `tests/test_decors307.py`.
Brouillon : `../scratch/p307/`._

## En bref

- Chaque carte GC a un fichier `map_*d.dat` : des objets créés seulement quand la caméra approche. Il n'était pas porté.
- 24 fichiers portés, 123 080 octets sur le disque. Particules, lumières, sons, radar et quelques objets.
- **Le radar change** : une salle n'y apparaît qu'une fois visitée, comme sur GameCube.
- Coût : quelques Ko de tas. Volume du TA et cadence : pas d'écart mesurable.
- Pas porté : les classes que le DC n'a pas, et celles dont le modèle n'est pas chargé (§3).

## 1. Le défaut

`map_d_dat_sets_load` (8C09D8D8) prend le nom du fichier dans la table des placements, qui a 18 zones. Pour la zone 0x12, il lisait
après la table. Un détour donne maintenant le nom d'après la variante de carte. Les autres zones suivent le code d'origine.

Format : entrées de 0x44 octets, petit-boutiste, le même au GC et au DC. Type en +0, position en +0x10, rayon ou numéro de
particule en +0x28, salle en +0x34. Le champ d'état (+2) et un pointeur resté dans le fichier (+0x40) sont remis à zéro.

## 2. Ce qui est gardé

| Classe | Rôle | Cartes |
|---|---|---|
| 0x01 | particule, numéros 72, 75, 78, 87 à 90, 92, 113 | toutes |
| 0x04 | lumière | toutes |
| 0x0E | numéro de salle du joueur (`TObjRoomId`) | toutes |
| 0x17 | révèle une salle du radar (`TObjRaderCol`) | toutes |
| 0x06 | son | Temple, Vaisseau |
| 0x1E, 0x1A8 | objets du Temple | Temple |
| 0x208, 0x209, 0x213 | objets déjà posés dans ces cartes | Montagne (0x209), Côte, Côte de nuit |
| 0x105 | objet de la Tour | Tour |
| 0x223 | objet des Fonds marins | Fonds marins |

Les particules ont les mêmes données au DC et au GC, sauf un champ de la 90 (0 au DC, 0,1 au GC). Le DC ne les dessine plus au-delà de
200 unités ; le GC va jusqu'à 400 ou 600.

Entrées gardées : Jungle Nord 75, Est 73, Montagne 99 et 139, Côte 110, Côte de nuit 91, centre de contrôle 43, Temple 75 à 198,
Vaisseau 1 à 5, Fonds marins 59 à 116, Tour 49.

## 3. Ce qui est retiré

- **0x85, rais de lumière (`TKomorebi`)** : 6 à 31 par carte dans cinq jungles. La classe existe au DC, pas son modèle dans cette zone
  (chargeur 8C081A8C). C'est l'écart le plus visible qui reste. Une étape à part est possible.
- 0x01, numéros 512 et plus : ils viennent d'un fichier de particules du GC, que le DC n'a pas.
- 0x07, collisions de brouillard : numéros 68 à 107, la table du DC a 64 entrées, et le brouillard de la phase 354 l'utilise.
- 0xCD, 0x170, 0x190 au Vaisseau : classes du DC, ressources à charger.
- Classes absentes du DC : 0x28 (sons d'ambiance), 0x29, 0x20B, 0x20C, 0x20D, 0x211, 0x212, 0x220 (poissons), 0x225, 0x226, 0x227.
- 0x213 à la Montagne (2 entrées) : modèle non chargé.

## 4. Le radar

Comparé dans Dolphin et dans Flycast, à l'arrivée :
- Centre de contrôle, Jungle Nord, Côte : le radar est vide sur GC. Il l'est maintenant sur DC ; avant, la salle était montrée.
- Jungle Est, même point (810, -37, -617) : même salle montrée des deux côtés, et mêmes particules bleues.
- Montagne : salle montrée des deux côtés.
- Joueur posé sur le déclencheur le plus proche : la salle apparaît, sur les cinq cartes essayées.

## 5. Mesures

Dans Flycast, 11 étages en jeu libre avec et sans décors, puis 5 quêtes avec décors. Libre au plus bas pendant le balayage :

| | tas principal | `obj_heap` |
|---|---|---|
| Jeu libre, pire étage | 260 896 (Fonds marins, étage 11) | 219 400 (Temple, étage 2) |
| q494 | 257 184 (étage 7) | 227 160 (étage 17) |
| q216 | **199 776** (étage 7) | 280 760 (étage 9) |
| q222 | 359 104 (étage 4) | 199 720 (étage 2) |
| q239 | 311 808 (étage 10) | 325 256 (étage 16) |
| q201 | 554 240 (étage 16) | **197 544** (étage 16) |

- Tout reste au-dessus de 150 Ko.
- TA, part de 0x10F700 : 0,86 au plus (Tour en q222, étage 14, sans décors). Avec décors, 0,84 au plus (Jungle Est).
- Cadence, 16 à 28 vues par étage, même variante avec et sans : moyennes à 0,4 image près (Fonds marins 27,96 et 28,04 sans ;
  27,65 à 28,27 avec). Même résultat en q494.
- Ces nombres dépendent des monstres présents et de la variante tirée ; ils ne se comparent pas à l'octet.

## 6. Mots du jeu et octets

- Un détour : 8C09D8D8. Aucun autre mot du jeu.
- Extension : 960 octets. Fin de la bss à 8CFE8C80 sur master 877eb60, marge 94 080.
- Disque : 24 fichiers `/PSO/EP2/MAP_*D.DAT`. Comparé à l'image de la 354, seuls `DP_ADDRESS.JPN` et `ZONE168_CODE.BIN` changent :
  **les fichiers de quête sont identiques à l'octet**.

## 7. Vérifié

- qemu-sh4 : chargeur de la zone 0x12 (nom, taille, place) ; autres zones, même résultat que la fonction d'origine.
- Flycast : image finale (master 877eb60), sept étages rejoués en jeu libre et en q216. Les mesures du §5 viennent d'une image d'avant la 317.
- Suite : 1111 tests, 0 échec, 17 sautés.

## 8. Reste à voir

- `TObjRoomId` change le numéro de salle du joueur, comme sur GC. Aucune quête n'a été jouée en entier avec les décors.
- Les sons du Temple et du Vaisseau n'ont pas été écoutés.
- Épisode 1 : vérifié sous qemu, pas rejoué dans Flycast.
- Rien n'est essayé sur console.
