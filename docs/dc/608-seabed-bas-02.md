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
- `quest452.check_goal` : si le `.dat` servi a moins de monstres que le script n'en compte, q497 à q500 sont refusées ; les autres quêtes
  donnent une alerte.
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

## 5. Mesures

Règle des quêtes (utilisateur, relayée par la coordination le 2026-12-28) : elle doit tenir avec **un joueur et 3 PNJ** ; à quatre joueurs,
la mesure est indicative. Creux du tas ≥ 65 536, 0 refus, TA ≤ 0,9.

| Quête, étages | Équipe | Creux du tas | Plus grand bloc | Refus | TA au plus |
|---|---|---:|---:|---:|---:|
| q497, 5 et 11 | 1 + 3 PNJ | 402 688 | 402 656 | 0 | 0,55 |
| q498, 5 et 11 | 1 + 3 PNJ | 403 744 | 403 712 | 0 | |
| q499, 11 et 17 | 1 + 3 PNJ | 403 328 | 403 296 | 0 | |
| q500, 5, 10 et 11 | 1 + 3 PNJ | 401 344 | 401 312 | 0 | 0,552 (étages 10 et 11) |
| q502, 5 | 1 + 3 PNJ | 549 024 | 548 992 | 0 | 0,502 |
| q494, 6 | 1 + 3 PNJ | 125 984 | 125 952 | 0 | |
| q494, 6 | 4 joueurs | 127 200 | 127 168 | 0 | |
| q497, 5 et 11 | 4 joueurs | 404 864 | 404 864 | 0 | |
| q498, 5 et 11 | 4 joueurs (sans les espèces du §4) | 405 600 | 405 600 | 0 | 0,66 |
| q500, 10 et 11 | 4 joueurs | 403 520 | 403 488 | 0 | |

- À quatre : aller-retour en ville d'un joueur en plein combat, départ du chef, consoles d'accord.
- **q497 en entier à deux** : terminal du départ, 440 sur 440, terminal de la fin, réussite sur les deux consoles en 1 004 s de chrono.
- Image finale (avec la phase 465) : q497 à q500 refaites à un, réussies. Fichiers servis identiques à ceux des mesures ; l'image ne diffère que
  par les deux mots de l'opcode F8EA.
- Parcours et guichet (réussite posée par le banc) : q497 à q500 à un et à deux ; q434, q502, q494 et q222 à un, espèces comprises.

## 6. Ce que le banc a appris

- **Gi Gue** : il vole et sa barrière rend « MISS ». Le banc l'abandonnait après deux coups, et q502 restait à 37 sur 95. Il insiste
  maintenant. Le jeu n'y est pour rien.
- **Mort à la Tour (q499 à quatre)** : le **Megid** de la Del Lily, comme au GC (toutes difficultés, doc 298). Un joueur seul, au même
  endroit : résistance 100, vivant après 2 400 images à 60, 90 et 120 unités ; résistance 0, mort en une image, 3 143 PV perdus, la même
  perte qu'à quatre. Le banc ne tient la résistance que pendant ses coups. Le moment exact où elle manque à quatre n'est pas prouvé.

## 7. Après la fusion des phases 446 et 467

- Extension : 453 280 octets chargés, 47 232 de bss, marge 22 752.
- 56 quêtes servies : 174 fichiers identiques à ceux de leurs phases, 12 nouveaux (q497 à q500), **un différent** : le `.dat` de q235.
  Il garde un Deldepth de plus à l'étage 10 (variante 28). L'ancienne règle le retirait dès la variante 21, alors que la 28 charge son modèle.
- **À trancher, q211** (phase 446) : son script compte 843 monstres, comme son `.dat` GC ; le nôtre en a 841. Deux Gi Gue de l'étage 6
  (salle 15, vagues 3 et 4, hauteur −100) sont retirés à la traduction. `check_goal` le signale par une alerte. Règle en cause : pas cherchée.

## 8. Pas vu

- Console réelle ; sons des trois espèces à la CCA et à la Jungle Nord.
- Vraie fin par les terminaux : q497 seulement. q498 à q500 ont le même mécanisme, lu dans le script.
- q499 et q500 à la Tour à quatre joueurs, jusqu'au bout.
