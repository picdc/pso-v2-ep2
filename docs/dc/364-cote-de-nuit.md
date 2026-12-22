# 364 — Côte de nuit (variante 27) et q201 « Dream Messenger » dans l'image (phase 249)

_2026-12-22. Outil : `tools/dc/zone249.py` (reprend `image260.py`). Études : docs 359, 362 ; traduction : doc 363._

## 1. Ce qui est fait

| Élément | Source GC | DC |
|---|---|---|
| Carte | `map_jungle06_00` (rendu, collisions, radar ; ciel propre) | variante 27 de la zone 0x12, `EXTRA_MAPS` |
| Lumière | zone GC 0x22 (`lightentry.bin`) | `LIGHT_ZONES[27]` |
| Init de zone | — | celle de la Côte (`ext/zone167`, variante 5) : Gi Gue, bois |
| Nom (téléporteur, carte) | — | « Seaside at Night » (`ext/zone175`, `VAR_NAMES` 28) |
| Opcodes F8BD..F8C4 | — | `ext/quest248` (phase 248), lié dans l'image |
| Quête | q201 (events de newserv, copie locale) | `/PSO/EP2/EVENT201_J.DAT`, `/PSO/QUEST/EVENT201_{J,E,G,F,S}.BIN` |
| Menu de la guilde | — | après la dernière quête du Labo (rang 37), toujours visible |

Placements de q201 : chaîne des quêtes du Labo (`zone217.quest_dat`) :
- étage 0 (Labo) : 44 objets GC → 24 ; 19 PNJ. Le garçon (GC 0x09, salle 30) devient le `MaleChild` 0x09 du DC (même code
  qu'à l'épisode 1, doc 314a), parlant (talk 101, étiquette 200).
- étage 0x10 (étage GC 16, variante 27) : règles de l'étage 9 du jeu libre (la Côte). 212 objets GC → 216 ; 66 ennemis.
  - Clés `TOKeyCave01` 0xC0 (5) : gardées. Classe DC de la zone 0x12 ; modèle dans `GSL_VERSUS02`, base des jungles
    (comme les Fonds marins, phase 199). Le GC les crée aussi dans la zone 0x22 (`analysis/gc-tables-creation.tsv`).
  - `TObjNpcEnemy` 0x33 (2, parlants : talk 104 et 105) : **retirés**. Classe du GC seulement ; la table de création de
    la zone 0x12 du DC n'a aucun PNJ (seule la ville, zone 0, en a : `enemy_create_tables` 8C2FA308, lu dans `pso-ram.bin`).
- Le renvoi d'étage DC 0x10 → GC 15 (Gol Dragon des quêtes du Labo) ne vaut pas pour q201 : `gc_floor` est l'identité
  pendant son traitement.

Corrections partagées :
- `zone216.designated` connaît les opcodes de `NEW_OPS` (F8BC, F8BD..F8C4) et saute les blocs de données (`t.data`).
- `zone217.script` passe `t.data` à `quest216.check`.

## 2. Mémoire et place

- Extension : 8CF80000 + 307 136 octets chargés + bss 28 672 = 335 808 sur 523 264 (marge 187 456).
  `quest248.cpp` : 332 + 0 + 68 octets.
- Mots du jeu : les 16 mots de la table des opcodes 8C3243B0..8C3243EF (phase 248). Aucun autre.
- Disque : carte 2 316 986 octets (`MAP_JUNGLE06.PVM` 795 424, `_00N.REL` 860 992, `_00D.REL` 453 568, `_00C.REL` 142 336,
  `_00R.REL` 10 240, ciel 54 228, `.TAM` 198) ; q201 : `.dat` 22 864, `.bin` 42 472 par langue.
- Image : contrôle OK ; piste 3 sha1 `00fc3ff49b755356c04a72b66a08ade6e47e592a` (master a73262c).

## 3. Essais dans Flycast (2026-12-22, écran virtuel :93)

| Geste | Vu |
|---|---|
| Jeu libre, étage 9 forcé en variante 27 | carte de nuit chargée, éclairage sombre ; radar ; sans placements (ceux de la variante 5 ne valent pas) |
| Labo, guichet de la guilde | « Dream Messenger » après « 5-1:Test/VR Temple 1 » ; « Client: A father… », Yes / No |
| Quête acceptée | Labo rechargé ; scène du garçon : « No one believes my story… », « …get my gift from that purple man? » |
| Étage 16 demandé (comme `go_floor` : `area_dispatch` +0xC = 16, +0x18 = 27, 8C42D640 = 1) | Côte de nuit, variante 27, 130 objets (rochers, caisses, portes, barrières) ; carte et radar |

Pas vu : la quête jouée jusqu'au bout (le banc ne marche pas à pied ; les clés et les ennemis sont dans des salles plus
loin). Les deux PNJ 0x33 manquent : l'« homme violet » ne peut pas parler. **q201 ne peut donc pas être finie.**

## 4. Reste

_Phase 280 (doc 365) : les deux PNJ 0x33 sont créés. Le texte ci-dessous est l'état de la phase 249._

- **PNJ 0x33 de la Côte de nuit** : il faut une entrée PNJ dans la table de création de la zone 0x12 (`ext154_enemy_create`),
  avec la fabrique d'un PNJ de la ville et ses ressources (modèle chargé par la ville). À étudier : quel PNJ DC, quel
  modèle (le GC donne un param 9 au premier), le chargement hors de la ville. Phase à part.
- Le reste du doc 363 (opcodes sans effet, flottants) : à voir en jouant.
