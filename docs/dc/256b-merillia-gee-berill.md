# 256b — Merillia, Gee et Sinow Berill sur le DC (phase 154, lot B)

> **Intégration (phase 154, `docs/dc/256-ennemis-ep2-2.md`).** Les deux lots sont liés dans la zone 0x12 par
> `tools/dc/zone154.py`. Les § RAM son et démo ci-dessous sont **dépassés** : au-dessus de 0x1EBEC0, la RAM son
> n'est pas libre (anneaux de flux ADX, mesuré) ; la démo du lot finissait dessus. Voir 256 §5.


_2026-12-12. Lot B de la phase 154 : vrais ennemis Ep2 dans la Montagne (zone 0x12 de la phase 152).
Outil : `tools/dc/enemy154b.py`. Extension : `ext/enemy154b/`. Brouillon : `pso/scratch/p154/b/`._

## En bref

- **Trois classes**, réécrites en C++ DC d'après le comportement lu dans `PsoV3.dol`. Aucun code GC n'est copié.
  - 0xD5 **Merillia / Meriltas** (`merillia.cpp`), 10 dans la Montagne. Variante : `param6` (0 ou 1).
  - 0xD9 **Gee** (`gee.cpp`), 4 dans la Montagne, en l'air.
  - 0xD4 **Sinow Berill / Sinow Spigell** (`berill.cpp`), 2 dans la Montagne. Variante : `param6 > 0` = Spigell.
- **Essais (mesuré)** sous qemu-sh4 : Merillia 40/40, Gee 30/30, Berill 36/36. Liaison seule : OK (193 symboles).
- **Code (mesuré)** : 47 968 octets chargés + 1 664 de bss pour les trois classes (`ext.json`).
- **Démo (mesuré sans émulateur)** : quête hors ligne `zone154b` (« Real Ep.II foes (B) »), zone 0x12. Les 16
  ennemis GC du lot sont gardés avec leurs paramètres GC (D4×2, D5×10, D9×4). Les autres restent ceux de la phase 152.
- **GDI** : `pso/scratch/p154/b/gdi/disc.gdi`, piste 3 sha1 `8f6b1cbafc02e2d680c0abd0fb08cbc260b3dd3e`
  (construit deux fois : mêmes sha1, même journal).
- **Supposé, à vérifier en jeu** : tout ce qui touche au rendu, aux collisions et aux fonctions DC non prouvées
  (§6). Ni Flycast ni Dolphin n'ont été lancés.

## 1. Fichiers

| Fichier | Rôle |
|---|---|
| `ext/enemy154b/include/enemy154b.h` | types communs, ids de sons, indices BP du lot |
| `merillia.cpp`, `gee.cpp`, `berill.cpp` (+ `include/*.h`) | les trois classes |
| `bp154b.cpp` | paramètres de combat (BP) par classe et difficulté |
| `bp_dc.cpp` | `ext154b_bp_table = 0` : repli sur le BP du DC (mêmes indices) |
| `zone154b.cpp` | tables de création et de fichiers de la démo (zone 0x12) |
| `core.json` | les trois classes + BP, sans branchement : à inclure |
| `ext.json` | `core.json` + `bp_dc.cpp` : liaison seule, pour la taille |
| `demo.json` | `core.json` + `zone154b.cpp` : utilisé par l'outil |
| `selftest_*.cpp` | essais qemu-sh4 de chaque classe |
| `tools/dc/enemy154b.py` | conversion à la construction, essais, démo, GDI |

Chaque source porte des lignes lues par l'outil :
- `// @bml154b <BML GC> <BML DC>` ;
- `// @se154b <ids GC>` ;
- `// @cases N` dans le selftest.

## 2. Classes

### 2.1 Merillia / Meriltas (0xD5)

- **Parent** : `TObjEnePackBase` (DC 8C0E3A94), comme sur GC et comme le Dolmolm (phase 145).
- **Vtable** : copie de celle de PackBase (8C272D20, 2 + 99 mots) au premier chargement.
  - Slots propres : 0, 1, 2, 13 (nom), 66..68 (IA), 89 (sortie de terre), 92 (effet de mort), 94..97 (sons).
  - GC → DC : 56..58 → 66..68 ; 81..90 → phases 0..9 ; 92..97 → 92..97 ; 99 → 98. Champs : DC = GC + 0x1C.
- **Objet** : 0x400 octets (PackBase 0x3C4 + fondu additif + champs propres).
- **Phases** : 0 sortie de terre, 1..9 de la base, 4 fuite, 10 spores, 11 s'enfouit, 12 enfouie (guette), 13
  apparition en fondu.
- **Spores** : objet propre dérivé de `TTecTargetPointBase`, comme `TTecKafun` GC. Zone de rayon 20 à la bouche.
  Coup `{0, puissance}`, puis poison `{15, puissance}`.
- **Écarts au GC** :
  - pas d'éclaboussures d'eau, pas de modèle bas ;
  - `FUN_802D6974` et le slot GC 80 non repris (rendu GC seul) ;
  - son des spores GC 0x4002A50A non repris (hors jeu 12) ;
  - son 0x3B205 (début de fuite) remplacé par +1 (0x3B201), faute de place ;
  - avec `bp_dc.cpp` (BP du DC), les valeurs de fuite et de spores manquent : pas de fuite, pas de spores. La
    démo utilise le BP GC et a les deux.

### 2.2 Gee (0xD9)

- **Parent** : `TObjEneDD_ST` (DC 8C05C01C), comme sur GC. La Canadine DC est un frère prouvé (mêmes champs
  jusqu'à +0x430, mêmes phases de vol).
- **Vtable** : copie de celle de la Canadine (8C270A44, 2 + 123 mots). Slots propres : 0, 1, 2, 13, 37, 69..71,
  93..95, 107, 109..122. GC → DC : 85..115 → 93..122 (+8), 26 → 37, 59..61 → 69..71. Champs : DC = GC + 0x1C.
- **Objet** : 0x4AC octets. **Aiguille** : 0x12C octets, sur `TObjColli` DC.
- **Phases** : toutes celles du GC (0..15, 17, 18). Tir d'aiguilles (7), mêlée avec dard et lenteur 25 % (8),
  ronde (9), recul (13), mort `TBreakUpMdl` (14).
- **Variantes** : `param1` 0 = mêlée, sinon tir ; `param2` apparition basse ou haute ; `param3 + 1` vitesse de
  descente ; `param4 + 6` vitesse des aiguilles.
- **Vol** : `pos` reste au sol. L'altitude est `center_height`, qui rejoint `pos.y + 15..45` au pas de 0,5. Un
  Gee posé en l'air retombe donc en douceur à sa hauteur de vol.
- **Écarts au GC** :
  - code meneur / membre non porté (pas de fabrique de groupe sur GC : code mort) ;
  - capture de nœuds et rendu GC seul (`FUN_80229dfc`) omis ;
  - boîte de l'aiguille : drapeaux DC 0x10003 (ceux de la roquette du Garanz) au lieu de GC 0x40007 ; joueurs 0..3
    seulement ;
  - le second `advance_motion` avant le tir n'est pas repris (la motion avancerait deux fois) ;
  - sons en boucle 0x3A914 (charge) et 0x3BC16 (descente) omis.

### 2.3 Sinow Berill / Sinow Spigell (0xD4)

- **Parent** : `TObjEneDD_ST`. Le Sinow Beat DC (`TObjEneMe3Shinowa`) n'est pas une base possible : ses champs et
  ses phases diffèrent. Il sert de forme (même base, mêmes slots 110..117 et 122..123).
- **Vtable** : copie de celle du Sinow Beat (8C272A00, 2 + 124 mots), puis slots propres (ceux que le Sinow Beat
  redéfinit, plus 13, 25, 101, 102). Champs : DC = GC + 0x1C.
- **Objet** : 0x468 octets.
- **Phases** : les 19 du GC (sortie du sol, chasse invisible, plafond, chute, bond et coupe, épée, saut arrière,
  soutien Resta / Shifta / Deband, téléportation, Gi Foie / Ra Foie, furtivité…).
- **Invisibilité** : alpha constant −0,8 une image sur deux.
- **Écarts au GC** :
  - pas de réfraction, de traînée d'épée, d'éclaboussures, de modèle bas ;
  - pas de table de points de motion ni de correction `root_point_y` ; champ GC +0x11C ignoré ;
  - les techniques partent d'un point fixe ; le test de téléportation est simplifié ;
  - la couleur des yeux peut ne pas s'appliquer au modèle converti depuis le GJ ;
  - son 0x3A838 remplacé par +5, faute de place.

### 2.4 Noms

Slot 13 (`get_name`) redéfini dans chaque classe : « Merillia », « Meriltas », « Gee », « Sinow Berill »,
« Sinow Spigell ». Raison : `get_enemy_name_text` du DC s'arrête à 0x32. **Aucun id de texte** n'est utilisé.

## 3. Paramètres de combat (BP)

- **mesuré** : `BattleParamEntry_lab.dat` (GC Ep2) a la disposition du fichier DC. 0x60 entrées × 4 difficultés.
  Le fichier GC Ep1 a la même taille que celui du DC (62 976 octets), 72 entrées de stats sur 96 identiques.
- Indices GC (stats, attaque, résistance, mouvement) :

| Ennemi | Indices GC | PV / EXP normal | PV / EXP ultime |
|---|---|---|---|
| Merillia | 4B, 4E, 4A, 4A | 170 / 11 | 1925 / 305 |
| Meriltas | 4C, 4F, 4B, 4B | 341 / 13 | 2353 / 315 |
| Gee | 07 ×4 | 119 / 10 | 1798 / 300 |
| Sinow Berill | 06 ×4 | 354 / 19 | 2385 / 345 |
| Sinow Spigell | 13, 47, 13, 10 | 475 / 21 | 2688 / 355 |

- La démo génère `gc_bp154b.cpp` : `ext154b_gc_bp[4*5*41]` (3 280 octets), copié du fichier GC Ep2 à la
  construction. `ext154b_bp_table` pointe dessus.
- Sans cette table (`bp_dc.cpp`), `ext154b_bp_get` lit le BP du DC aux mêmes indices. **Supposé** : ces entrées du
  DC ne sont pas celles des ennemis Ep2. Ce mode ne sert qu'à lier.
- **Butin** (indices `rt` DC voisins, table 8C2EE5A0) : Merillia 0x0D (GC 0x34), Meriltas 0x0E (GC 0x35), Gee
  0x1C (Canadine ; GC 0x36), Berill 0x1A (GC 0x3E), Spigell 0x1B (GC 0x3F).

## 4. Données converties

Tout est converti à la construction par `tools/dc/enemy154b.py`. Source : `gsl_jungle04.gsl` du GC.

| BML GC | BML DC | Taille DC | Contenu |
|---|---|---|---|
| `bm_ene_re8_merill_lia.bml` | `/PSO/ZONE154B_MERIL.BML` | 134 304 | 2 modèles, 12 motions |
| `bm_ene_me1_gee.bml` | `/PSO/ZONE154B_GEE.BML` | 38 048 | modèle, aiguille, 4 motions |
| `bm_ene_me3_stelthshinowa.bml` | `/PSO/ZONE154B_BERIL.BML` | 157 984 | modèle, 11 motions |

- `cli.py conv` convertit GJ → NJ chunk, mais garde les noms `.gj`. **Contournement dans l'outil** (pas de
  changement de `tools/convert/`) : renommage en `.nj` à la relecture du BML (`needle_body`, `me3_y_me3`).

## 5. Sons

- `/PSO/SE_JUNGLE.MLT` = `SE_DUEL02.MLT`, banque 3 : 68 entrées, plus 28 de bourrage (copies de l'entrée 0, sans
  échantillon) jusqu'à 0x60, puis 16 sons GC (jeu 12, 11 025 Hz). Ids **0x30060..0x3006F**.
- Les ids sont joués directement, sans `remap_enemy_se_id`.

| Id DC | GC | Rôle |
|---|---|---|
| 0x30060..64 | 3AB02, 3B201, 3AD00, 3B206, 3AD04 | Merillia : attaque, coup / sortie, mort, s'enfouir, spores |
| 0x30065..69 | 3A843, 3AD17, 3AD13, 3AD15, 3A847 | Gee : mort, tir, élan, dard, aiguille contre le décor |
| 0x3006A..6F | 3B23B, 3AD3A, 3A836, 3A839, 3A835, 3AA37 | Berill (six sons) |

- Le GC en demande 21, le quota est 16. Laissés de côté : 0x3B205 (Merillia), 0x3A914 et 0x3BC16 (Gee, en
  boucle), 0x3A838 (Berill), le son des spores 0x4002A50A.

## 6. Risques (supposé)

- Fonctions DC appelées sans preuve mwshc : techniques (`TTecGiFoie`, `RaFoie`, `Sifta`, `Deband`),
  `receive_attack` par valeur, `scene_find_room_at_position`, plusieurs fonctions d'ombre et de lumière de
  `TObjEneDD`, `enemy_on_defeated`, etc. Elles sont appelées comme dans les classes DC prouvées voisines.
- Nœuds du modèle converti : nœud 23 (bouche, Merillia), nœuds 4 et 7 (lueur et pointe, Gee). Le nœud 4 du Gee a
  bien une matière chunk (type 19, diffuse FF0033FF) : **mesuré** sur le BML converti.
- Particule 0xD3 et poison de type 15 (Merillia), drapeaux 0x10003 de l'aiguille contre les sphères des joueurs.

## 7. Mémoire (mesuré, modèle de docs/11)

| | Code (texte + données + bss) | Tas au chargement | VRAM | Par instance |
|---|---|---|---|---|
| Merillia | 8 550 + 814 + 476 | 128 100 | 73 792 | 0x400 + 0x24 |
| Gee | 19 920 + 532 + 596 | 33 720 | 20 512 | 0x4AC + 0x2C ; aiguille 0x12C + 0x2C |
| Berill | 17 399 + 528 + 564 | 125 808 | 110 688 | 0x468 + 0x2C |

- BP : 208 octets de code (+ 3 280 pour la table GC de la démo).
- Démo, zone 0x12 : tas 3 165 814 (marge 561 016), VRAM 2 163 968 (marge 788 048).
- RAM son : fin AICA 0x1F9D60, 57 536 octets plus haut que toute MLT du disque, marge 25 248 sous 0x200000.

## 8. Démo et GDI

```
python3 -I tools/dc/enemy154b.py --selftest DIR
python3 -I tools/dc/enemy154b.py build --cdi <CDI DC> --gc-files disc/extract/files \
    --gdi pso/scratch/p154/b/gdi --work pso/scratch/p154/b/work-build
```

- La construction refait les essais, convertit, contrôle les tables (préfixe du Temple, ajouts, 0xD4 avec 4
  enfants comme la table GC 804991A8), refait l'essai qemu des fonctions de zone, relit le GDI.
- Quête `zone154b`, étage 0x11 → zone 0x12. 69 ennemis : D4×2, D5×10, D9×4 gardés ; D7 → 0x63 / 0x40 ; D8 → 0xA4.
  Les Gee gardent leur hauteur GC ; les autres sont à moins de 10 du sol.
- **GDI** : `pso/scratch/p154/b/gdi/disc.gdi`.
  - disc.gdi `9d50b816d3f69ad192f5986ab487769965c2e082`
  - track01 `12878ce7b21ef04eeb3c15845ab7d01799f4a099`
  - track02 `aa64beff052e53741bba9c2f10aa781d05c96e38`
  - track03 `8f6b1cbafc02e2d680c0abd0fb08cbc260b3dd3e`
- **À essayer** (Flycast puis console) : charger la quête hors ligne « Real Ep.II foes (B) », aller dans la
  Montagne. Regarder les sorties de terre et les spores des Merillia, le vol et les aiguilles des Gee,
  l'invisibilité et les techniques des Berill ; les noms au viseur ; les sons ; le butin.

## 9. Compatibilité (mesuré)

- `zone152.py`, `tools/convert/` et pso-v2-decomp ne sont pas modifiés.
- Construction de la phase 152 refaite dans ce worktree : piste 3 sha1 `ab55a6e106c757a8334e797052ca96899c3c2c2f`
  (identique). Sans `enemy154b.py`, rien ne change.

## 10. Notes pour l'intégration

- Symboles préfixés `ext154b_`. Fabriques : `ext154b_{merillia,gee,berill}_create` ; paires
  `ext154b_*_load_assets` / `_release_assets`.
- Lignes de table de création : `{0xD4, berill_create, 4 enfants}`, `{0xD5, merillia_create, 0}`,
  `{0xD9, gee_create, 0}` (voir `zone154b.cpp`).
- Le Dolmolm n'est plus dans la table du lot B. Ses sons (0x30044..0x30049) ne sont pas dans la MLT du lot B :
  ses six sons peuvent prendre les premières places du bourrage.
- Lot A : 0x30050..0x3005F. Une MLT commune doit mettre A à 0x50 et B à 0x60 dans la même banque. **Supposé** :
  la RAM son ne garde que 25 248 octets de marge avec le lot B seul ; A + B ensemble peuvent dépasser 0x200000.
  Il faudra peut-être des sons plus courts ou moins de sons.
- BP : la table générée `ext154b_bp_table` est propre au lot. Aucun id de texte ni d'entrée BP du DC n'est pris.
