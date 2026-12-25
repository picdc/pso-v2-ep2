# 317 — Phase 197 : ennemis de l'épisode 1 chargés seulement aux étages qui en ont ; pas de tampon de démo hors ligne

_2026-12-21. Leviers A et D de la mesure des Fonds marins ([317a-fonds-marins-mesure.md](317a-fonds-marins-mesure.md)), choisis par
la session de coordination. Spec : `specs/197-ressources-par-etage/`._

## Résultat

En jeu libre de l'épisode 2, la zone 0x12 ne charge plus les classes d'ennemis de l'épisode 1 dont l'étage ne se sert pas. Hors
ligne, le tampon d'enregistrement des démos (128 Ko) n'est plus alloué. La Jungle Est passe de 51 Ko à 402 Ko de tas libre.
Gain de 0,29 à 0,41 Mo par étage de la jungle (A : 0,16 à 0,28 ; D : 0,13). Vu dans Flycast.

## Le problème

La liste de ressources d'ennemis de la zone 0x12 (`ext154_enemy_assets`, entrée 18 de `area_enemy_asset_lists`) commence par
les sept classes recopiées de la zone 0x11 du DC : Hildebear (`TObjEneMoja`), Grass Assassin et son ombre (`TObjGrass`,
`TObjCGrass`), Evil Shark, Sinow Beat (`TObjEneMe3Shinowa`), Delsaber, Chaos Bringer. Le jeu les charge à chaque étage de la
zone. Le Temple et le Vaisseau ont leur propre liste (phase 175), les arènes de boss leur chargeur : ils ne passent pas ici.

## Le changement (`ext/zone197`)

| Mot | D'origine | Cible |
|---|---|---|
| 8C03C70C (`current_area_load_enemy_assets`) | 8C03C730 `area_load_enemy_assets` | `ext197_load` |
| 8C03C72C (`current_area_release_enemy_assets`) | 8C03C758 `area_release_enemy_assets` | `ext197_release` |

En jeu libre de l'épisode 2 (`quest_floor_maps_active == 3`), zone 0x12 : `ext197_load` lit les placements de l'étage, déjà en
mémoire (`map_enemy_sets`, `map_enemy_set_counts`). Il garde une classe de l'épisode 1 seulement si un placement l'emploie :

| Type DC | Classe gardée |
|---|---|
| 0x40 | Hildebear |
| 0x60 | Grass Assassin et son ombre |
| 0x63 | Evil Shark |
| 0x82, **0xD4** | Sinow Beat (Sinow Berill emprunte ses méthodes, phase 154) |
| 0xA0 | Delsaber |
| 0xA4 | Chaos Bringer |

Les autres paires (communes, les nôtres) restent, dans l'ordre. La libération défait la même liste, en sens inverse. Ailleurs
(épisode 1, quêtes, bataille, défi, autres zones) : la fonction du jeu. Le jeu en ligne de l'épisode 2 (phase 196) suit la même
règle.

**Phase 343 (doc 542)** : 0xD4 ne garde plus Sinow Beat ; Sinow Berill n'emploie rien de ses ressources (environ 124 Ko rendus).

**Phase 315 (doc 435)** : la même règle vaut aussi en quête de l'épisode 2 (`quest_floor_maps_active` 2).

Les sept classes ne sont employées, en jeu libre de l'épisode 2, que par le Sinow Berill (0xD4) : relu sur les placements de
l'image. Toutes les zones de la jungle en ont, sauf certaines variantes de la Jungle Nord.

## Levier D : le tampon des démos

`offline_game_init_table[42]` alloue 0x20000 octets (`demo_record_buffer_init` 8C09CE50). Ce tampon sert :

- aux démos par paquets, modes 20 à 25 (`game_mode_demo1_init`…, `PSO_DEMO_00x.BIN`) : **aucun de ces fichiers sur le disque** ;
  l'écran titre joue un film (mode 18) ;
- en ligne, à l'enregistrement des paquets reçus (`demo_record_packet`, appelé par `TProtocol_parse_packet`) et à leur relecture.

Hors ligne (séquence 15), rien ne l'emploie. `ext197_demo_init` ne l'alloue plus et remet à zéro ce que l'init du jeu remet
(tampon, taille, compteur, mode) ; `ext197_demo_release` ne libère que s'il existe. En ligne : les fonctions du jeu.

| Mot | D'origine | Cible |
|---|---|---|
| 8C313C90 (`offline_game_init_table[42]`, init) | 8C09CE50 `demo_record_buffer_init` | `ext197_demo_init` |
| 8C313C94 (même rang, libération) | 8C09CE98 `demo_record_buffer_release` | `ext197_demo_release` |

Vaut pour tout le jeu hors ligne, épisode 1 compris (Forêt vue dans Flycast, tampon à 0).

## Place

`ext/zone197` : ~0,9 Ko de code et de données ; en bss, la liste réduite (48 paires, 384 octets) et son compte. Quatre mots.

## Mesure (Flycast, tas libre après chargement, octets)

| Étage | Avant (phase 196) | A seul | A + D | Gain total | Classes de l'épisode 1 gardées |
|---|---:|---:|---:|---:|---|
| 5 Centre de contrôle | 875 680 | 1 033 312 | 1 162 944 | +287 264 | Sinow Beat |
| 6 Jungle Nord, jeu 0 | 494 272 | 775 904 | 905 536 | +411 264 | aucune |
| 6 Jungle Nord, jeu 1 | 494 496 | 652 128 | 781 760 | +287 264 | Sinow Beat |
| 7 Jungle Est | 51 136 | 272 416 | 402 048 | +350 912 | Sinow Beat |
| 8 Montagne | 555 136 | 712 768 | 842 400 | +287 264 | Sinow Beat |
| 9 Côte | 338 080 | 495 712 | 625 344 | +287 264 | Sinow Beat |
| 1 Temple Alpha | 640 512 | 639 840 | −672 | liste du Temple, inchangée |
| 12 Gal Gryphon | 334 304 | 333 632 | −672 | chargeur de l'arène, inchangé |
| 16 Gol Dragon | 929 504 | 928 832 | −672 | idem |

Temple et arènes : mesurés avec A seul (−672 : le code de l'extension) ; D leur rend aussi 0,13 Mo. L'estimation de la doc 317a (0,91 Mo, d'après la taille des fichiers de la GSL) était trop haute.
Sinow Beat pèse ~124 Ko ; les six autres classes ~158 Ko.

## Tests

`tests/test_zone197.py` : quatre mots détournés ; sous qemu, étage sans ennemi de l'épisode 1, Sinow Berill, chaque type, la
fonction du jeu ailleurs ; tampon des démos absent hors ligne, fonctions du jeu en ligne.

## Pas encore vu

- Combat contre un Sinow Berill après le changement (sa classe est gardée, ses ressources aussi).
- Console.
