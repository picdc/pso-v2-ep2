# 285 — Décor de l'arène du Gal Gryphon (phase 172)

_2026-12-20. Suite de `281-arene-gryphon.md`. Image : `pso/scratch/p172/gdi/disc.gdi`, piste 3 `85ed088d…`.
Outil : `tools/dc/zone172.py`. Essai console à faire._

## 1. Ce qui est ajouté

| GC | DC (`ext/arena172/`) |
|---|---|
| `TObjBoss5FloorGrass` (8028A290) : 135 touffes | emportées par un coup au sol à moins de rayon + 15 |
| `TObjBoss5FloorStone` (80289040) : 52 dalles | emportées à moins de rayon + 50, avec une poussière |
| `TObjBoss5Pillar` (8028ADE4) : 12 piliers | s'effondrent si le corps ou une aile passe à moins de rayon + 50 ; le socle reste |
| `TObjBoss5PillarDemo` (8028A3D8) | tombe à l'image 265 de la démo d'entrée, à demi-vitesse |
| `TObjBoss5PillarSmoke` (8028A744) | deux fumées par débris (0x213, 0x214), placées par le dessin |
| `TObjBoss5Ctrl` (80067334) | vent toutes les 90 à 150 trames ; crée le reste |

- Le boss appelait déjà ces effets par les crochets `ext168_arena` (phase 168) : `gryphon.cpp` ne change pas.
- Boss déjà vaincu : arène nue, comme sur GC. L'état de la salle est lu à la première trame.
- Fichier : `ZONE172_ARENA.BML`, avec les sept textures de `obj_boss5_common.GVM`. Chargé dans l'arène seulement.
- Sons : 0x30054 (vent, GC 0x40033215) et 0x30055 (pilier, GC 0x4003A819) à la fin de `SE_BOSS05.MLT` ; fin AICA
  0x1DD2E0 sur 0x1EBEC0.

## 2. Un piège de la bibliothèque

Chaque touffe est un nœud sans modèle. Son bit 3 de `evalflags` (caché) doit rester mis : sans lui, `njCnkSimpleDrawObject` lit
un pointeur nul et la console redémarre. Une touffe emportée est donc marquée par le bit 4 (enfants non parcourus), comme sur GC.

## 3. Écarts

- Pas de reflet mouvant sur les dalles (effet propre au GC).
- Pas d'éclats de roche : le DC n'a pas de particule à modèle (0x210, 0x211). Une poussière de pas les remplace.
- Les nœuds hors de l'écran ne sont pas envoyés (`docs/dc/283-decor-hors-ecran.md`).

## 4. Essais dans Flycast (écran virtuel)

| Point | Vu |
|---|---|
| Démo d'entrée | un pilier s'effondre en morceaux, avec sa fumée |
| Combat | 33 touffes sur 135 et 20 dalles sur 52 emportées à la mort du boss |
| Vol du boss | deux piliers éloignés renversés pendant la démo d'entrée (relevé en mémoire) |
| Mort du boss, retour en ville | tas rendu en entier : 2 109 856 octets |

- Tas libre dans l'arène : 441 Ko à l'arrivée, 382 Ko d'un seul tenant (579 Ko au plus bas en phase 168).
- Les PV du boss ont été abaissés et ceux du joueur remontés. Le dernier coup est un vrai coup de sabre.
- Pas vérifié : sons à l'oreille, fluidité, console, difficulté Ultimate.

## 5. Contrôles

- `tests/test_arena172.py` : 8 tests (création, souffle, chute, vent, libération, fichier absent, boss vaincu, BML).
- Suite complète : 394 tests, 0 échec, 17 sautés.
