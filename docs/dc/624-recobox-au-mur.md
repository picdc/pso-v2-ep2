# 624 — Recobox qui restent debout : posées dans le mur, comme au GameCube (phase 478)

_2026-12-29. Suite des docs [614](614-defauts-quetes-servies.md) §5 et [620](620-brouillards-ep2.md) §5. Aucun code du jeu changé.
Flycast et Dolphin isolés, newserv local. Rien n'a été vu sur console._

## 1. Réponse

- **Conception d'origine du GameCube, rien à corriger.** Les quêtes posent ces boîtes dans le mur. Le sabre ne les atteint pas, un tir ou une technique oui.
- Dolphin donne le même résultat que Flycast aux mêmes places.
- **Les étages se finissent** sur DC avec une technique : q494 (143 sur 143), q502 (121 sur 121), q087 (81 sur 81).
- Notre banc de quête n'avait qu'un sabre : c'est lui qui restait bloqué.
- Conséquence pour le joueur : à ces étages, il faut au moins une arme à distance ou une technique d'attaque dans l'équipe.

## 2. Les boîtes

Étage 10, Fonds marins hauts. Type 0xDF, `param6` = 2 (au mur). Retrait : distance entre le centre de la boîte et le sol le plus proche.

| Quête | Fiche | Salle, vague | Place dans le monde | Retrait |
|---|---|---|---|---|
| q494 | 34 | 4, 1 | (1699,6 ; −4 ; 990,3) | 0,5 |
| q494 | 35 | 4, 1 | (1699,6 ; −4 ; 929,3) | 0,5 |
| q494 | 60 | 20, 2 | (−575,8 ; 0 ; 573,6) | 5,25 |
| q502 | 50 | 20, 2 | (815 ; −90 ; −740) | 5 |
| q502 | 52 | 20, 2 | (945 ; −90 ; −740) | 5 |
| q087 | 33 | 64, 1 | (1432,7 ; −30 ; 984) | 6,25 |

Les autres boîtes de ces étages ont un sol sous elles. Exemple : q494 salle 2, posée à 0,5 du mur mais du bon côté, meurt au sabre.
Sols et murs convertis : mêmes triangles qu'au GameCube, et même sol trouvé sous toutes les Recobox des trois étages.

## 3. La règle

Une boîte sans sol dessous, ou à 40 unités ou plus au-dessus, passe « en l'air » : sa sphère porte le drapeau 4 au lieu du 2.
Même test, mêmes valeurs dans les deux codes (GC 8031EEC8, DC `box_update_spheres`). Le drapeau n'est jamais retiré ensuite, des deux côtés.

## 4. Même essai des deux côtés

`tests/jeu/recobox478.py`, jeu libre. Une Recobox naturelle est amenée à la place exacte de la quête, avec 1 PV. Le joueur frappe de huit
directions et de trois ou quatre distances.

| Place | Sabre GC / DC | Pistolet GC / DC | Rafoie GC / DC |
|---|---|---|---|
| témoin au sol | tuée / tuée | tuée / tuée | tuée / tuée |
| q494, 34 | **non / non** | tuée / tuée | tuée / tuée |
| q494, 35 | **non / non** | tuée / tuée | tuée / tuée |
| q502, 50 | **non / non** | tuée / tuée | tuée / tuée |
| q502, 52 | pas essayé / **non** | pas essayé / tuée | tuée / tuée |

Drapeaux lus, identiques à la numérotation près : 3 au sol, 5 au mur (GC 0x8003 et 0x8005, DC 0x10003 et 0x10005).
Un témoin au pistolet a échoué une fois au GameCube, sur la carte de q502 ; cause non cherchée. La boîte placée ensuite au mur y est morte au pistolet.
Razonde tue aussi les places essayées sur DC (34, 50, 52) ; pas mesuré au GameCube. Les autres armes de mêlée n'ont pas été essayées.

## 5. Quêtes entières sur DC

Un joueur (FOnewm) et trois PNJ. Rafoie sur les boîtes « en l'air », sabre sur le reste. Image de la 383 (master b50b063).

| Quête, étage | Avant, au sabre seul | Avec Rafoie | Creux du tas | Refus |
|---|---|---|---|---|
| q494, 10 | 108 sur 143 | 143 sur 143 | 138 176 | 0 |
| q502, 10 | 104 sur 121 | 121 sur 121 | 215 040 | 0 |
| q087, 10 | 80 sur 81 | 81 sur 81 | 169 408 | 0 |

Aucune quête entière n'a été jouée au GameCube : seules les places l'ont été.

## 6. Pièges du banc

- Le verrouillage refuse une cible d'une autre salle que le joueur : la boîte déplacée doit prendre la salle de sa nouvelle place.
- Au GameCube, vérifier la carte chargée par une boîte connue : la variante demandée n'est pas toujours celle obtenue. Une carte par partie.
