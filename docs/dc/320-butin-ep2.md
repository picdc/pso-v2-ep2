# 320 — Butin de l'épisode 2 (phase 202)

Spec : `specs/202-butin-ep2/`. Outil : `tools/dc/items176.py` (`build_loot`). Code : `ext/items176/loot202.cpp` et
quatre fonctions recompilées (`ext/items176/core.json`). Tests : `tests/test_items176.py` (`test_butin_ep2`, deux).

## 1. Ce que fait le jeu DC (rappel, preuves dans decomp `tests/mwshc/units/TItemDrop.cpp`)
- `ITEMPT.AFS` (40 ItemPT de 0x940) et `ITEMRT.AFS` (40 tables de rares de 0x280). Entrée = section + difficulté × 10.
- `item_drop_item_pt_load` (8C219DE0) et `item_drop_rare_table_load` (8C219E60) lisent une entrée. La table d'init
  8C341DBC les appelle à la création de `TItemDrop` ; `item_drop_tables_reload` (8C219F28) au Pioneer 2 en ligne.
- Le constructeur de `TItemDrop` ouvre les deux AFS pour 0x28 entrées (`mov #40,r7` en 8C218EFA et 8C218F1E) : ce
  nombre dimensionne la table de partition ADXF.
- `item_drop_generate_enemy_item` (8C219B04) refuse rt > 51 ; il ne cherche un rare que si rt < 51.

## 2. Les tables GC
- `itempt.gsl` : 160 ItemPT. `ItemPT{n,h,v,u}0..9` (Ep1), `ItemPTl…` (Ep2), `ItemPTc…`/`ItemPTcl…` (défi).
  `itemrt.gsl` : 120 tables, mêmes noms. Format V3 (newserv) : comme V2, sauf la table des valeurs de bonus
  (u16 × 23 × 6 au lieu de u8 × 23 × 5).
- Ep1 et Ep2 du GC ont la même table de valeurs de bonus (40 sur 40). On garde donc celle du DC à son rang.
- Les autres tables changent : taux et genres par rt, mesetas, outils, techniques, étoiles d'unités, caisses.
- Les classes d'outils (id de fiche 0 à 27) sont les mêmes sur GC et DC (22, Hit Material, n'existe que sur DC).

## 3. Conversion (`build_loot`)
- Chaque entrée Ep2 part de l'entrée DC de même rang : même disposition, même pied REL. Les tables y sont
  recopiées depuis le GC (mots permutés pour les tables de u16). La table des valeurs de bonus reste celle du DC.
- Rares : chaque code GC devient un code DC. D'abord les objets repris par les phases 176 à 201, puis le même code
  s'il a le même nom anglais, sinon l'unique code DC de ce nom. Exceptions notées : VISK-235W, WALS-MK2, JUSTY-23ST
  (« ° » au lieu de « - » sur DC) et YASMINKOV 9000M (9200M sur DC, même arme, doc 17).
- Trois rares sans équivalent, retirés (case vide) : FATSIA (005601), Parasitic gene "Flow" (030E01),
  Christmas Present (031500). À reprendre quand ces objets seront portés. Christmas Present est revenu en phase 208, FATSIA en phase 210, Parasitic gene "Flow" en phase 211 : plus aucun rare retiré.
- AFS : 80 entrées, index en 0x800 octets (au lieu de 0x80000). Même taille de fichier qu'avant ; les 40 entrées DC
  identiques à l'octet.

## 4. Code
- `item_drop_item_pt_load`, `item_drop_rare_table_load` : entrée + `ext202_loot_offset()` (40 si
  `quest_floor_maps_active` ≥ 2, sinon 0). Le défi garde `ITEMCT.AFS`.
- `area_create_item_objects` (8C163B1C) : appelle `ext202_loot_check()` à chaque entrée de zone. Si le mode a changé
  (début de partie Ep2, quête Ep2, fin de quête), les deux tables sont relues. Pas de relecture au moment du lâcher :
  la lecture synchrone fait tourner les tâches du jeu (`loading_wait_frame`).
- `item_drop_generate_enemy_item` : rt admis jusqu'à 0x63, rares jusqu'à 0x63 (tables V2 de 0x64 cases).
- Mots : `mov #80,r7` pour les deux lecteurs (8C218EF8, 8C218F1C).
- Zone de butin par étage : celle de la phase 190 (`item_drop_resolve_area`), inchangée.

## 5. rt_index des ennemis
Indices GC (newserv `EnemyType`), posés dans les ennemis de master (17 fichiers, essais qemu mis à jour) :

| Ennemi | Avant | GC | Fichier |
|---|---|---|---|
| Merillia, Meriltas | 0x0D, 0x0E | 0x34, 0x35 | enemy154b/merillia.cpp |
| Gee | 0x1C | 0x36 | enemy154b/gee.cpp |
| Gi Gue | 0x0F | 0x37 | enemy167a/gigue.cpp |
| Mericarol, Merikle, Mericus | 0x10–0x12 | 0x38–0x3A | enemy167b/mericarol.cpp |
| Ul Gibbon, Zol Gibbon | 7, 8 | 0x3B, 0x3C | enemy154a/gibbon.cpp |
| Gibbles | 30 | 0x3D | enemy154a/gibbles.cpp |
| Sinow Berill, Spigell | 0x1A, 0x1B | 0x3E, 0x3F | enemy154b/berill.cpp |
| Dolmolm, Dolmdarl | 10, 11 | 0x40, 0x41 | enemy145/dolmolm.cpp |
| Recobox, Recon | 4, 3 | 0x43, 0x44 | enemy184b/recobox.cpp |
| Delbiter | 0x24 | 0x48 | enemy184a/delbiter.cpp |
| Barba Ray | 45 | 0x49 | enemy173/barba.cpp |
| Gol Dragon | 44 | 0x4C | enemy174/goldragon.cpp |
| Gal Gryphon | 44 | 0x4D | enemy168/gryphon.cpp |
| Olga Flow (contrôleur, type 0xCA) | 44 | 0x4F | enemy193b/olga2.cpp (phase 194 de Lieux) |
| Ill Gill | 30 | 0x52 | enemy184d/illgill.cpp |
| Del Lily | 13 | 0x53 | enemy184d/lily.cpp |
| Epsilon | 0x1C | 0x54 | enemy184c/epsilon.cpp |

- Olga Flow : la phase 202 avait posé 0x4E, à tort. Dans l'ItemPTl du GC, 0x4E a un taux de 0 ; 0x4F a un taux de 100 et
  porte le seul rare de l'ItemRT. Lieux a mis 0x4F (phase 194). Ses formes 1 et 2 n'ont pas de ligne propre.
- Boss de l'épisode 2 : leur classe d'objet (`enemy_item_kind`) vaut 255 sur GC. Hors rare, le tirage choisit entre Meseta,
  outil et cette classe ; avec 255, rien ne tombe. Le GC fait pareil (newserv, `on_monster_item_drop` : classe hors 0 à 5,
  résultat vide). Un boss Ep2 ne lâche donc rien une fois sur trois hors rare, comme sur GC. Pas de correction.
- Les ennemis de l'épisode 1 réutilisés en zone Ep2 gardent leur indice, comme sur GC.
- Pig Ray, Ul Ray (écrevisses de Barba Ray) n'ont pas de butin aujourd'hui : non touchés.
- **Pas d'ennemi Ep2 en partie Ep1.** Les tables DC Ep1 ont un taux nul après 0x32 : un ennemi Ep2 n'y lâcherait
  rien. Mais ces ennemis n'existent qu'en zone ≥ 0x12, atteinte seulement par `map_designate_ex` (mode 2, phase
  148) ou le jeu libre Ep2 (mode 3, phase 190). Les cinq quêtes de l'image (zone154, 167, 175, 182, 184) désignent
  toutes des zones ≥ 0x12.
- Les ennemis de Lieux restent en un fichier chacun ; une table centrale demanderait de toucher le code de création
  de chacun. Ce tableau sert de liste unique.

## 6. Pour newserv
Les tables Ep2 sont celles du GC, rangées par rt GC et zone GC (1 à 10). Un serveur qui tire le butin lui-même peut
lire les fichiers GC tels quels, avec les rt GC qu'envoient maintenant les clients (6x60).

## 7. Vérifications
Voir `docs/journal.md` (phase 202) et `docs/TODO-essais.md`.
