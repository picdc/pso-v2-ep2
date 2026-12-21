# 315a — Progression de l'épisode 2 : étude (phase 195)

_2026-12-21. Étude seule, aucun code. Base : phase 190 (`docs/dc/310-choix-episode.md`), Labo de la phase 194
(`docs/dc/314-labo.md`). Brouillon : `pso/scratch/p195/etude/` (scripts de lecture, désassemblages, hors dépôt)._

Légende : **lu** = lu dans le code (C décompilé GC, preuve DC) ou sur le disque ; **supposé** = déduit, non essayé.

## En bref

- **GC (lu).** Le téléporteur principal de l'épisode 2 lit trois paires de drapeaux, par difficulté :
  Vaisseau 0x4C / 0x4D, Centre de contrôle 0x4F / 0x50, Fonds marins 0x52 / 0x53. Le premier de chaque paire est posé
  par la mort du boss (Barba Ray, Gol Dragon, Gal Gryphon). Le second par le script du Labo hors ligne, après le compte
  rendu. Seul hors ligne lit le second ; en ligne et en multijoueur, le premier.
- **Zones fermées : absentes** de la liste, pas grisées. **Par difficulté** : un boss vaincu en Normal n'ouvre rien en Hard.
- **DC (lu).** Les numéros 0x42 à 0x63 ne servent nulle part dans la Ver.2 : ni code, ni script de zone, ni quête du
  disque, ni quête DC de newserv. Seul 0x41 est pris (code DC). **On garde donc les numéros du GC.** Nos boss posent déjà
  0x4C, 0x4F, 0x52, 0x56 et 0x57.
- **Branchement.** `ext190_warps_unlock` (`ext/zone190/zone190.cpp`) : remplacer `READY` (0x1FF) par un masque calculé
  d'après ces drapeaux. Filtre facultatif par type de téléporteur (param5, +0x8C) dans `ext190_open_prompt`.

## 1. Conditions du GC (question 1)

### 1.1 La liste du téléporteur principal

Fonctions GC (pseudo-C `build/decomp/8018xxxx.c`, lu) :

| Adresse | Nom | Rôle |
|---|---|---|
| 80186978 | `TObjCityMainWarp_ctor` | type = param5 borné à 0..2 (+0x150) |
| 80186620 | `dc_TObjCityMainWarp_open_prompt` | hors quête : 80186D6C(type) ; en quête : liste = bits visités. Une ligne par bit posé, 17 bits |
| 80186D6C | `dc_main_warp_unlock_from_story_flags` | liste = bits visités, puis selon l'épisode (`DAT_805d22a0`, 8001E640) |
| 80186CB8 | type 0 « NORMAL » | bit 0 ; drapeaux Vaisseau, CCA, Fonds marins |
| 80186C0C | type 1 « VR » | bit 0 ; drapeau Vaisseau ; efface les bits 4..10 et 15..16 |
| 80186B40 | type 2 « CTRL CENTER » | drapeaux CCA, Fonds marins ; efface les bits 0..3 et 15..16 |
| 80186A78 | `dc_mainwarp_unlock(étage)` | bit « visité » à l'arrivée. Ep2 : **sauf** étages 5..9 et 0xC..0xF |
| 80186F00 | étage → bit | table 80444724 (18 + 18 mots) : bit = étage − 1, pour les deux épisodes |

Après le type, les bits 11..14 (étages 0xC..0xF, les boss) sont toujours effacés. Les bits visités (`DAT_805d1d90`)
sont remis à zéro au début de partie (801A33DC, 801A46C8…) : en mémoire, non sauvés (supposé : aucune copie vue).

Choix du drapeau (`dc_is_online_game` et 80019708, lu) : hors ligne à un joueur, le drapeau impair ; en ligne ou en
multijoueur hors ligne (80019708 non nul, supposé = mode multi), le pair. Même règle qu'en Ep1 (0x18 / 0x17…).

### 1.2 Table des conditions (étages GC, bit = étage − 1)

| Étage | Zone | Type | Ouverte si (solo hors ligne) | Ouverte si (en ligne / multi) |
|---:|---|---|---|---|
| 1 | VR Temple Alpha | VR, NORMAL | toujours | toujours |
| 2 | VR Temple Beta | VR, NORMAL | visitée dans la partie | idem |
| 3 | VR Spaceship Alpha | VR, NORMAL | 0x4D | 0x4C |
| 4 | VR Spaceship Beta | VR, NORMAL | visitée dans la partie | idem |
| 5 | Central Control Area | CCA, NORMAL | 0x50 | 0x4F |
| 6..9 | Jungle Nord, Est, Montagne, Côte | — | **jamais listées** : à pied depuis le Centre | idem |
| 10 | Seabed Upper | CCA, NORMAL | 0x53 | 0x52 |
| 11 | Seabed Lower | CCA, NORMAL | visitée dans la partie | idem |
| 0xC..0xF | boss | — | jamais listés | idem |

### 1.3 Qui pose quoi (lu)

| Drapeau | Posé par | Adresse GC | Sens |
|---|---|---|---|
| 0x46..0x48 | `TOKeyJungleMain` (quête seulement, fait newserv `Map.cc`) | — | trois clés du Centre |
| 0x49, 0x4A | script du Labo (`map_labo_off`) | — | 0x4A : explication de l'examen (PNJ 1051) |
| 0x4B | init de zone, zone 0x14 | 80140FD4 | Temple Beta atteint |
| **0x4C** | mort de Barba Ray (`TBoss7`, état 5) | 802E7F28 | Barba Ray vaincu |
| **0x4D** | Labo, PNJ 1051, « So, you defeated the Barba Ray! » | script | compte rendu → Vaisseau |
| 0x4E | init de zone, zone 0x16 | 80140F00 | Spaceship Beta atteint |
| **0x4F** | mort de Gol Dragon (`TBoss8Dragon`, état 5) | 802F5C10 | Gol Dragon vaincu |
| 0x5C | Labo, Chef (1050), « Congratulations! », si 0x4F | script | compte rendu au Chef |
| **0x50** | Labo, PNJ 1055, « We finally meet », si 0x5C | script | → Centre de contrôle |
| 0x51 | init de zone, zone 0x17 (JUNGLE01 = CCA) | 80299424 | Centre atteint |
| **0x52** | mort de Gal Gryphon (état 5) | 80062C18 | Gal Gryphon vaincu |
| 0x5D | Labo, Chef, si 0x52 | script | compte rendu au Chef |
| **0x53** | Labo, PNJ 1055, « facility on the seabed », si 0x5D | script | → Fonds marins |
| 0x54, 0x55 | init de zone, zones 0x1C, 0x1D | 80299510 | Seabed Upper, Lower atteints |
| 0x56 | Olga Flow, début du combat (`proto1.adx`) | 802B00C4 | Olga rencontré |
| **0x57** | Olga Flow, fin | 802AFAD4 | Olga vaincu |
| 0x5B | Labo, Chef, premier entretien | script | lu pour le point de départ (801BC8C0) |

Zones GC : table {nom, init, libération} en 804CC288 (0x12 LABO, 0x13 RUINS01 = Temple Alpha… 0x17 JUNGLE01 = CCA,
0x1C/0x1D SEABED, 0x1E..0x21 BOSS05..08). Script du Labo : `map_labo_off_e.bin` dans `gsl_labo.gsl`, désassemblé par
newserv (`disassemble-quest-script --gc`) ; `map_labo_on` a les mêmes poses. Aucun autre code GC ne pose 0x4D, 0x50, 0x53.

### 1.4 Ordre complet (solo hors ligne)

1. Labo : Chef (0x5B), PNJ 1051 (0x4A). Temple Alpha est ouvert.
2. Temple Alpha → Beta (0x4B) → Barba Ray (0x4C). Compte rendu au PNJ 1051 → 0x4D : **Vaisseau**.
3. Spaceship Alpha → Beta (0x4E) → Gol Dragon (0x4F). Chef (0x5C), puis PNJ 1055 → 0x50 : **Centre de contrôle**.
4. Centre (0x51) → Jungles, Montagne, Côte à pied → Gal Gryphon (0x52). Chef (0x5D), puis 1055 → 0x53 : **Fonds marins**.
5. Seabed Upper (0x54), Lower (0x55) → Olga Flow (0x56, 0x57). Fin.

En ligne et en multi, l'étape « compte rendu » saute : le boss ouvre seul.

**Accès aux boss.** Aucun drapeau de quête ne garde les téléporteurs de boss dans le code lu. Non vérifié : la condition
propre au téléporteur de boss du Centre (Gal Gryphon) et à la porte 0x204 du Centre.

## 2. Présentation et difficulté (question 2)

- **Absentes.** `open_prompt` (80186620) ne crée qu'une ligne par bit posé ; aucun grisé. Sans bit, pas de fenêtre.
- **Par difficulté.** `dc_quest_flag_get` (801F4A34) lit `DAT_80513818[difficulté courante]`, 4 × 0x80 octets, comme le DC.
  Barba Ray vaincu en Normal n'ouvre pas le Vaisseau en Hard.
- **Difficulté suivante** (8013321C, lu) : Hard si (Normal, 0x35 **ou** 0x57) ; Very Hard si (Hard, 0x37 ou 0x57) ;
  Ultime si (Very Hard, 0x37 ou 0x57). Olga Flow ouvre donc la difficulté suivante, comme Dark Falz.
  Le DC (`TAdDifficultySelect`, 8C0EC750, preuve `TAdDifficultySelect.cpp`) ne lit que 0x35 et 0x37.

## 3. Côté DC (question 3)

### 3.1 Stockage (lu, preuve `decomp/tests/mwshc/units/quest.cpp` ; détail : `docs/dc/257-progression-1.md` §1)

| Quoi | Adresse | Détail |
|---|---|---|
| `quest_flags` | 8C4EC1E0 | u8[4][0x80] : **1 024 drapeaux par difficulté** ; drapeau n = bit 7 − (n+1)%8 de l'octet (n+1)/8 |
| `difficulty` | 8C480EC0 | indice lu par les fonctions sans difficulté |
| sauvegarde | `char_file_part2` + 0x44 | 0x200 octets, fiche du personnage (VMU) ; chargement 8C177AF8, sauvegarde 8C177E6C (hors ligne) |
| lecture | 8C177D48 `quest_flag_get`, 8C177DDC `…_for_difficulty` | −1 hors bornes |
| écriture | 8C177B24 `quest_flag_set_or_send` (en ligne : 6x75), 8C177B58, 8C177C24, effacement 8C177CB0 | |

Même format que le GC (`DAT_80513818`). Un bit posé par l'extension tient dans la fiche d'origine : format inchangé.

### 3.2 Téléporteur principal DC (lu, preuves `TObjCityMainWarp.cpp`, `unit_8C1BE36C.cpp`)

- `open_prompt` (8C1BE564) : hors quête, `main_warp_unlock_from_story_flags` (8C1BE398), puis une ligne par bit 0..9 de
  `main_warp_unlocked` (8C4F3660). Pas de type : le DC n'a pas le param5 du GC.
- 8C1BE398 : bit 0 ; 0x18/0x21/0x30 hors ligne (0x17/0x20/0x2A en ligne) → bits 2, 5, 7.
- `mainwarp_unlock` (8C1BE444) reçoit la **zone** (`get_current_map_area`) à chaque arrivée. En jeu libre Ep2, la zone
  vaut 0x12 : bit 17, hors liste, sans effet. Le DC ne garde donc aucun « visité » pour l'Ep2.
- Phase 190 : les mots 8C1BE364, 8C1BE6C8 et 8C0E84A4 (appels de 8C1BE398) visent `ext190_warps_unlock`. En Ep2 libre, elle
  pose `READY` = 0x1FF (étages 1 à 9). Le mot 8C280B34 (slot `open_prompt`) vise `ext190_open_prompt`, qui prête les noms Ep2.

### 3.3 Où brancher

1. **Masque** : dans `ext190_warps_unlock`, branche `free_ep2()`, remplacer `READY` par `ext195_mask()` (§4.2).
   Les trois appels passent déjà par là ; rien à ajouter dans le jeu.
2. **Type (facultatif)** : `ext190_open_prompt(w)` a l'objet. Le param5 du placement est à **+0x8C** dans la famille
   `TObjAreaWarp` (preuve `TObjAreaWarpEnding.cpp` : +0x88 param4, +0x8C param5, +0x90 plaque). Le Labo de la phase 194
   garde les deux téléporteurs 0x43 du GC (p5 = 1 VR, 2 CCA). Garder le type dans une variable statique avant l'appel
   d'origine, puis masquer : VR → bits 0..3, CCA → bits 4..9, autre → tout.
3. **« Atteint »** : `ext190_area_init` (zone 0x12, `current_floor` connu) peut poser 0x4B (étage 2), 0x4E (étage 4),
   0x51 (étage 5) à l'arrivée, comme les init de zone du GC.
4. **Difficulté** (facultatif) : dans 8C0EC750, les trois lectures de 0x35/0x37 passent par un mot de réserve vers 8C177DDC.
   Une enveloppe qui rend aussi 0x57 de la même difficulté imite le GC.
5. **Olga** : la Côte mène à l'arène 0xD sans condition (phase 193). Garde proposée : dans `TObjAreaWarp_do_warp`
   (8C0895A4, déjà nommé garde-fou en `docs/18-choix-episode.md`), destination 0xD sans 0x52 → retour au Centre (étage 5),
   comme le téléporteur GC de la Côte.

## 4. Drapeaux (questions 4 et 5)

### 4.1 Les numéros 0x42..0x63 sont libres sur DC (lu)

| Source | Drapeaux employés | Dans 0x42..0x63 ? |
|---|---|---|
| Code DC (`decomp/build/src`, constantes) | 0x14..0x37, 0x41, 0x64..0x94 | non (0x41 : `city_apply_story_reset_once`) |
| Liste hors ligne `QTOFFTITLELIST_E.REL` (+0x1D0/+0x1D2) | 0x64..0x95 (24 paires) | non |
| Scripts de zone DC (`map_*_[efgjs]*.bin` des 15 `GSL_*.GSL`, 110 fichiers) | voir ligne suivante | non |
| Quêtes hors ligne du disque DC (21 `QUEST*_E.BIN`) | 0x07, 0x0B..0x30, 0x65..0xFD (avec les scripts) | non |
| Quêtes DC de newserv (204 `.bin`, toutes catégories) | 0x00, 0x0B..0x30, 0x65..0x95, 0xC9..0xFD, 0x104..0x10E, 0x17D..0x188, 0x1F5..0x211 | non |
| Serveur newserv (code) | réécritures facultatives 0x17/0x20/0x2A (V1/V2) ; butin d'Olga si 0x57 **et** zone 0x1F | non pour le DC (zone ≤ 0x12) |
| Extension (`ext/`) | 0x4C, 0x4F, 0x52, 0x56, 0x57 (boss Ep2) ; lecture de 0x0B (phase 194) ; liste de 155 : 0x14..0x37 | seulement les nôtres |

Méthode : désassemblage par newserv (`--dc-v2`, binaire local `scratch/p160`), opcodes 0x13..0x17 (`gset`, `gclear`, `grev`,
`glet`, `gget`), seuls à viser un drapeau de quête sur V2. Les zones GC 0x191..0x1D6 sont libres aussi.

### 4.2 Proposition : garder les numéros du GC

Pas de conflit : la Ver.2 n'emploie aucun de ces bits ; un jeu d'origine qui lit la fiche les garde sans les lire.

| Bit (étage) | Zone (notre table) | Ouvert si | Remarque |
|---|---|---|---|
| 0 (1) | Temple Alpha | toujours | comme le GC |
| 1 (2) | Temple Beta | 0x4B | GC : visité ; ici sauvé (posé à l'arrivée, §3.3) |
| 2 (3) | Spaceship Alpha | 0x4C ou 0x4D | pas de compte rendu sans les PNJ du Labo |
| 3 (4) | Spaceship Beta | 0x4E | visité, sauvé |
| 4 (5) | Centre de contrôle | 0x4F ou 0x50 | |
| 5..8 (6..9) | Jungles, Montagne, Côte | 0x4F ou 0x50 | GC : à pied ; nos cartes du Centre n'y mènent pas (phase 190) |
| 9 (10) | Fonds marins (absents) | 0x52 ou 0x53 | pour plus tard |
| — | arène d'Olga (0xD) | 0x52 | garde de la Côte, §3.3 point 5 |

Lire « boss **ou** compte rendu » : le DC n'a pas les dialogues du Labo (phase 194 : PNJ sans script). Si on les porte un
jour, 0x4D/0x50/0x53 viendront d'eux sans rien changer ici.

### 4.3 Ce que nos boss posent déjà (lu)

| Boss | Fichier | Pose | GC | À ajouter |
|---|---|---|---|---|
| Barba Ray | `ext/enemy173/barba.cpp` l. 1812 (état 5) | 0x4C | 0x4C | rien |
| Gol Dragon | `ext/enemy174/goldragon.cpp` l. 1870 (état 5) | 0x4F | 0x4F | rien |
| Gal Gryphon | `ext/enemy168/gryphon.cpp` l. 1122 (état 5) | 0x52 | 0x52 | rien |
| Olga Flow | `ext/enemy193/plot193.cpp` l. 288, 346 | 0x56, 0x57 | 0x56, 0x57 | lecture de 0x57 au choix de difficulté |
| zone190 | `ext/zone190/zone190.cpp` | rien | 0x4B, 0x4E, 0x51 (init de zone) | 0x4B, 0x4E, 0x51 à l'arrivée ; masque |

## 5. Doutes

- 80019708 = mode multijoueur hors ligne : supposé (lit `DAT_805cf6b8`). Sans effet sur le DC (un joueur).
- Bits « visités » du GC : jamais vus sauvés ; la proposition les remplace par 0x4B/0x4E, sauvés. Petite différence voulue.
- Condition du téléporteur de Gal Gryphon et de la porte 0x204 au Centre, côté GC : non lue.
- 8C1AA108 `city_apply_story_reset_once` (DC) tourne aussi à l'entrée du Labo (zone 0) : sans lien avec l'Ep2, déjà vrai
  aujourd'hui ; à garder en tête.
- newserv lu : le dépôt de `scratch/p181` (fork local possible). Quêtes du disque DC : version anglaise seule (les scripts
  de zone : toutes les langues).
