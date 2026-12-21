# 314a — Le Labo à l'étage 0 : objets et PNJ (étude, phase 194)

_2026-12-21. Étude seule, aucun code. Sources : `gsl_set_object.gsl` et `gsl_set_enemy.gsl` du GC (entrées `map_labo00_00*`),
`map_labo00d.dat`, `map_labo_off_e.bin`, `Scene/map_labo00_00n.rel`, `PsoV3.dol` ; côté DC, l'image (`MAP_CITY00_00{E,O}.DAT`,
`MAP_CITY00_00N.REL`, `dp_address.dec`) et les preuves de pso-v2-decomp. Brouillon : `../scratch/p194/etude/` (scripts de lecture)._

Rappel. Les placements sont petit-boutistes sur les deux consoles. Objet (0x44) : type +0, salle +0xC, position +0x10, angles +0x1C,
param1..3 (f32) +0x28, param4..6 (u32) +0x34. PNJ (0x48) : type +0, salle +0xC, position +0x14, angles +0x20, param1..5 (f32) +0x2C,
param6 (s16) +0x40. Les positions sont relatives à la salle (origine et angle Y lus dans `n.rel`).

## 1. Salles (question 5)

| Salle | Ville DC (origine, angle) | Contenu DC | Labo GC (origine) | Contenu GC |
|---:|---|---|---|---|
| 10 | (228, 0, 291) | **tous** les objets de la ville, guilde, PNJ de la place | (100, 0, 190) | entrée, départ (PlayerSet p4=0), guilde, sortie salon |
| 20 | (0, 0, 0) | rue, banque, gardes, passants | (170, 0, 40) | couloir, téléporteur vers la salle 42 |
| 30 | (-165, 0, 202), 0x8000 | marchands, tekker | (100, 0, -70) | grande salle : 3 boutiques, infirmerie, tekker, banque, 4 Luker |
| 40 | (212, 0, -188) | infirmerie | (-110, 0, 40) | petite salle, un ordinateur, porte à l'interrupteur 2 |
| 41 | (0, 0, -2000) | bureau du gouverneur | — | — |
| 42 | — | — | (-10000, 0, 0) | bureau du Chef, **2 téléporteurs principaux**, arrivées (p4=1) |
| 50 | — | — | (-110, 0, 160) | petite salle, un soldat, deux ordinateurs |
| 70, 80 | — | — | (-2000, 0, 0), (-4000, 0, 0) | aucun placement |

Aucune salle ne tourne au Labo. Les deux cartes ont donc plusieurs sections, mais le DC ne s'en sert presque pas en ville :
8C01D728 `get_entity_room_id` rend 0 en zone 0, et 8C031790 `TScene_draw_sections` dessine en zone 0 sans le mode « par salle ».

**Jeux `_c1`, `_d`, `_off`** (preuve `tests/mwshc/units/str_SET_8C1864D0.cpp`, 8C186734 `load_object_set_file`, 8C1868E8
`load_enemy_set_file`) : en zone 0 et en séquence 16 (en ligne), le DC prend `o_c1.dat` / `e_c1.dat` en **mode défi**, `o_d.dat` /
`e_d.dat` en **mode combat**, sinon `o.dat` / `e.dat`. Hors ligne (séquence 15) : toujours `o.dat` / `e.dat`. Le GC a en plus
`map_labo00_00_offo.dat`, son jeu hors ligne : il ne diffère de `o.dat` que par trois octets d'état (entrées 8 à 10). Pas de `_off`
pour les PNJ. **Hors ligne, il faut donc `map_labo00_00_offo.dat` (ou `o.dat`) et `map_labo00_00e.dat`, renommés en `o.dat` / `e.dat`.**
`_c1` et `_d` ne servent pas tant que l'épisode 2 reste hors ligne. Différences notables : en défi, pas de 0x2BD et la porte du couloir
attend l'interrupteur 99 ; en combat, le 0xFE de l'entrée devient un 0x0B.

`map_labo00d.dat` (objets près de la caméra) : 18 lumières `TObjLight` (0x0004), type présent au DC. À copier tel quel. Le DC lit
`<base>ad.dat` en Ultimate (doc arch 35, §5) : le GC n'a pas de `map_labo00ad.dat`, il faudra le même fichier sous ce nom (à vérifier).

## 2. PNJ (question 1)

### 2.1 Ce qui fixe le rôle

- **Le rôle d'un comptoir ne vient pas du PNJ.** Il vient de l'objet 0x40 `TShopGenerator` voisin : param4 = comptoir 0..6.
  Table DC 8C3176C0 (lue dans l'image) : 0 WEAPON STORE, 1 MEDICAL CENTER, 2 GEAR STORE, 3 ITEM STORE, 4 HUNTER GUILD,
  5 CHECK ROOM (banque), 6 JUDGMENT (tekker). Le GC lit le même param4 (8021D900, champ +0x84 ; hors 0..6 : détruit). Le PNJ du
  comptoir n'est qu'une silhouette sans dialogue (étiquette 0).
- **Le dialogue** vient de l'étiquette (param5, +0x3C) dans le script de zone `quest_data_slot1` (8C4EC024), si param4 (+0x38,
  `talk_mode`) ≥ 1000 (preuve `tests/mwshc/units/TObjNpcBase.cpp`, `decode_entry_params`, `update_talk`). Le GC fait pareil
  (8014xxxx, choix 805D2128 / 805D212C selon la borne 1000). `talk_mode` 1001, 1002, 1003 ouvrent des caméras fixes
  (`TCameraTalkView_create` 7, 9, 8) ; les autres font un zoom.
- **TObjNpcNgcBase** (GC, base `TObjNpcMale`, vtable 804F2750) : une fabrique par type (80357EDC pour 0xFF … 803585C4 pour 0xF2).
  Chacune passe au constructeur 80358814 le modèle `805449C8[type − 0xF2]`. 803586AC charge ces modèles d'après la zone : table
  804F26B0 en zones 0 et 0x12 (14 modèles), 804F2728 ailleurs (0xF6, 0xFD), 804F2740 en zones 0x1C–0x1D (0xF4). **Le type ne choisit
  que le modèle.** Aucun comportement propre.

| Type | Modèle (804F26B0) | Type | Modèle |
|---|---|---|---|
| 0xF2 | bm_n_michel_t_body | 0xF9 | bm_ncchild_body (enfant) |
| 0xF3 | bm_n_karen_t_body | 0xFA | bm_ncwoman_body (civile) |
| 0xF4 | bm_n_leo_w_body | 0xFB | bm_ncman_body (civil) |
| 0xF5 | bm_n_paganini_t_body | 0xFC | bm_gunsinei_body (soldat) |
| 0xF6 | bm_n_delta_w_body | 0xFD | bm_nctrunk_body (guichetier) |
| 0xF7 | bm_n_nol_t_body | 0xFE | bm_nctrunk2_body (guichetier) |
| 0xF8 | bm_n_elly_t_body | 0xFF | bm_kenkyuw2_body (chercheuse) |

Les autres PNJ propres au Labo suivent le même gabarit (base `TObjNpcMale`, un modèle chacun) : 0xD0 `TObjNpcKenkyu` (80288B38,
bm_npc_kenkyu), 0xD1 `TObjNpcSoutokufu` (80288D10, le Chef), 0xD2 `TObjNpcHosa` (802A314C, son adjointe), 0xD3 `TObjNpcKenkyuW`
(802A3324), 0xF0 `TObjNpcHosa2` (802FDFE8), 0xF1 `TObjNpcKenkyu2` (802FDE10). Aucune de ces classes n'existe au DC.

### 2.2 Les 19 PNJ du Labo (`map_labo00_00e.dat`) et leur équivalent DC

Rôle déduit du comptoir à moins de 15 unités, ou du texte de l'étiquette (`map_labo_off_e.bin`).

| GC | Salle, position | talk / étiq. | Rôle | Type DC proposé |
|---|---|---|---|---|
| 0xFE nctrunk2 | 10 (-113, 0, 19) | 0 / 0 | guichetier de la **guilde** (comptoir 4 à (-100, 15)) | 0x1D `TObjNpcCloakroomBase` |
| 0x0B MaleFat | 10 (-45, 0, -60) | 1061 / 720 | bavard | 0x0B (présent au DC) |
| 0x1F Nurse | 30 (-112, 0, -145) | 0 / 0 | **infirmière** (comptoir 1) | 0x1F (présent) |
| 0x1C Connoisseur | 30 (-175, 0, -40) | 0 / 0 | **tekker** (comptoir 6) | 0x1C (présent) |
| 0xFE nctrunk2 | 30 (-230, 0, 5) | 0 / 0 | **banque** (comptoir 5) | 0x1D |
| 0xF1 Kenkyu2 | 30 (-271, 0, -65) | 0 / 0 | **armes** (comptoir 0) | 0x0C `MaleMacho` (armurier DC) |
| 0xD3 KenkyuW | 30 (-255, 0, -128) | 0 / 0 | **outils** (comptoir 3) | 0x05 `FemaleMacho` (DC) |
| 0xD0 Kenkyu | 30 (-196, 0, -144) | 0 / 0 | **armures** (comptoir 2) | 0x0B `MaleFat` (DC) |
| 0xFB ncman | 30 (-76, 0, -51) | 1058 / 660 | promeneur (param1 = 30, param6 = 1) | 0x08 `MaleBase` |
| 0xFA ncwoman | 30 (95, -30, -120) | 1056 / 620 | bavarde | 0x01 `FemaleBase` |
| 0xF9 ncchild | 30 (140, -30, -25) | 1057 / 640 | enfant promeneur (20, 1) | 0x09 `MaleChild` |
| 0xF0 Hosa2 | 30 (-35, 0, 85) | 1060 / 700 | bavarde | 0x07 `FemaleTall` |
| 0xF8 Elly | 42 (58, 31, -174) | 1055 / 600 | bavarde (« … … … ») | 0x20 ou 0x06 (décor) |
| 0xD1 Soutokufu | 42 (0, 31, -215) | 1050 / 501 | **le Chef** : scénario Ep2 (examen, île) | 0x1B `GovernorBase` |
| 0xD2 Hosa | 42 (-49, 31, -191) | 1051 / 520 | adjointe (« The Chief is waiting. ») | 0x20 `SecretaryBase` |
| 0xFF kenkyuw2 | 42 (80, -10, -30) | 1053 / 560 | bavarde, près d'une porte | 0x1E `ExpertBase` |
| 0xD0 Kenkyu | 42 (-80, -10, -30) | 1052 / 540 | bavard (« There is a teleporter… ») | 0x1E |
| 0xD3 KenkyuW | 42 (70, -5, 155) | 1054 / 580 | bavarde | 0x03 ou 0x06 (décor) |
| 0xFC gunsinei | 50 (0, 0, -15) | 1059 / 680 | soldat | 0x19 `SoldierBase` |

Rôles DC dans la ville (`MAP_CITY00_00E.DAT`, positions ramenées au monde) : 0x1D guilde et banque, 0x1F infirmière (+ une qui
marche), 0x1C tekker, 0x0C armes, 0x0B armures, 0x05 outils, 0x1B gouverneur (étiquette 1, talk 1001), 0x20 secrétaire (20, 1002),
0x1E deux aides (30, 50), 0x19 et 0x1A gardes, les autres décor. Les modèles de tous ces types sont chargés par 8C122D80
`area_city_init` (`gsl_city.gsl`) : les réutiliser ne coûte rien.

**Paramètres à poser.** Garder position, salle, angle, param1 et param6 (promeneurs). Mettre `talk_mode` (param4) et l'étiquette
(param5) à **0** tant que le script du Labo n'est pas porté (§5) : le script de zone chargé est celui de la ville, ses étiquettes
n'ont rien à voir. Ne jamais mettre 1001–1003 (caméras fixes de la ville). Les champs +2..+0xB des entrées GC contiennent des
valeurs d'éditeur ; les remettre comme la ville DC (à vérifier).

## 3. Objets (question 2)

| GC | Nombre | Rôle | Au DC | Proposition | Coût |
|---|---:|---|---|---|---|
| 0x00 TObjPlayerSet | 8 | départ (p4 = 0, salle 10), retour (p4 = 1, salle 42) | oui | copier | nul |
| 0x40 TShopGenerator | 7 | comptoirs 0..6 (§2.1) | oui, même param4 | copier | nul |
| 0x41 TObjLuker | 4 | arrivées de télépipe, p4 = joueur 0..3 | oui | copier, plus la table 8C290AD8 (§4) | faible |
| 0x43 TObjCityMainWarp | 2 | p5 = 1 « VR » (Temple, Vaisseau), p5 = 2 « CTRL CENTER » | oui, p5 ignoré | copier ; les deux listent les 9 zones (phase 190) | nul |
| 0x44 TObjCityAreaWarp | 1 | vers le salon | oui | copier (inerte hors ligne) | nul |
| 0x45 TObjCityMapWarp | 1 | salle 42 → couloir, arrivée (135, 0, 50) | oui | copier, p6 = 1 (« CITY ») | nul |
| 0x2BD TObjLaboMapWarp | 1 | couloir → salle 42, arrivée (-9990, 1, 60) | non | **type 0x45**, mêmes param1..5, p6 = 0 (« GOVERNOR ») | nul |
| 0x51 TObjCity_Season_SonicAdv2 | 8 | décor de saison | oui | retirer (rien hors événement) | nul |
| 0x56 TODoorLabo | 2 | grandes portes de la salle 42, libres (p4 = −1) | non | retirer ; puis réécrire | moyen |
| 0x2BB TODoorLaboNormal | 4 | portes ; libres, sauf salle 40 (interrupteur 2) | non | retirer ; puis réécrire | moyen |
| 0x57 TObjTradeCollision | 6 | zones d'échange entre joueurs (en ligne) | non | retirer | nul |
| 0x2B1 TObjLaboDesignBase | 3 | ordinateur de décor `bm_obj_comp_army`, une sphère | non | retirer ; plus tard décor simple | faible |
| 0x2BA TObjQuestCol2 | 5 | déclencheur du script de zone, étiquette 5 | non | retirer | nul |

Détails :

- **0x2BD ↔ 0x45.** `TObjLaboMapWarp` (80185624–80185ACC) est une copie de `TObjCityMapWarp` (80185B28–80185F28) : mêmes champs
  d'éditeur (DST POS X/Y/Z, DST ANG Y, MODEL TYPE, MESSAGE). Seuls changent le modèle (`bm_obj_warp_labo.bml`) et le message 2
  « LABO », que le DC n'a pas (`city_map_warp_messages` 8C3339E4 : GOVERNOR, CITY ; plaque +0x90 bornée à 0..1). Ordre des
  paramètres identique : param1..3 destination en coordonnées monde, param4 angle, param5 modèle, param6 message.
- **Téléporteurs principaux.** GC 80186978 : type = param5 borné à 0..2 (« NORMAL », « VR », « CTRL CENTER », 801862D8) ; la liste
  vient de 80186D6C `dc_main_warp_unlock_from_story_flags` (VR : 80186C0C, CCA : 80186B40). Le DC (preuve
  `tests/mwshc/units/TObjCityMainWarp.cpp`) n'a pas de type. Filtrer par param5 serait un petit ajout d'extension, facultatif.
- **Portes.** Les deux classes descendent de `TODoorFourLightBase` (29EF74, 29F278) : param4 interrupteur (−1 libre), param5 nombre de
  lampes. C'est la famille déjà réécrite en phase 175 (`ext/zone175/zone175.cpp`, Temple et Vaisseau) : il manque les modèles
  (`bm_obj_door_labo.bml` + `obj_o_labodoor_l_{grn,red}.GVM` ; `bm_obj_labodoor_nrm.bml` + `o_labodoor_nrm_{green,red}.GVM`
  dans `gsl_labo.gsl`). Sans portes, les passages restent ouverts et la salle 40 devient accessible. Sans gravité.
- **0x2B1** (8036421C, constructeur 80364604, genre 0) : modèle tiré de 804F3AE0 (0 comp_army, 1 comp_norm, 2 desk, 3 partition_army,
  4 partition_norm, 5 table_labo). Les genres 3 et 4 ajoutent un `TObjMapCsn` ; le genre 0, non.
- **0x2BA** (80195D68) : param5 borné à 0..1 choisit le script (0 la quête, 1 le script de zone) ; param4 = étiquette. Les cinq
  entrées appellent l'étiquette 5 du script de zone, qui appelle 500 (lecture des drapeaux de scénario) : événements de scénario
  Ep2. Le 0x12 du DC lance l'étiquette dans la **quête** seulement : pas d'équivalent direct.
- **0x57** (802C77C8) : sphère de rayon param1, sans rendu ; sert la fenêtre d'échange du GC. Rien de tel au DC.

Bilan : **24 objets gardés sur 52**, dont un dont seul le type change. 28 retirés, dont 6 à réécrire plus tard.

## 4. Ce que la ville DC exige, et où le Labo l'a (question 3)

Positions monde (origine de salle + position).

| Besoin | Ville DC | Labo GC |
|---|---|---|
| Départ de partie | PlayerSet p4 = 0, salle 10 | 4 PlayerSet p4 = 0, salle 10, monde (10..50, 0, 240) |
| Retour d'un terrain | PlayerSet p4 = 1, près du téléporteur | 4 PlayerSet p4 = 1, salle 42, monde (-10030..-9970, 0, 30..50) |
| Téléporteur principal | 0x43, salle 10 | 2 × 0x43, salle 42, monde (-9770, -8.5, -10) et (-10230, -8.5, -10) |
| Guilde (quêtes hors ligne) | 0x40 p4 = 4 + 0x1D | 0x40 p4 = 4, salle 10, monde (0, 0, 205) + 0xFE |
| Infirmerie | 0x40 p4 = 1 + 0x1F | salle 30, monde (-1, 0, -209) + 0x1F |
| Armes, armures, outils | 0x40 p4 = 0, 2, 3 | salle 30, monde (-157, 0, -130), (-96, 0, -200), (-146, 0, -189) |
| Banque | 0x40 p4 = 5 + 0x1D | salle 30, monde (-123, 0, -75) + 0xFE |
| Tekker | 0x40 p4 = 6 + 0x1C | salle 30, monde (-80, 0, -110) + 0x1C |
| Arrivées de télépipe | 4 × 0x41 + table 8C290AD8 | 4 × 0x41, salle 30, monde (270, -30, -220), (300, -30, -220), (330, -30, -215), (360, -30, -185) |
| Sortie vers le salon | 0x44 (en ligne) | 0x44, salle 10, monde (200, 0, 160) |
| Bureau du gouverneur | 0x45 aller-retour, salle 41, 0x1B + 0x20 | 0x2BD / 0x45 aller-retour, salle 42, 0xD1 + 0xD2 |
| Portes de la ville | 0x46..0x49 | inutiles (pas de géométrie pour elles) |

Rien d'indispensable ne manque au Labo : les sept comptoirs y sont, avec les Luker, le téléporteur et les points d'apparition.

## 5. Tests « zone 0 » qui gênent (question 4)

Relevé : les 60 fonctions du C décompilé DC qui comparent `get_current_map_area()` à 0 (`../scratch/p194/etude/zone0.py`). La plupart
doivent justement traiter le Labo comme la ville (pas d'attaque ni de télépipe, caméra de ville, menu, PNJ joueurs qui suivent,
`TObjSoloPlayWin`, `TObjWarnChime`, MIDI de VMU, défi…). Ceux qui **supposent la géométrie ou le contenu de la ville** :

| Adresse | Fonction | Problème au Labo | Proposition |
|---|---|---|---|
| 8C0206C4 | `TObjPlayer_reset_spawn_position` | hors ligne, sans drapeau 0x0B (entretien du Principal, aucune difficulté) : joueur mis en (0, 0, −2015), angle 0x8000, musique 3, `TForceOperate`. Au Labo : **hors de la carte** | sauter ce cas en variante 1 (ou un point de la salle 42) |
| 8C0B4DC4 | `player_take_telepipe_spawn_point` | en zone 0, arrivée lue dans 8C290AD8 (4 points de la ville, angle 0x4000) : **hors de la carte** | table propre au Labo (§4) |
| 8C122D80 | `area_city_init` | crée `TObjCityAirCar_Ctrl` (8C1C1328 : 5 routes de voitures volantes de la ville) | ne pas le créer en variante 1 |
| 8C1AA55C | `bgm_col_ctrl_create` (par `area_city_init`) | 12 zones de musique de la ville, `bgm_col_places` 8C294358 : changements de musique au hasard | ne pas le créer ; jouer une seule piste |
| 8C173658 | `quest_data_create_for_area` | zone 0 : charge `map_city_off_<l>.bin` (8C324710 / 8C324788) en `quest_data_slot1` ; étiquettes de la ville | PNJ muets (§2.2), ou script du Labo porté |
| 8C120DA0 | `TObjNpcBase_update_talk` | `talk_mode` 1001–1003 : caméras fixes de la ville | ne pas poser ces valeurs |
| 8C186734, 8C1868E8 | chargement des placements | suffixes `_c1` / `_d` en ligne (§1) | rien tant que l'Ep2 reste hors ligne |

Sans gêne mais à savoir : 8C1AA108 `city_apply_story_reset_once` (scénario Ep1, verrouille des téléporteurs de l'Ep1 : la liste de
l'Ep2 vient de la phase 190) ; 8C01D728 et 8C031790 (salles ignorées en ville : la salle 42 à x = −10000 est dessinée avec le reste,
mémoire et vitesse à mesurer) ; le guichet de la guilde liste les quêtes de l'Ep1.

## 6. Script de zone du Labo

`map_labo_off_<l>.bin` (et `_on_`, identiques ; `_u` identiques aussi) : 80 étiquettes. 0 à 13 : logique ; 500 à 531 : le Chef et son
adjointe (scénario Ep2) ; 540 à 723 : bavards. Lu avec la table d'opcodes du DC (8C3235C8), seules les étiquettes 0 à 5 et 500
passent : toutes les autres commencent par l'opcode **0x49**, absent du DC (passage d'arguments par pile du GC, à confirmer).
Le porter demande donc un traducteur de script GC → DC, le même que pour les quêtes du Labo (doc 15). Puis un mot pour charger ce
script au lieu de `map_city_*` en variante 1.

## 7. Ce qui manque, par lot

1. **Placements du Labo** (faible) : 24 objets et 19 PNJ retypés d'après §2 et §3, `map_labo00d.dat` (et `ad`), dans l'outil de la
   phase 194 (aujourd'hui `free_sets` reprend ceux de la ville).
2. **Correctifs de zone 0** (faible) : 8C0206C4, 8C0B4DC4 (table), `TObjCityAirCar_Ctrl` et `bgm_col_ctrl_create` en variante 1.
   Musique du Labo (`labo.adx`) : à décider.
3. **Portes** (moyen) : modèles du Labo dans la porte de la phase 175.
4. **Ordinateurs 0x2B1** (faible) : décor simple, un modèle converti.
5. **PNJ du Labo** (élevé) : 14 modèles GC à convertir, plus une classe d'extension « PNJ + modèle » ; vérifier que leurs squelettes
   suivent les mouvements des PNJ masculins du DC.
6. **Script de zone et 0x2BA** (élevé) : traducteur de script, puis `TObjQuestCol2` réécrit (base `TObjQuestColBase`, script
   `quest_data_slot1`).
7. **Filtre VR / CCA des téléporteurs principaux** (faible, facultatif).

## 8. Doutes

- Le DC ignore-t-il sans erreur un type de PNJ ou d'objet absent de sa table de création ? Supposé ici, non vérifié ; d'où le choix de
  retirer plutôt que laisser.
- Sens exact de l'opcode GC 0x49 et des étiquettes 0 à 13 du script : non relus.
- `TCameraTalkView` 7, 8, 9 : supposées liées au bureau du gouverneur, non vérifié.
- `map_labo00ad.dat` : nom construit par le DC en Ultimate pour une variante qui n'est pas la ville, non vérifié.
- Champs +2..+0xB des PNJ GC (valeurs comme 64518, 512) : sans effet supposé.
- Salle 42 très loin (x = −10000) : coût de dessin en zone 0, non mesuré.
- Rôle des salles 70 et 80 du GC (vides) : inconnu.
