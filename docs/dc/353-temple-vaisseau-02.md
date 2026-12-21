# 353 — Phase 233 : cartes _02 du Temple et du Vaisseau

_2026-12-21. Demande de la coordination, pour les quêtes du Labo 5-3 et 6-3 (Objets). Spec : `specs/233-temple-vaisseau-02/`._

## Ce qui change

Quatre variantes de carte de plus dans la zone 0x12, à la suite des Fonds marins :

| Variante | Carte GC | Lumière (zone GC) | Nom |
|---|---|---|---|
| 23 | `map_ruins01_02` | 0x13 | Temple Alpha |
| 24 | `map_ruins02_02` | 0x14 | Temple Beta |
| 25 | `map_space01_02` | 0x15 | Spaceship Alpha |
| 26 | `map_space02_02` | 0x16 | Spaceship Beta |

- Les init de zone du Temple (175) et du Vaisseau (182) acceptent ces variantes (`VAR_02`) : mêmes objets, ennemis, sons, lumière.
- Les noms de zone (`ext175_area_name`) vont jusqu'à 26.
- Cartes converties comme les `_00` et `_01` (`--split-floor`). La 23 n'a pas de ciel, comme les autres cartes de Temple Alpha.
- Outil : `tools/dc/zone233.py` (reprend zone231).

## Jeu libre : inchangé

Le GC n'a **aucun placement `_02`** dans `gsl_set_object.gsl` ni `gsl_set_enemy.gsl`, seulement les cartes. Ces cartes ne
servent donc qu'aux quêtes 5-3 et 6-3 (423, 428), qui apportent leurs placements et désignent la carte par leur table
des étages. La table `ext190_floors` ne change pas. Le traducteur d'Objets met 23/24 (5-3) et 25/26 (6-3) aux étages 1 à 4.

## Mesures (Flycast, Normal, sans placements)

| Étage | Carte | Tas libre | Plus grand bloc |
|---|---|---:|---:|
| 1 | 9 (`_00`, jeu libre) | 768 992 | 729 408 |
| 1 | 23 | 1 259 520 | 1 209 824 |
| 2 | 11 | 747 424 | 705 920 |
| 2 | 24 | 1 232 224 | 1 182 528 |
| 3 | 13 | 537 440 | 496 000 |
| 3 | 25 | 826 816 | 777 120 |
| 4 | 15 | 547 904 | 498 144 |
| 4 | 26 | 713 728 | 664 032 |

Sans placements, les ennemis de la zone ne sont pas créés ; avec ceux des quêtes, on retombe vers les chiffres des `_00`.
Marge large. Les quatre cartes s'affichent (photos hors dépôt, `scratch/p233/cartes02.png`).

## Place

Extension : +704 octets (paquet 322 464 → 323 168), dont les quatre noms. Aucun mot de plus. `/PSO/EP2` : 291 entrées sur 384.

Suite : 667 tests, 0 échec, 17 sautés.
