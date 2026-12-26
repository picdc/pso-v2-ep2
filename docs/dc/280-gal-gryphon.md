# 280 — Gal Gryphon sur le DC (phase 168, lot A)

_2026-12-20. Classe GC `TBoss5Gryphon` (type 0xC0) et ses objets. Code : `ext/enemy168/`. Outil :
`tools/dc/enemy168.py`. Test : `tests/test_enemy168.py`. Brouillon : `pso/scratch/p168/a/`._

## 1. En bref

- Réécriture C++ d'après le comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 40/40 cas sous qemu-sh4 avec de fausses tables, 40/40 sans table (repli), 40/40 avec les données du
  disque. Ce dernier essai simule quatre combats complets avec les vrais scripts. Liaison seule : OK.
- **Pas essayé** : le jeu. Ni Flycast, ni console, ni image. Dans l'essai, les fonctions du jeu sont des bouchons :
  le rendu, les vraies collisions, les caméras, les particules, les sons et le réseau restent à voir.
- L'arène n'est pas dans ce lot. Le § 8 liste ce que la classe attend d'elle.

## 2. Intégration

Inclure `ext/enemy168/core.json` et le `gc_data168.cpp` généré (il remplace `bp_dc.cpp`).

| Table | Ligne à ajouter |
|---|---|
| création | type 0xC0 → `ext168_gryphon_create` |
| ressources | `ext168_gryphon_load_assets`, `ext168_gryphon_release_assets` |

- Fichiers disque : `/PSO/ZONE168_GRYPHON.BML`, et `/PSO/ZONE168_GRINTRO.BML` pour la motion d'entrée (trop grande pour le
  tampon du chargeur, `281-arene-gryphon.md` §3). Faits de `bm_boss5_gryphon.bml`, sans ses deux modèles
  `lo_` (écran partagé).
- Sons : vingt entrées de plus dans la banque 3 (`add_sounds(m, gc, say, first)`). Le premier numéro est 0x40. Pour
  le changer, changer aussi `EXT168_SE` dans `enemy168.h`.
- Données générées : combat (`BattleParamEntry_lab.dat`), particules (`particleentrya30.dat`) et les 29 scripts du boss
  (`PsoV3.dol`, 804ED110).
- Si le BML manque, la création rend 0 : pas de boss, pas de plantage (essayé, cas 1).
- `load_assets` cache le HUD et le radar, comme le Dragon. La création les rend si le boss est déjà vaincu.

```
python3 -I tools/dc/enemy168.py --selftest DIR
python3 -I tools/dc/enemy168.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x40]]
python3 tests/run.py test_enemy168
```

## 3. Parent et sœur

- **Parent DC : `TObjEneDD_ST`** (constructeur 8C05C01C, vtable 8C26DB1C, 110 slots, 0x3DC octets). Le constructeur GC
  du boss appelle la version GC de ce même constructeur.
- **Sœur DC : `TBoss1Dragon`** (vtable 8C26E2E8, constructeur 8C065F80), prouvé octet pour octet. Même parent, même type
  0xC0, mêmes étapes de phase. Les slots redéfinis par les deux boss se correspondent un à un : 0 à 2, 37, 53 à 59, 69 à 71, 93
  (phases), 94 (sphères), 110 et 111 (édition).
- Du Dragon viennent : la capture des nœuds au rendu, le fondu de caméra, les caméras de démo, le blocage du HUD et la
  fin de combat. Les phases, les coups et les objets viennent du comportement GC.

## 4. Comportement

Le boss suit des scripts. Une entrée donne une phase, une durée et des paramètres tirés au hasard. La phase 0x21
choisit le script suivant selon un groupe, le hasard, les PV restants et le niveau de la difficulté.

| Phase | Rôle |
|---:|---|
| 1, 2 | repos, marche |
| 4, 5 | démo d'entrée, mort |
| 6, 0xB | envol, pose |
| 7 | boule de la bouche ; laisse une tornade qui suit un joueur |
| 8, 9, 0xA | vol tourné, cercle, vol vers un point |
| 0xC à 0x10 | rase-mottes ailes ouvertes : descente, ligne, virage, pose, remontée |
| 0x11 à 0x13 | le même, serres en avant |
| 0x14 à 0x16 | charge avec morsure |
| 0x17 à 0x19 | accroupi, avec une collision pleine devant lui |
| 0x1A à 0x1C | éclairs des deux cornes |
| 0x1D, 0x1E | montée hors de vue, puis chute en vrille avec éclairs |
| 0x1F, 0x20 | rugissement avec onde de choc, sursaut |
| 0x21, 0x22 | entre deux actions, fin |

| Objet GC | Ici |
|---|---|
| ShockWave | `GryShock` : courbe vers la cible, coup au sol, puis tornade |
| Snarl | `GrySnarl` : cercle qui grandit de 7 par image pendant 31 images |
| Tornado | `GryTornado` : 361 images, dérive vers le joueur visé |
| Lightning, Horn, Wing | `GryLightning` : ligne au sol (corne) ou arc vers un but (aile) |
| LightningEff | `GryBolt` : dérivé de `TTecZondeEff` DC |
| Colli, Colli_C | `GryColli`, `GryColliC` : sphère de rayon 35, à 30 devant |
| Demo | `GryDemo` : rend la caméra à la fin de l'entrée |

Valeurs du disque GC (hors ligne), avant le bonus de niveau du jeu :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV | 7000 | 9500 | 11500 | 13600 |
| ATP | 387 | 880 | 1300 | 2500 |
| Expérience | 1200 | 3000 | 9900 | 18000 |
| Onde (doublée au centre) | 579 | 1100 | 1440 | 3200 |
| Boule | 81 | 322 | 640 | 956 |
| Tornade | 58 | 270 | 590 | 878 |
| Éclairs | 658 | 1222 | 1590 | 3500 |
| Niveau des scripts | 0 | 2 | 4 | 6 |

Niveau 2 et plus : éclairs en halo autour du boss. Niveau 4 et plus : les cornes lancent aussi des éclairs sur les
joueurs. Les scripts durs arrivent aux niveaux 2, 4 et 6.

## 5. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| réseau | actions envoyées en 6xA0 et 6x9F | actions envoyées en 6x19 depuis la phase 367 (doc [565](565-gal-gryphon-a-deux.md)) |
| particules à modèle (roches 0x204, 0x20A, 0x210, 0x21B) | présentes | omises : le contrôle DC n'a pas de modèle |
| particule 0x223 | effet 0xBFDF7 | effet 0xB71ED : le premier n'existe pas sur le DC |
| texture des éclairs | `f512_inazuma.GVM` (262 144 octets) | textures de la Zonde DC |
| objet rare | ligne 0x4D | ligne 44 (Dragon) : 0x4D est hors de la table DC |
| écran partagé | quatre fondus, modèles `lo_` | un fondu, pas de modèle `lo_` |
| ombre | slot propre | dessinée dans le rendu |
| fin de la démo d'entrée | liée à la caméra | fin de la motion (500 images) |
| tirages de position | boucles sans fin si pas de sol | bornées |
| éclair de longueur nulle | possible | pas créé : le constructeur DC diviserait par zéro |

## 6. Sons

Jeu de sons GC 13 (zone 0x1E). Les vingt sons se convertissent : **205 600 octets** de RAM son à 11 025 Hz (mesuré). Les
numéros vont de 0x30040 à 0x30053, sous la limite 0x7F de `sdShotPlay`.

| Id DC | Id GC | Rôle | Id DC | Id GC | Rôle |
|---|---|---|---|---|---|
| 0x30040 | 32D0D | pose | 0x3004A | 32A00 | entrée, chute |
| 0x30041 | 3A817 | sursaut | 0x3004B | 33409 | envol |
| 0x30042 | 32306 | rugissement | 0x3004C | 3230C | mort |
| 0x30043 | 3A818 | chute | 0x3004D | 33203 | charge de la boule |
| 0x30044 | 33C12 | éclairs de la chute | 0x3004E | 33204 | tir de la boule |
| 0x30045 | 32D10 | cornes, fin | 0x3004F | 32D01 | battement d'ailes |
| 0x30046 | 32D11 | cornes, entretenu | 0x30050 | 32D08 | pas |
| 0x30047 | 3320F | cornes, début | 0x30051 | 33C13 | impact de la boule |
| 0x30048 | 32D0E | s'accroupit | 0x30052 | 32516 | impact d'un éclair |
| 0x30049 | 32802 | rase-mottes, entretenu | 0x30053 | 32D05 | tornade, entretenu |

La mort joue aussi `dradeath.adx`, le fichier que le Dragon DC joue déjà.

## 7. Mémoire (mesuré ; tas et VRAM selon le modèle de docs/11)

| | Octets |
|---|---:|
| Code et données chargés, avec les données GC | 63 456 |
| Code chargé sans données GC (`ext.json`) | 42 784 |
| bss | 832 |
| Fin de l'extension seule, avec les données GC | 8CF8FB20 |
| Tas du BML | 1 591 320 |
| VRAM du BML | 110 688 |
| RAM son | 205 600 |
| Instance | 0x700 (0x6F8 avant la phase 367) |
| Pic du tas pendant les combats simulés | 45 128 (125 objets vivants) |

Le pic compte le boss, ses objets, les éclairs et les contrôles de particules. Il ne compte pas les particules elles-mêmes.

## 8. Ce que la classe attend de l'arène

- **Centre (0, 0)**, sol à y ≤ 6. Le boss revient vers le centre au-delà de 320. Les éclairs tombent jusqu'à 360.
- **Sol** : `csnVecterUnder` avec le masque 0x16EF. Sans sol, pas de tornade, d'éclaboussure ni d'éclair au sol. La marche et
  la charge s'arrêtent aux murs.
- **Altitudes** du boss : 65 au sol, 67 en rase-mottes, 180 en vol, jusqu'à 300 en remontée, 8000 très haut. Rien ne doit
  arrêter ces mouvements. L'entrée finit en (23, 180, 991), loin hors de l'arène.
- **Zone DC** : ni 0 ni 15, à cause du rendu des éclairs de la Zonde.
- **Caméras de démo** : jeu 1 pour l'entrée (`Bo05OpCam.rel`), jeu 2 pour la mort (`Bo05EnCam.rel`), dans
  `area_load_demo_camera_models_table` (8C30F2B4). La classe règle elle-même la caméra du joueur pendant le combat.
- **Crochets** `ext168_arena`, facultatifs : `push` (herbe et dalles), `pillars` (piliers touchés par le corps ou les ailes),
  `pillar_demo` (image 265 de l'entrée). L'arène GC les porte dans `TObjBoss5Ctrl` (80067334).
- **Entrée de set** : type 0xC0, dans la table des états (`map_enemy_states`). GC : `map_boss05jme.dat`, position
  (−108, 0, −12).
- **Fin de combat** : drapeau de quête 0x52, entité 0x12008, entrée de set finie, récompense en (0, 2, 0). Le téléporteur
  et l'événement de fin sont à l'arène.
- **Déjà chargés** : `attack_probe` et les ressources de la Zonde.
- **HUD, radar et joueur** : bloqués pendant les deux démos, puis rendus par la classe.

`map_boss05jmo.dat` contient cinq objets. Le type est le premier mot : **0x0000** (quatre départs de joueur, `param1` =
0 à 3) et **0x0008** (`param1` = 120, `param4` = 1 ; brouillard, supposé). La classe ne dépend d'aucun des cinq. Il
n'y a **ni interrupteur ni téléporteur** dans ce fichier. `map_boss05d.dat` a dix-sept objets de décor : un 0x20B et
seize 0x240. `map_boss05jm.evt` a un seul événement.

## 9. Supposé, à voir en jeu

_Essayé en jeu depuis, dans l'arène : `281-arene-gryphon.md` §4. L'objet 0x0008 est `TObjEvtCollision` (déclencheur de
l'événement 1), pas du brouillard._

- Les nœuds capturés donnent le corps, les pieds, les ailes, la bouche et la corne. Leur place à l'écran n'est pas vue.
- L'ombre aplatie, le fondu derrière un pied, la courbe des éclairs et la taille des particules.
- Les caméras de démo avec les réglages du GC.
- Les drapeaux de sphères : GC 0x8003 → 0x10003, 0x10003 → 0x20003, 0x300 → 0x600, d'après les classes voisines.
- Le dégât réel : les puissances passent par les sondes DC du Dragon.
- La fluidité : rendu de deux modèles, jusqu'à 32 émetteurs et plusieurs éclairs par image.

À regarder d'abord : entrée, premier rase-mottes, pose au sol, dégâts sur le corps, éclairs des cornes, chute, mort.
