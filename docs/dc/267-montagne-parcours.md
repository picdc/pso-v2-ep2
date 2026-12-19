# 267 — Les quatre parcours de la Montagne (phase 164)

_2026-12-19. Suite de `266-montagne-objets.md`. Image : `pso/scratch/p164/gdi/disc.gdi`, piste 3 `9586f549…`.
Outil : `tools/dc/zone164.py`. Essai console à faire._

## 1. Les parcours

Le jeu GC hors ligne tire au sort une carte sur deux et un jeu de placements sur deux. Ici, les quatre sont au choix.

| Parcours | Étage | Carte et placements GC | Objets posés | Ennemis | Sortie |
|---|---|---|---:|---:|---|
| 1 | 0x11 | `map_jungle04_00_00_off` | 136 | 69 | (-470, -170, 55) |
| 2 | 0x10 | `map_jungle04_00_01_off` | 113 | 69 | (-470, -170, 55) |
| 3 | 0x0A | `map_jungle04_01_00_off` | 112 | 70 | (1260, 45, 1550) |
| 4 | 0x09 | `map_jungle04_01_01_off` | 121 | 67 | (1260, 45, 1550) |

Les types et les nombres d'ennemis sont ceux du GC. Les quatre étages visent la zone 0x12 (`map_designate_ex`).

## 2. Le guide

Un garde attend en ville, près du téléporteur. Menu : « Route 1 » à « Route 4 », « Any route » (au hasard),
« Stay here ». Le téléporteur mène toujours au parcours 1. La récompense est la même partout.

## 3. Objets ajoutés

| Type | Objet | Classe DC |
|---|---|---|
| 0x0017 | point de radar | `TObjRaderCol` (8C0341EC), ajoutée à la table |
| 0x0022 | interrupteur au contact | `TOKeyCol`, déjà là |
| 0x0023 | cible à frapper | `TOAttackableCol`, déjà là |
| 0x0025 | minuterie | `TOSwitchTimer`, déjà là |

## 4. Contrôles

- `tests/test_zone164.py` : 7 tests (script du guide interprété, hasard, sortie, étages). Suite : 256 tests, 0 échec.
- Image 163 refaite avec les outils modifiés : piste 3 `6ab0361f…`, identique.

Flycast, écran virtuel. Le pilote déplaçait le joueur et tuait les ennemis en mettant leurs PV à 0.

| Contrôle | Résultat |
|---|---|
| guide | choix 2, 3 et 4, « Any route » et « Stay here » essayés : bon étage, ou rien |
| portes | parcours 2 : les 7 ouvertes après les vagues ; parcours 4 : les 5 |
| interrupteur au contact | ouvre la première porte des parcours 2, 3 et 4 |
| minuterie, cible (parcours 4) | vues avec l'image 165 : 110 posé, puis 18 ; 9 coups sur la cible posent 11 |
| sorties 2, 3 et 4 | retour en ville (2 et 3 : avec l'image 165, même quête) |
| tas libre | 611 744 octets au parcours 4, 610 784 au parcours 1 ensuite : pas de fuite vue |

## 5. Pas vu

- Console, jeu en ligne à plusieurs, Ultimate.
- Parcours 3 : vagues jouées en partie seulement ; toutes ses portes n'ont pas été vues ouvertes.
- Le message de récompense n'a pas été relu à l'écran pendant ces essais.
