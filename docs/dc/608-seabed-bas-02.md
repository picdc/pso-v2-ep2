# 608 — Fonds marins bas, carte _02, et quêtes q497 à q500 (phase 381)

_2026-12-28. Suite des docs [499](499-seabed-02.md) (carte haute _02) et [596](596-quetes-d.md) (lot 5). Outils : `zone249.py`,
`quest452.py`. Banc : `tests/jeu/quatre381.py`. Tests : `tests/test_zone381.py`, `tests/test_zone167.py`. Les fichiers de quête restent hors dépôt._

## 1. En bref

- La carte GC `map_seabed02_02` est dans l'image : variante **29** de la zone 0x12.
- Les quatre « Maximum Attack 4th Stage » (q497 à q500) sont servies.
- **Défaut corrigé en route** (§4) : Gibbles, Mericarol et Gi Gue n'apparaissaient pas hors de leur carte du jeu libre. Il touchait aussi
  q434, q502, q494 et q222.
- Extension : +544 octets chargés, +192 de bss. `/PSO/EP2` : 446 fichiers.

## 2. La carte

| Fichier | `_02` | `_00` |
|---|---:|---:|
| C.REL | 512 768 | 765 632 |
| N.REL | 613 440 | |
| D.REL | 428 960 | |
| R.REL | 15 968 | |

- Les quatre gros fichiers font 318 Ko de moins que ceux de `_00`.
- Mêmes ressources que les variantes 21 et 22, **plus Deldepth** : ces quêtes en placent 12, 25 et 10 par étage. Les règles des cartes 21
  et 22 ne changent pas (`zone219.enemy_skip`, test).
- Objet 0x12 (`TObjQuestCol`, sphère qui lance une étiquette) : même classe au DC. Gardé si son étiquette est dans la quête. Au Labo de
  q500, il ouvre le choix de l'étage.
- Table des fichiers : 464 places (448 avant), alerte à 456. Le dossier du disque reste à 12 secteurs. Le jeu lui-même compte 446 (quatre
  consoles).

## 3. Les quêtes

| Quête | Étages | Monstres | Compte demandé |
|---|---|---:|---:|
| q497 | 5, 11 | 440 | 440 |
| q498 | 5, 11 | 490 | 490 |
| q499 | 5, 11, 17 | 484 | 484 |
| q500 | 3, 4, 5, 9, 10, 11, 17 | 1 414 | 900 |

- **Départ** : le terminal du premier étage (étiquette 15). Chacun répond « Yes », puis « Mission Start », et 30 minutes au chrono.
- **Réussite** : le terminal de la fin (étiquette 17 à q497 et q498, 30 à q499 et q500) pose r254.
- **Compte** : vaincre tous les monstres donne « Terminated all enemies! ». Ce n'est pas la condition de fin.
- `quest452.check_goal` refuse une quête dont le `.dat` servi a moins de monstres que son script n'en compte.
- Pas joignables en cours, comme au GC : tous entrent avant le départ.

## 4. Des monstres qui n'apparaissaient jamais

- Vu à deux dans q497 : 433 vaincus sur 440. Manquaient les 6 Gibbles et le Mericarol de l'étage 5. À q498 : les 8 Mericarol.
- Cause (`ext/zone167`) : modèles du Gibbles chargés à la Montagne seulement, du Mericarol à la Jungle Est, du Gi Gue à la Côte. Sans
  modèle, la création rend 0 sans rien dire, et la vague suivante sort quand même.
- Remède : **en quête de l'épisode 2**, charger aussi l'espèce si un placement de l'étage l'emploie (lecture de `ext197_keep`). 192 octets.
  Jeu libre et fichiers de quête inchangés (`test_zone167.test_quete`). La Tour a sa propre liste.

| Quête | Étage | Monstres rendus |
|---|---:|---:|
| q497 | 5 | 7 |
| q498 | 5 | 8 |
| q499 | 5 | 15 |
| q500 | 3, 4, 5 | 7, 8, 15 |
| q434 | 5 | 11 |
| q502 | 5 | 27 |
| q494 | 6 | 15 |
| q222 | 5 | 1 |

