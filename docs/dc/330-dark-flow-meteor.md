# 330 — DARK FLOW et DARK METEOR (phase 212)

_2026-12-21. Spec : `specs/212-dark-flow-meteor/`. Suite de [329](329-flow.md)._

## 1. Armes

| Arme | GC | Genre | DC | Id | Modèle / texture | Requis (GC) |
|---|---|---|---|---|---|---|
| DARK FLOW | 009D00 (modèle 179) | épée | 000212 | 0x336 | 0x129 / 0x130 | ATP 971, hunter |
| DARK METEOR | 009E00 (modèle 197) | Shot | 000908 | 0x337 | 0x12A / 0x131 | ATA 190, ranger |

- Dans `LATE_WEAPONS`, après FATSIA ; les ids passent après celui de la Flow (`LATE_BEFORE_FLOW`) pour garder les ids d'avant.
- Table de `items176.cpp` : 57 armes ; la boutique tire toujours les 54 premières.
- Le butin d'Olga Flow (0x4F, Lieux) donne ces armes par le code GC : la table de correspondance les connaît maintenant.

## 2. Combinaisons
- Les dix lignes Flow écartées en phase 211 sont rétablies : 165 lignes, `COMBI_LATER` vide.
  Sword, Gigush, Breaker, Claymore, Calibur → DARK FLOW (grind 46 / 32 / 18 / 16 / 10, niveau 100 à 140) ;
  Shot, Spread, Cannon, Launcher, Arms → DARK METEOR (grind 20 / 20 / 15 / 15 / 10, niveau 100 à 140).

## 3. Essais (image de la chaîne complète, `zone197.py`)

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_combinaisons`, `test_table`) | Sword +50 + Flow ; les trois armes tardives trouvées, (2, 19) non | permis ; oui |
| Flycast, HUmar ATP 1000 | Flow sur Sword +46 | DARK FLOW, équipée, modèle vu |
| Flycast, RAmar | Flow sur Shot +20, ATA de base 166 (193 avec le Shot) | grisé |
| Flycast, RAmar ATA plus haute | Flow sur Shot +20 | DARK METEOR, équipée, modèle vu |

- L'ATA exigée (190) semble comparée sans l'arme qu'on remplace : 166 < 190, d'où le grisé. Non vérifié dans le code.

Pas vu : ces armes au butin d'Olga Flow, en combat.

## 4. Contrôles
Image `zone197.py` (master c3fc327, chaîne complète) : « contrôle : OK », piste 3 sha1
`ea7bba3d541e78b833d78d77df15799db667c835`. Extension : 203 744 octets libres. ItemPMT : 30 592 octets sur 38 912.

Correction : les images des phases 208 à 211 étaient faites par `zone193.py`, sans les phases 194 à 197. Leurs marges
(206 xxx) ne valent que pour cette chaîne courte ; la chaîne complète en a 203 744 ici.
