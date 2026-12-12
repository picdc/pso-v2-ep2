# 255 — Première zone de l'épisode II sur le DC (Z4, lot 1) (phase 152)

_2026-12-12. Spec : `specs/152-zone-ep2-1/`. Plan : `docs/00-plan.md` (Z4). Brouillon : `pso/scratch/p152/`.
Outil : `tools/dc/zone152.py`. Extension : `ext/zone152/`._

## En bref

- **Carte (mesuré).** `map_jungle04_00` du GC (zone GC 0x1A, « Montagne » de la Jungle), convertie par
  `tools/convert/cli.py map` (F7). 10 sections, ni `.tam` ni `t.rel`. Compilation directe estimée 819 040 octets.
- **Zone (mesuré sans émulateur).** Zone **0x12**, à la place de la copie du Temple de la phase 148. Mêmes
  15 tables déplacées (`tools/dc/relocate.py`), avec une 19e entrée propre : init, tables de création, paires de
  fichiers, tampon `d.rel` de **0xE0000** (917 504 octets, marge 98 464). Le reste est copié du Temple.
- **Placements (mesuré).** Jeu hors ligne `map_jungle04_00_00_off` du GC : 254 objets → 112 gardés ou remplacés,
  69 ennemis → 69 (5 types Ep2 remplacés par des ennemis Ep1 ou le Dolmolm), 29 événements gardés tels quels.
- **Sons (mesuré).** Banque de zone `/PSO/SE_JUNGLE.MLT` = `SE_DUEL02.MLT` + 6 sons GC du Dolmolm (11 025 Hz).
  Ils sont joués directement (ids 0x30044..0x30049), sans `remap_enemy_se_id`. Musique : `jungle.adx` du GC.
- **Budget (mesuré, modèle de docs/11).** Tas 3,11 Mo (marge 619 532 avec la réserve de l'extension).
  VRAM 2,03 Mo (marge 919 248). RAM son : fin à 0x1F08A0, **19 456 octets plus haut** que toute MLT du disque.
- **GDI** : `pso/scratch/p152/gdi/disc.gdi`, piste 3 sha1 `ab55a6e106c757a8334e797052ca96899c3c2c2f` (construit
  deux fois : mêmes sha1). Essai Flycast et console : l'utilisateur (§7).
- **Compatibilité (mesuré).** Sans `zone152.py`, les sorties d'avant sont identiques (§8).

## 1. Choix de la carte (T001)

Candidats : `jungle04`, `jungle06`, `jungle07` (cartes « libres » de la Jungle, hors quêtes en ligne).

- **mesuré** : seul `jungle04` a des placements hors ligne dans `gsl_set_object.gsl`, `gsl_set_enemy.gsl`,
  `gsl_set_event.gsl` (`map_jungle04_00_00_off{o,e}.dat`, `.evt`). `jungle06` et `jungle07` n'en ont aucun.
- **mesuré** : `jungle04` n'a ni `.tam` ni `t.rel`. 10 sections. Pas d'objet `TObjEnvSound` (aucun son d'ambiance
  à porter).
- **mesuré** : sa compilation directe (819 040 octets) tient sans réduction dans un tampon plus petit que celui
  du Temple (0x138000).

Ce que la zone GC charge (zone 0x1A, table GC `804991A8` et voisines) et ce que le DC fournit :

| GC | DC zone 0x12 |
|---|---|
| carte `map_jungle04_00{n,d,c,r}.rel`, `s.nj`, `s.njm`, `s.pvm`, `map_jungle04.pvm` | convertis, `/PSO/SCENE/MAP_JUNGLE04*` |
| GSL de la Jungle (objets, ennemis Ep2) | GSL du Temple `GSL_VERSUS02.GSL` (copie de la zone 0x11) |
| ennemis Ep2 (Gibbon, Merillia, Gee, Stelth, Gibbles) | ennemis Ep1 du Temple + Dolmolm (phase 145) |
| lumière : entrées 0x1A et 0x4A de `lightentry.bin` | mêmes entrées, recopiées (§2.3) |
| brouillard : entrée GC 27 | entrée du Temple (§2.4) |
| sons : jeu GC 12 | `SE_DUEL02.MLT` + Dolmolm (§4) |
| musique `jungle.adx` | copiée, `/PSO/JUNGLE.ADX` |

## 2. Zone 0x12 (T002)

### 2.1 Pourquoi 0x12

- La phase 148 a déjà tout le mécanisme : 15 tables à 19 entrées, bornes, `map_designate_ex` (étage 0x11 → zone
  0x12). `ext/zone152/zones.json` reprend `ext/zones148/zones.json` et ne change que l'entrée 18.
- Une zone 0x13 demanderait une 20e entrée partout pour rien : la copie du Temple de la phase 148 ne sert plus.
- Le conflit avec `ext/enemy145/core.json` (mots dans `enemy_create_tables`) est évité : `zone152` n'inclut pas
  ce manifeste. Il compile `dolmolm.cpp` lui-même et met le Dolmolm dans sa propre table de création.

### 2.2 Entrée 18 des tables

`tools/dc/relocate.py` accepte maintenant des mots `"&symbole"` dans une entrée (rétrocompatible : les
manifestes sans `words` donnent les mêmes octets).

| table | zone 0x12 |
|---|---|
| `area_table` | nom et libération du Temple ; init = `ext152_area_init` |
| `object_create_tables` | `ext152_object_create` : 46 entrées du Temple + 0x0002 `TObjAreaWarpForest` + 0x000E `TObjRoomId` |
| `enemy_create_tables` | `ext152_enemy_create` : 6 entrées du Temple + 0xDD `ext152_dolm_create` |
| `area_enemy_asset_lists` | `ext152_enemy_assets` : 9 paires du Temple + Dolmolm |
| `map_variations_normal` / `_ultimate` | `{ext152_map_pairs, 1}` : `{"map_jungle04", "map_jungle04_00"}` |
| `area_direct_compile_buffer_sizes` | 0xE0000 |
| les 8 autres | copie de la zone 0x11 |

**mesuré** : les tables recopiées à la main dans `zone152.cpp` sont relues contre l'image (mêmes octets que
`8C2F7630`, `8C2FA298`, `8C2FA8A4`). Sous `qemu-sh4`, les 6 fonctions de zone rendent pour 0..0x11 les mêmes
valeurs que l'image sans extension, et pour 0x12 : zone 0x12, tampon 0xE0000, paires de l'extension, butin permis.

### 2.3 Lumière

- **mesuré** : `lightentry.bin` du GC = 96 entrées de 0x44 octets, petit-boutiste comme le DC. L'ultime est
  à +0x30 (code GC `80133FF8`). Jungle04 = entrées 0x1A et 0x4A.
- `ext152_area_init` reprend `area_versus2_init` et appelle `lights_setup_from_params` sur ces entrées,
  avec la même règle que `area_apply_light_params` (ultime si `use_ultimate_maps` ou difficulté 3).
- Sans données GC (`ext/zone152/ext.json`, `light_dc.cpp`), c'est la lumière du Temple.

### 2.4 Brouillard

- **mesuré** : entrée GC 27 (table GC de `PsoV3.dol` à 0x490C00) : couleur `0x005F4F4F`, loin 1500, densité 0,01.
  Le format GC (0x40, gros-boutiste) n'a pas les mêmes champs que le DC.
- Choix : entrée du Temple (n° 47, loin 4000, noire). **supposé** : rendu plus clair et plus loin que sur le GC.

### 2.5 Fichiers ajoutés au disque

`/PSO/SCENE/MAP_JUNGLE04_00{N,D,C,R}.REL`, `MAP_JUNGLE04_00S.{NJ,NJM,PVM}`, `MAP_JUNGLE04.PVM`,
`/PSO/SE_JUNGLE.MLT`, `/PSO/JUNGLE.ADX`, `/PSO/ZONE145_DOLM.BML`, `/PSO/ZONE152_J.DAT`, 5 `.BIN` de quête.
Modifiés : `DP_ADDRESS.JPN` (extension), 5 `QTOFFTITLELIST_*.REL` (entrée `quest15`).

## 3. Placements (T003)

Étage 0x11 de la quête. Règles : indices, id et pointeurs remis à zéro ; paramètres GC propres aux ennemis à zéro.

**Objets** (254 → 112) :

| GC | nombre | DC |
|---|---:|---|
| 0x0000 TObjPlayerSet | 4 | gardés, + 4 copies de sorte 1 |
| 0x0003 TObjMapWarpForest | 1 | gardé (téléporteur interne, salle 2) |
| 0x0008 TObjEvtCollision | 44 | gardés (déclencheurs des événements) |
| 0x000A, 0x000B TOMineIcon | 6 + 3 | gardés |
| 0x000E TObjRoomId | 14 | gardés |
| 0x0084 TLazerFenceSw, 0x0096 TObjLazerFenceExtra | 2 + 2 | gardés |
| 0x0200, 0x0203, 0x02B0 (boîtes) | 19 + 8 + 4 | 0x0161 boîte des Ruines ; 1 retirée (pas de sol DC dessous, salle 6) |
| 0x0201 TObjWarpJung | 2 | 0x0002 vers l'étage 0 (salle 1 : sortie ; salle 9 : départ) |
| 0x0209 herbe, 0x0206..0x0208 rochers | 80 + 31 | retirés |
| 0x0228, 0x0210, 0x0167 (pièges) | 11 + 2 + 2 | retirés |
| 0x0202 porte, 0x0205 clé | 1 + 1 | retirés (la porte reste ouverte) |
| 0x0013, 0x0018, 0x0027, 0x008B, 0x0229 | 1, 5, 4, 6, 1 | retirés |

**Ennemis** (69, tous par vagues d'événements) :

| GC | nombre | DC |
|---|---:|---|
| 0xD7 Ul Gibbon (p6 0) | 26 | 0x63 Evil Shark |
| 0xD7 Zol Gibbon (p6 1) | 26 | 0x40 Hildebear |
| 0xD5 Merillia / Meriltas | 6 + 4 | 0xDD Dolmolm / Dolmdarl (p6 gardé) |
| 0xD9 Gee | 4 | 0x60 Grass Assassin (posés au sol : ils sont en l'air sur le GC) |
| 0xD4 Sinow Berill | 2 | 0x82 Sinow Beat |
| 0xD8 Gibbles | 1 | 0xA4 Chaos Bringer |

**Événements** : le `.evt` GC est gardé octet pour octet. **mesuré** : 29 événements, type 1, opcodes 1, 8, 0xA,
0xC seulement, tous dans la table DC `8C3255A0`.

**mesuré** (relu sur le GDI) : poses, boîtes et téléporteurs à 2 unités du sol au plus ; ennemis à 0,3 au plus.

## 4. Sons (T004)

- **mesuré** : la zone GC 0x1A charge le jeu de sons 12. Ses ennemis Ep2 sont remplacés ; les sons gardés sont
  ceux des ennemis Ep1 du Temple, donc la banque du Temple `SE_DUEL02.MLT` (banque 3 : 68 entrées).
- `cli.py se-add --set 16 --ids 0x4003AD00,0x4003A801,0x4003A802,0x4003B203,0x4003A804,0x4003B205 --pitch 0x7000` :
  banque 3 : 74 entrées, ids DC 0x30044..0x30049.
- `ext152_dolm_create` crée le Dolmolm (phase 145) puis remplace les cases 93 à 97 de sa vtable. Les nouvelles
  fonctions jouent `snd_play_se_at_pos` sur les ids ci-dessus. **mesuré** (décompilation) :
  `snd_play_se_at_pos` ne remappe pas l'id. Case 93 (pas) : AD00, ou B205 en phase 10 (recul). Case 94 (attaque) :
  B203, ou A804 en phase 11 (danse). 95 : A802. 96 : A801. 97 : rien (pas de son GC).
- **mesuré** : fin AICA 0x1F08A0 ; plus haute MLT du disque 0x1EBCA0 ; fin de la RAM son 0x200000.
  **supposé** : les 63 328 octets au-dessus sont libres. À vérifier à l'essai (sons coupés, musique abîmée).
  Repli : retirer des sons du Temple inutiles ici, ou descendre à 8 kHz.
- **Correction (phase 154, mesuré)** : 0x1EBEC0..0x1FFFC0 est pris par les anneaux de flux ADX. Cette MLT
  déborde de 18 912 octets (fin de la banque 5 écrasée par la musique, **supposé**). La phase 154 la remplace
  (`docs/dc/256-ennemis-ep2-2.md` §5).
- Musique : `jungle.adx` (ADX v3, stéréo, 32 000 Hz) copiée. **mesuré** : la musique de quête 12 n'est utilisée par
  aucune quête du disque. Son nom (mot `8C336874`) vise `ext152_bgm_name` (« jungle.adx »).
  **supposé** : le lecteur ADX du DC accepte 32 000 Hz.

## 5. Quête et image (T005)

- Quête hors ligne « Jungle of zone 0x12 » (entrée `quest15` du menu, mécanique de `tools/dc/zone144.py`).
  Étage 0 = ville + un téléporteur de zone (salle 10) vers l'étage 0x11. Étage 0x11 → zone 0x12, variante 0.
- Étage 0x11 : musique 12, butin de zone 10, sphère de sortie (rayon 40) au téléporteur GC de la salle 1,
  en (-470, -170, 55). Elle met R255 = 1 et ramène à la ville ; 1000 Meseta au comptoir.
- `python3 -I tools/dc/zone152.py build --cdi CDI --gc-files disc/extract/files --gdi DIR [--work DIR]`
  (2 min environ). `selftest --work DIR` : la partie code seule, sans disque GC.
- **mesuré** (sur le GDI relu) : `DP_ADDRESS.JPN` identique à celui de l'extension (58 mots posés) ; les 17
  fichiers ajoutés identiques ; 1 713 fichiers du CDI identiques ; script (47 instructions connues, 2
  `map_designate_ex`) ; `.dat` (5 blocs) ; menus ; secteurs, ISO, IP.BIN.
- GDI : `pso/scratch/p152/gdi/` (`SHA1SUMS`). Deux constructions : mêmes sha1.
  `disc.gdi 9d50b816…`, `track01.bin 12878ce7…`, `track02.raw aa64beff…`, `track03.bin ab55a6e1…`.

## 6. Budget (mesuré, modèle `tools/study/zone_model.py`)

| | valeur | budget (docs/11) | marge |
|---|---:|---:|---:|
| tas : carte 715 808 + tampon 917 536 + GSL Temple 1 244 842 + Dolmolm 229 112 | 3 107 298 | 3 726 830 (avec réserve) | 619 532 |
| pointe de chargement (carte + tampon + `d.rel` lu) | 2 249 408 | 3 726 830 | — |
| VRAM : carte 695 184 + GSL 1 263 792 + Dolmolm 73 792 | 2 032 768 | 2 952 016 | 919 248 |
| RAM son : fin de `SE_JUNGLE.MLT` | 0x1F08A0 | 0x200000 | 63 328 |

**supposé** : le modèle de docs/11 compte le tas des fichiers et du GSL, pas les objets créés.

## 7. Essai (T007, utilisateur)

1. Flycast (ou console) sur `pso/scratch/p152/gdi/disc.gdi`. Hors ligne, Quête → « Jungle of zone 0x12 ».
2. Prendre le téléporteur près de la porte des Telepipes (salle 10 de la ville). Attendu : la Montagne GC, musique
   de la Jungle, joueurs en salle 9.
3. Traverser : vagues d'Evil Shark, Hildebear, Grass Assassin, Sinow Beat, Dolmolm, Chaos Bringer. Ouvrir des
   boîtes. Écouter le Dolmolm (pas, attaque, danse, coup, mort).
4. Atteindre le téléporteur de la salle 1 : retour à la ville, 1000 Meseta au comptoir.
5. Refaire en Ultime (lumière 0x4A).

Si ça casse, un dump RAM aide. Adresses (mesurées, construction reproductible) :
`8C45C904` étage courant (0x11) ; `8C4F2450 + 0x11 × 12` = `quest_floor_maps[0x11]` (0x12, 0, …) ;
`8CF80000` `ext152_area_init` ; `8CF80154` `ext152_dolm_create` ; `8CF81CBC` lumière GC ;
`8CF82594` paires de fichiers ; `8CF8259C` / `8CF828AC` / `8CF8292C` tables de création ; `8C336874` = `8CF81EF7`
(« jungle.adx »). Le tas libre se lit comme en phase 148 (`docs/dc/253`).

## 8. Compatibilité

- `relocate.py` : `words` est une option ; sans elle, mêmes octets et même code généré.
- `../scratch/p150/verify.sh` : zone144, enemy145, weapon146, space147, zones148, GDI de base, GDI de
  démonstration refaits ; résultat dans `docs/journal.md`.
