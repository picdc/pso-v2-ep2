# 423 — Règle 6 : invincibilité après un coup léger (phase 303)

_2026-12-22. Suite du doc 421 (§4). Code : `ext/regles303`. Tests : `tests/test_regles303.py`. Brouillon : `../scratch/p303/`._

## 1. Règle

Après un coup léger, un compteur rend le joueur intouchable (DC +0x5C8, posé en 8C1EEA7C ; GC +0x644, 801CB580). Durée en pas du jeu :

| Cas | DC d'origine | GC | Avec la règle 6 |
|---|---|---|---|
| Hors ligne, Normal à Very Hard | 60 | 60 | 60 |
| Hors ligne, Ultimate | **30** | 60 | **60** |
| Hors ligne, PNJ alliés (Normal, Hard, Very Hard, Ultimate) | 60, 60, 60, 30 | 120, 150, 180, 210 | 120, 150, 180, 210 |
| En ligne | 60, 60, 60, 30 | 60, 60, 30, 1 | comme le DC |
| Bataille | 30 | 30 | 30 |

Tables du GC (`PsoV3.dol`) : 804490B4 hors ligne, 804490C4 PNJ, 804490D4 en ligne, 804490E4 PNJ en ligne (mêmes valeurs que hors ligne).
Les durées restent en pas, sans conversion : c'est tout le jeu européen en 50 Hz qui est plus lent (doc 421 §3).

## 2. Écart au GC, voulu

- **En ligne, la durée du DC est gardée.** Le GC y est bien plus dur (30 en Very Hard, 1 en Ultimate). Le but est un jeu hors ligne
  proche du GC, sans changer le jeu à plusieurs.
- En ligne, les PNJ alliés gardent aussi la durée du DC.
- L'invincibilité après une chute ou un relevé n'est pas touchée : 60 sur DC, et 60 sur GC hors ligne.

## 3. Code

- `player_phase_minor_hit_enter` (8C1EEA7C) est recompilée de sa preuve et détournée. Une seule ligne change : la durée passe par
  `ext303_invincible`.
- PNJ : type 3 (+0x308 du joueur). En ligne : `is_sequence_online` (8C034CE4). Bataille : `is_battle_mode` (8C02B2A4).
- Couper la règle : `--regle-off 6`, ou 0 dans l'octet 8C2B7D46. Le jeu reprend alors les durées du DC.
- Mots du jeu modifiés : le détour en 8C1EEA7C seulement (3 mots). Extension : +352 octets (charge 345 408 → 345 760).

## 4. Vérifié en jeu

Banc Forêt 1 Ultimate, même départ que le doc 421, deux Booma. Règle 5 active dans les trois relevés, même image pour les deux DC.

| Relevé | Coups / pas | Écart moyen | Écart médian | Écart le plus court |
|---|---:|---:|---:|---:|
| GC (doc 421) | 8 / 900 | 104 | 102 | 67 |
| DC, règle 6 active | 15 / 1 500 | 98 | 93,5 | 63 |
| DC, règle 6 coupée | 24 / 1 500 | 59 | 45 | 40 |

- Le recul reste à 9,8 à 9,9 par coup, puis tombe à 0 en fin de relevé, après une centaine d'unités parcourues. La cause n'a pas été
  regardée ici (un obstacle, au doc 421).
- Un relevé par cas : l'ordre de grandeur est sûr, pas l'unité.
- Sous qemu-sh4, la fonction de l'extension rend la bonne durée dans tous les cas du §1 (joueur et PNJ, quatre difficultés, hors
  ligne, en ligne, bataille, règle coupée).

## 5. Reste

PNJ allié, en ligne et bataille : vus en phase 304 (doc 424). Liste : `docs/TODO-essais.md`.
