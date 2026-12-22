# 460 — Règles 7 à 9 : Megid de Falz, monstres rares, pièges et plafonds (phase 350)

_2026-12-22. Lot R3 du doc 450. Code : `ext/regles350`. Tests : `tests/test_regles350.py`. Brouillon : `../scratch/p350/`._

## 1. Règles

| N | Règle | Ver.2 | GC (lu dans `PsoV3.dol`) |
|---|---|---|---|
| 7 | Megid de la 3e forme de Falz | créé sur le joueur ; à distance en Ultimate seulement | à 35 à 75 unités du joueur, du côté de Falz, toujours (800588C0) |
| 8 | Monstres rares | 0,001 | 0,002 (800ACABC, 800C1CC8, 800C411C, 800EB1A8) |
| 9 | Pièges de carte (`TOTrapAncient01`) | × 1, 3, 5, 14 | × 1, 2, 3, 6 (méthode 8017903C, table 80442B28) |
| 9 | Plafonds des Cavernes | × 1, 1, 1, 20 ; type « KeyQuick » : × 1, 4, 8, 20 | × 1, 2, 3, 6 (80168694, table 80441644) |

- Règle 8 : Rag Rappy, Hildebear, Poison Lily, Pofuilly Slime. Un rare imposé par la carte n'est pas touché.
- **La règle 9 adoucit l'Ultimate, mais durcit les plafonds simples en Hard et Very Hard.** C'est le GC.
- Le type « KeyQuick » change aussi : 2, 3 et 6 au lieu de 4, 8 et 20.

## 2. Écart au GC, voulu

Hors ligne seulement (`is_sequence_online`, 8C034CE4), comme la règle 6. En ligne, chaque console refait les tirages : une console sans
la règle verrait un autre monstre.

## 3. Code

- Sept fonctions recompilées de leur preuve et détournées : 8C1BA834, 8C04FE4C, 8C03B250, 8C05CD44, 8C0F88D0, 8C1415F0, 8C12A318.
  Une seule expression change dans chacune.
- Plafonds : la correction est faite au moment du coup (8C12A318), commun aux trois types. Le champ +0x354 garde la valeur du Ver.2.
- Couper une règle : `--regle-off 7` (8 ou 9), ou 0 dans l'octet 8C2B7D47 (48, 49).
- Mots du jeu modifiés : sept détours, rien d'autre. Extension : charge jusqu'à 8CFD8E40, bss jusqu'à 8CFE4E60.

## 4. Vérifié en jeu (Flycast, partie hors ligne)

Dégâts préparés par les 4 pièges de l'étage 8 (nombre 200), lus dans l'objet :

| Difficulté | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Règle 9 active | 200 | 400 | 600 | 1 200 |
| Règle 9 coupée | 200 | 600 | 1 000 | 2 800 |

PV perdus sous un vrai plafond de l'étage 3 (personnage de niveau 200 ; il ne perd qu'un cinquième des dégâts) :

| Difficulté | Normal | Very Hard | Ultimate |
|---|---:|---:|---:|
| Règle 9 active | 20 | 60 | 121 |
| Règle 9 coupée | 20 | 20 | 404 |

## 5. Vérifié hors du jeu seulement (qemu-sh4)

- Règle 7 : Megid créé entre 35 et 75 unités dans les quatre difficultés ; règle coupée ou en ligne : comme le Ver.2.
- Règle 8 : seuils exacts sur le Hildebear. Les trois autres tirages portent la même modification, contrôlée dans le manifeste.
- Pas de relevé Dolphin : les valeurs du GC sont lues dans le code et les tables.
