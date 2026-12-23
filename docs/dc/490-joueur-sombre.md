# 490 — Joueur presque noir en plein air (phase 330)

Défaut 3 du test global (doc 480). Le joueur vu de dos est presque noir au CCA, dans les Jungles, à la Montagne et sur la Côte.

## 1. Cause

Les cartes contiennent des lampes (`TObjLight`, type 4). Près d'une lampe, la direction de la lumière du personnage est un mélange
de celle de la zone et de celle de la lampe, dans le repère de la caméra. **Ce repère a Y et Z opposés entre le GC et le DC.**

| Fonction | DC | GC |
|---|---|---|
| `TObjLight_run_task` | 8C0EDDEC | 801944AC |
| lumière d'un personnage | 8C013C58 | 80134414 |

- Épisode 1 : les lampes sont réglées pour le DC. Le GC retourne Z pour les garder.
- Épisode 2, étages : le GC garde la direction telle quelle. Les lampes sont réglées pour son repère.
- Le DC lit donc les lampes de l'épisode 2 à l'envers. Le personnage est éclairé de l'autre côté : la caméra voit son dos noir.
- Le Labo (étage 0) suit la règle de l'épisode 1 : rien à corriger.

La table de lumière des zones (`lightentry.bin`) est juste : bonne entrée sur les huit étages lus en jeu.

Lampe du joueur à l'arrivée, lue en mémoire (Dolphin et Flycast ; Y et Z opposés entre les deux, couleurs identiques) :

| | GC | DC avant | DC après |
|---|---|---|---|
| CCA | (0 ; −0,44 ; −0,55) | (0 ; 0,18 ; 0,03) | (0 ; 0,44 ; 0,55) |
| Montagne, deuxième carte | (0,04 ; −0,07 ; −0,88) | (0,04 ; 0,07 ; −0,94) | (0,04 ; 0,07 ; 0,88) |

Les lampes tournent ou se balancent parfois : hors de ces deux points, une lecture ne se compare pas à la décimale.

L'écart est dans les valeurs calculées par le jeu, pas dans le rendu de Flycast.

## 2. Correction

`ext/lampes330` : `ext330_lamp_direction` remplace l'appel à `njUnitVector` dans `TObjLight_run_task`. Dans la zone 0x12, elle
retourne ensuite Y et Z. Les autres zones ne changent pas.

- Mots du jeu modifiés : **un**, 8C0EE074 (8C388570 avant).
- Extension : 96 octets de plus (`__ext_end` 8CFF67A0, limite 8CFFFC00).
- Aucun polygone ni texture en plus : ni TA, ni mémoire vidéo.

## 3. Résultat

Luminosité moyenne du personnage vu de dos, même point, même caméra (0 à 255) :

| Lieu | avant | après |
|---|---|---|
| CCA | 18 | 28 |
| Côte, départ | 35 | 39 |
| Montagne, arrivée | 15 | 24 |
| Fonds marins haut, deuxième carte | 33 | 50 |

La Jungle Est a le même éclairage que le GC à l'œil.
Les personnages comparés n'ont pas la même classe sur GC et DC : la comparaison avec le GC porte sur les valeurs, pas sur les pixels.

## 4. Pièges

- Dolphin rendu par la carte graphique tourne sans limite de vitesse : les appuis des menus deviennent des appuis longs et les menus
  ratent. Mettre `EmulationSpeed = 1.0` pour une sonde.
- qemu-sh4 n'a pas `fipr` en simple précision : `njUnitVector` est un talon dans le test.

Test : `tests/test_lampes330.py`.

Images comparées avec celle de la phase 358 : 698 fichiers de données et de quêtes identiques, quatre fichiers de code différents.
TA et tas non remesurés : la correction n'ajoute ni géométrie, ni texture, ni objet.
