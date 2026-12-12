# 02 — Formats de données GC et DC

_Phase 141. Rédigé le 2026-12-12. Comparaison des fichiers de données du disque GC (PSO Episode I & II,
Europe, GPOP8P) et du disque DC (PSO Ver.2, Enhancement Pack, piste `tdata02.iso`). Le but : dire,
format par format, comment convertir un fichier GC en fichier DC. L'exécutable GC (`PsoV3.dol`)
n'est pas étudié ici._

## En bref

1. **Les conteneurs sont les mêmes** (PRS, AFS, GSL, BML, REL). Seul le boutisme des champs change,
   avec quelques exceptions (en-tête IFF, champ de drapeaux BML, index AFS).
2. **Les placements de cartes (`e.dat`, `o.dat`, `.evt`, `d.dat`) sont identiques à l'octet** :
   petit-boutistes sur les deux disques. 112 `.dat` communs et 77 `.evt` sont identiques.
3. **Les modèles `.nj` sont du Ninja chunk des deux côtés.** Mêmes opcodes. Le GC est gros-boutiste.
   **Les ennemis et les boss de l'Ep2 sont en `.nj`** : conversion par permutation d'octets guidée
   par la structure.
4. **La géométrie des cartes GC, les objets de décor et les armes sont en GJ** (format Ninja propre
   au GC, listes d'affichage GX). Le DC n'a pas ce format. C'est **le gros morceau** : un
   convertisseur GJ → chunk est nécessaire.
5. **Les textures sont à recoder** : 95 % des textures GC sont en CMPR (DXT1). Il faut décoder puis
   réencoder en VQ ou en 16 bits « twiddled ». La taille VRAM d'une zone Ep2 convertie (≈ 1,4 à
   2,0 Mo) reste dans la fourchette des zones DC (1,5 à 2,2 Mo). Estimation.
6. **Musique ADX : même format** (23 fichiers identiques). Les **bruitages** sont dans des formats
   différents (MusyX/DSP-ADPCM sur GC, Manatee MLT/AICA sur DC) : conversion forte.
7. **Texte `.pr2`/`.pr3` : même chiffrement et même compression**, boutisme natif. Le contenu change :
   37 collections DC contre 44 collections + 2 claviers GC.

## 1. Méthode et niveaux de preuve

- **Vérifié** : lu dans les fichiers, avec un script du brouillon (§13). Les octets cités sont des
  en-têtes ou des valeurs de champs, jamais des données de contenu.
- **Fait newserv** : structure décrite par newserv (`src/*.hh`, `*.cc`), et recoupée par une lecture
  quand c'est indiqué. Aucun code de newserv n'est repris : les lecteurs du brouillon sont écrits à
  partir de ces faits.
- **Supposé** : déduction non testée.

Sources :
- GC : `pso-v2-ep2/disc/extract/files/` (4 569 fichiers, dont 1 761 dans `browser/`). Les chiffres
  ci-dessous excluent `browser/` : **2 805 noms, 1,41 Go**.
- DC : piste 2 du CDI (`tdata02.iso`, base LBA 105000). Fichiers extraits dans
  `scratch/p141/formats/dc/` : 1 719 fichiers, dont **1 705 dans `PSO/`, 0,52 Go**.
- **Limite (vérifié)** : 126 entrées du listing DC ont un LBA < 105000. Elles sont dans la session 1
  (`tdata01.iso`), absente du dépôt. Dont 12 ADX de `PSO/` (`FOREST_N.ADX`, `CAVE_B.ADX`…) et les
  cinq `PSO_OP3600*.SFD`. Ces fichiers ne sont pas lus ici.

## 2. Inventaire par famille

Chiffres **vérifiés** (noms de fichiers, comparaison sans casse ; GC hors `browser/` ; DC = `PSO/`
de la piste 2).

| Ext. | GC n | GC Mo | DC n | DC Mo | Communs | Rôle | Conteneur, compression |
|---|---:|---:|---:|---:|---:|---|---|
| `.adx` | 111 | 418,3 | 61 | 221,1 | 61 | musique CRI ADX | aucun ; ADX v3 |
| `.sfd` | 7 | 346,9 | 0 (5 en session 1) | — | 0 | films Sofdec (MPEG-1 PS) | — |
| `.rel` | 647 | 184,4 | 516 | 94,5 | 356 | données à relocation : cartes, tables, textes de boutique | pied REL de 0x20 |
| `.afs` | 32 | 148,8 | 26 | 94,1 | 21 | archives indexées (objets, textures joueur, musique en segments) | AFS, entrées PRS ou brutes |
| `.gsl` | 51 | 102,2 | 15 | 22,3 | 13 | archive de zone, de placements, d'objets | GSL, secteurs de 0x800 |
| `.gvm` / `.pvm` | 346 / 0 | 103,8 | 0 / 126 | 38,8 | 0 | paquets de textures | GVMH / PVMH |
| `.bin` | 482 | 49,8 | 124 | 1,2 | 121 | divers ; GC : `sound.bin` (45,9 Mo), libellés de cartes, `bm.bin`… | variable |
| `.bml` | 293 | 23,0 | 105 | 10,7 | 77 | paquets modèle + mouvements + textures | BML, entrées PRS |
| `.mlt` | 0 | — | 18 | 29,1 | 0 | banques de bruitages Manatee (DC) | SMLT |
| `.prs` | 57 | 5,7 | 25 | 5,7 | 22 | données compressées (interface, `ItemPMT`) | PRS |
| `.dat` | 254 | 3,9 | 299 | 3,3 | 137 | placements, paramètres | brut |
| `.nj` | 198 | 1,0 | 175 | 0,7 | 122 | modèles Ninja chunk | IFF `NJTL`/`NJCM`/`POF0` |
| `.gj` | 101 | 0,4 | 0 | — | 0 | modèles Ninja GC (ciels de cartes) | IFF `GJTL`/`GJCM` |
| `.tam` | 137 | 0,1 | 108 | 0,04 | 82 | animations de textures de carte | brut |
| `.evt` | 5 | — | 79 | 0,1 | 0 | événements de placement (GC : dans une GSL) | brut |
| `.pr2` / `.pr3` | 5 / 5 | 0,2 | 6 / 6 | 1,1 | 5 / 5 | textes du jeu, relocations | PR2 (chiffré + PRS) |
| `.fon` | 1 | 0,7 | 1 | 0,6 | 1 | police bitmap | brut |
| `.acx` | 5 | 0,6 | 5 | 0,6 | 5 | sons courts | identiques |
| autres GC | | | | | | `.dol`, `.gvp`, `.gvr`, `.tp`, `.tpl`, `.bnr`, `.gba`, `.rlc`, `.dic`, `.njm` | propres au GC |
| autres DC | | | | | | `.lng`, `.drv` (`MANATEE.DRV`), `.sea`, `.dll`, `.tas`, `.pvp`, `.pvr` | propres au DC |

## 3. Correspondance par nom

**Vérifié.** 1 028 noms existent des deux côtés. Les fichiers identiques à l'octet :

| Famille | Identiques | Même taille, contenu différent | Tailles différentes |
|---|---:|---:|---:|
| `.dat` | 112 | 12 | 13 |
| `.adx` | 23 | 0 | 38 |
| `.acx` | 5 | 0 | 0 |
| `.rel` | 0 | 20 | 336 |
| `.nj` | 0 | 13 | 109 |
| `.bml` | 0 | 4 | 73 |
| `.gsl`, `.afs`, `.prs`, `.pr2` | 0 | 0 | tous |

Aucun fichier commun n'est une simple permutation 16 ou 32 bits du fichier DC : les données ont été
réexportées pour le GC.

### 3.1 Fichiers des cartes : changement de rangement

**Vérifié.**
- DC : `PSO/SCENE/` (géométrie, textures) et `PSO/SET/` (placements, fichiers seuls).
- GC : `Scene/` pour la géométrie. Les placements sont dans trois GSL :
  `gsl_set_enemy.gsl` (150 entrées), `gsl_set_object.gsl` (144), `gsl_set_event.gsl` (143).
- Le GC ajoute un niveau de variante dans les noms de placements : `map_cave01_00_00e.dat` (GC)
  contre `map_cave01_00e.dat` (DC). La forêt garde l'ancien nom.

### 3.2 Préfixes propres au GC (Episode II et ajouts)

**Vérifié** (noms ; le lien nom → zone du jeu est **supposé**, d'après les noms) :

| Préfixe | Fichiers `Scene/` | GSL | Contenu probable |
|---|---:|---|---|
| `map_jungle01`…`07` | 15+15+15+32+18+12+27 | `gsl_jungle01`…`07`, et `_multi` pour 01 à 05 | zones de jungle, montagne, côte (CCA) |
| `map_seabed01`, `02` | 37, 36 | `gsl_seabed01/02` + `_multi` | fonds marins |
| `map_labo00` | 7 (+20 `labo*`) | `gsl_labo` | laboratoire (ville Ep2) |
| `map_ruins01`, `02` | 23, 26 | `gsl_ruins01`, `gsl_aruins01` | temple (RV) |
| `map_space01`, `02` | 26, 26 | `gsl_space01`, `gsl_aspace01` | vaisseau (RV) |
| `map_boss05`…`08` | 13, 6, 7, 8 | aucune GSL dédiée trouvée | quatre boss Ep2 |
| `map_lobby*` | 67 | — | salons (dont `_red_be00`, `_yellow_be00`, soccer) |
| `gsl_a*` (Ultimate) | — | 17 GSL `gsl_aforest01`… | variantes Ultimate en archives séparées |

Suffixes de fichiers de carte propres au GC : `nm.rel` (38, variante multijoueur), `m.GVM`, `m.tam`,
`bm.bin` (111), `b.bin` (20), `i.bin` (17), `im.bin`, `s.gj` (101, ciel), `s.njm` (9). Le GC n'a
**aucun** `d.rel` et seulement 2 `t.rel`. Rôle des `.bin` : inconnu.

Ennemis et boss propres au GC (BML, **vérifié**) : `bm_boss5_gryphon`, `bm_boss7_crawfish`,
`bm_boss7_de_rol_le_c`, `bm_boss8_dragon`, `boss06_plotfalz_dat`, et 38 `bm_ene_*` (gibon_u,
gi_gue, gibbles, me1_gee, bm9_s_mericarol, morfos, del_depth, dkflower, epsilon, ill_gill, recobox,
re8_merill_lia, biter, me3_shinowa_zoa, me3_stelthshinowa, me3_beril, abgc01_wola, lappy_*…,
la plupart avec une version `_low`). Plus 22 PNJ (`bm_n_*`, `bm_npc_*`, `bm_nc*`) et ~70 objets
de décor (`bm_obj_*`, `bm_o_*`, `bm_sakana_obj*`).

## 4. Conteneurs

### 4.1 PRS

**Vérifié.** Même algorithme des deux côtés : un seul décompresseur du brouillon lit les BML, les
AFS et `ItemPMT.prs` des deux disques. Le flux est fait d'octets : pas de boutisme.
Aucune entrée de GSL n'est compressée, ni sur DC ni sur GC (champ +0x28 nul partout).

### 4.2 AFS

**Vérifié.** Même format. Signature `AFS\0`, puis nombre et index (position, taille) **en
petit-boutiste sur les deux disques** (ex. `sound.bin` GC : `41465300 98000000`). Contenu par
archive :

| Archive | GC | DC |
|---|---|---|
| `ItemModel.afs` | 303 entrées PRS : 296 **GJ**, 7 NJ | 228 entrées PRS : NJ |
| `ItemTexture.afs` | 324 GVM (PRS) | 235 PVM (PRS) |
| `ItemKT.afs` | 379 GVM | 277 (265 PVM, 12 PVR) |
| `pl?tex.afs` | GVR bruts (`GBIX` + `GVRT`) | PVR bruts (`GBIX` + `PVRT`) |
| `plZsmpnj.afs` | 378 NJ bruts | 1 seule archive `PLZSMPNJ.AFS` |
| `slbgm_*.afs` | ADX stéréo **32 000 Hz** | ADX stéréo **44 100 Hz** |
| `ItemPT`, `ItemRT` | dans des GSL (`itempt.gsl` 160 REL, `itemrt.gsl` 120) | AFS de 40 entrées brutes (2 368 octets pour ItemPT) |

### 4.3 GSL

**Vérifié.** Même disposition : entrées de 0x30 (nom 0x20, position en secteurs, taille, taille
décompressée, inutilisé), données alignées sur 0x800. Champs **gros-boutistes sur GC**. Le DC lit au
plus 256 entrées (6 secteurs, `docs/arch/11-fichiers.md` §4.1). Les GSL GC en ont au plus 160 :
la limite tient. Une GSL de zone GC contient les mêmes familles qu'en DC (BML, `.nj`, textures,
`map_*_?.bin`), mais avec des `.gvm` au lieu des `.pvm`.

### 4.4 BML

**Vérifié.** Même disposition : en-tête de 0x40 (nombre d'entrées en +4), entrées de 0x40 (nom,
taille compressée, drapeau, taille décompressée, taille compressée et décompressée de la texture).
Les données commencent au secteur qui suit l'index (0x800, ou 0x1000 au-delà de 31 entrées).
Détails observés :
- Le mot +8 de l'en-tête vaut 0x150 ou 0x50. **Il est stocké en petit-boutiste sur les deux
  disques.** Avec le bit 0x100, les blocs sont alignés sur 0x20 ; sans lui, sur 0x800.
- Le mot +0x24 des entrées diffère (DC 0x12, GC 0x22 pour la même entrée) : rôle inconnu.
- Les textures attachées sont des PVM (DC) ou des GVM (GC), compressées en PRS.
- Lecture : 2 855 entrées DC, toutes valides ; 9 383 sur 9 578 côté GC. Les 195 restantes sont des
  entrées non compressées (taille décompressée nulle) et un en-tête atypique.

Contenu des BML : 2 001 `GJCM` et 1 836 `GJTL` sur GC, aucun sur DC ; 167 `NJCM` GC contre 509 DC ;
4 529 mouvements `NMDM` GC contre 1 441 DC.

### 4.5 REL

**Vérifié.** Même pied de 0x20 : position de la table, nombre, deux mots (1, 0), racine, trois mots
nuls. Mêmes écarts u16 en mots de 4 octets. Tout est **gros-boutiste sur GC**. Exemple
(`map_forest01t.rel`) : 5 relocations des deux côtés, racine à −0x1C du pied.

Conséquence : on peut convertir un REL sans connaître toute sa structure pour les pointeurs (la
table dit où ils sont). Mais **pas pour les autres champs** : un REL mélange u8, u16, u32 et
flottants. Il faut un schéma par type de fichier.

## 5. Cartes

### 5.1 `n.rel` (sections et géométrie)

**Vérifié** sur `map_forest01n.rel` (GC 728 768 octets ; DC 94 176) et `map_forest01d.rel`
(DC 460 000).

| Élément | DC | GC |
|---|---|---|
| racine | en fin de fichier : u32 0x10, flottant 800.0, pointeur sections, pointeur | magique `fmt2`, u32 0x60, puis les mêmes quatre champs, puis d'autres pointeurs |
| section | **0x3C** octets : id, position, rotation, rayon, pointeur « direct » (rempli dans `d.rel`), pointeur statiques, pointeur animés, 0, deux nombres, drapeaux 0x1000 | **0x34** octets : id, position, rotation, rayon, pointeur statiques, pointeur animés, deux nombres, drapeaux 0x10000 |
| entrée statique | 0xC octets, **pointeur d'objet nul** dans `n.rel` | 0x10 octets, pointeur d'objet, drapeau 0x200000 |
| géométrie statique | dans **`d.rel`** (même racine, entrées de 0x30), modèles **chunk** avec couleur de sommet (`CV_D8`, type 35) | dans `n.rel`, modèles **GJ** |

Forest 1 : 16 sections des deux côtés. Mêmes positions et rayons. 22 statiques en section 1 sur DC,
23 sur GC. Toutes les cartes GC testées (forest01, cave01, jungle01, labo00, boss05, space01) n'ont
**que des modèles GJ** dans leurs objets statiques.

Modèle GJ (**vérifié** sur un objet) : 0x24 octets : pointeur liste d'attributs de sommets (entrées
de 0x10, fin 0xFF), mot nul, pointeurs listes opaque et transparente, deux compteurs u16, centre,
rayon. Les listes pointent des **listes d'affichage GX** (octet 0x90 = triangles, indices par
attribut). Le DC n'a rien de tel.

**Conversion** : réécrire la racine et les sections (0x34 → 0x3C), répartir la géométrie entre
`n.rel` (animée) et `d.rel` (statique, compilée par `scene_compile_direct_objects`), convertir chaque
modèle GJ en chunk (§6.2). Le tampon `d.rel` a une taille fixe par zone
(`area_direct_compile_buffer_sizes`, `docs/arch/35-cartes.md`) : à agrandir pour une nouvelle zone.

### 5.2 `c.rel` (collision)

**Vérifié.** Même racine : une liste de cellules de 0x18 octets (pointeur maillage, centre, rayon,
masque), 70 cellules en Forest 1 des deux côtés. **Le maillage diffère** :
- DC : `{nombre, pointeur}` vers des **triangles autonomes de 0x44 octets** : trois sommets en
  flottants, la normale en +0x24, le masque en +0x40 (lu par `csn_vector_test_cell_polys`,
  `build/src/game/units/str_csnVector.c`).
- GC : `{nombre de sommets, pointeur sommets, nombre de faces, pointeur faces}`, sommets partagés,
  **faces indexées de 0x24 octets** (trois indices u16, un drapeau u16, normale, etc.).
- Les masques n'ont pas les mêmes valeurs (ex. GC 0x921, DC 0xC0000000 sur la cellule 0). La table
  de correspondance des bits est **inconnue**.

Conversion : dérouler les indices en triangles de 0x44, recalculer ce qui manque, traduire les
masques. Taille ×1,4 (72 096 → 101 504 octets en Forest 1).

### 5.3 `r.rel`, `t.rel`, `.tam`

- `r.rel` (**vérifié**, partiel) : même racine (pointeur, 0, 0x11). Contenu de taille différente.
  Structure interne non étudiée.
- `t.rel` (**vérifié**) : contient une **texture PVR** (en-têtes `GBIX` + `PVRT`, 32×32 ARGB1555
  rectangulaire). Sur GC, la même texture PVR est stockée **en mots de 16 bits inversés** (on lit
  `BGXI`, `VPTR`). Conversion : permutation 16 bits.
- `.tam` (**vérifié**) : u16 inversés, mais **les champs ont changé** : le GC met un flottant
  (ex. −3.0) là où le DC met un entier 16 bits (ex. −7) suivi de 8 octets sans sens (remplissage).
  Conversion champ par champ ; unité de vitesse à établir.

### 5.4 Placements `e.dat`, `o.dat`, `.evt`, `d.dat`

**Vérifié. Format identique, petit-boutiste sur les deux disques.**
- `gsl_set_*` contre `PSO/SET/` : 69 `e.dat`, 62 `o.dat` et 77 `.evt` identiques à l'octet.
  Les écarts viennent de quelques fichiers réédités (ex. `_offe.dat` de la forêt plus courts sur GC).
- `map_*d.dat` / `ad.dat` (racine `PSO/`) : 112 identiques.
- Entrées : 0x44 (objet), 0x48 (ennemi), 0x14 (événement), comme dans `docs/arch/35-cartes.md`.

Conversion : **copie**. Seuls le nom (niveau de variante en plus sur GC) et les **numéros de types
d'objets et d'ennemis** de l'Ep2 posent question : ces types n'existent pas dans les tables de
création du DC (travail de code, hors formats).

### 5.5 Ciel et divers

`s.gj` + `s.GVM` (GC) remplacent `s.nj` + `s.pvm` (DC) : GJ → chunk et textures. Les `bm.bin`,
`b.bin`, `i.bin`, `im.bin`, `nm.rel` n'ont pas d'équivalent DC.

## 6. Modèles

### 6.1 Ninja chunk (`.nj`, `NJCM`)

**Vérifié** (198 `.nj` GC, 175 DC, et les `.nj` des BML) :
- L'en-tête IFF (`NJCM` + taille) est **petit-boutiste sur les deux disques**.
- Le contenu est **gros-boutiste sur GC** : `NJS_OBJECT` (0x34), `NJS_CNK_MODEL`, flottants.
- **Liste de sommets** : mot de tête 32 bits (type, drapeaux, taille) et données en mots de 32 bits.
- **Liste de polygones** : flux de mots de **16 bits** (en-tête de chunk, taille, indices, UV).
- Le chunk `POF0` (table des pointeurs) est fait d'octets : **identique** sur les deux disques.
- **Opcodes utilisés** :

| | Sommets | Polygones |
|---|---|---|
| GC (tous les `.nj`) | 41, 44 | 0, 1, 4, 5, 8, 17–23, 64, 65 |
| GC (ennemis et boss Ep2, 84 fichiers, 4 572 objets) | 35, 41, 44 | 0, 1, 4, 5, 8, 17, 19–21, 23, 64, 65 |
| DC (BML) | 35, 41, 42, 44 | 0, 1, 4, 5, 8, 17–23, 64, 65 |

Le GC n'utilise **aucun opcode inconnu du DC**. Les bandes (strips) ne sont pas toujours dans le même
ordre que sur DC (réexport), mais le sens est le même.

Conversion : lire l'arbre d'objets, permuter 32 bits les objets, modèles, sommets et flottants,
permuter 16 bits les listes de polygones, laisser `POF0` et l'en-tête IFF. **Difficulté faible.**

Particularité **supposée** : les enveloppes `GJTL`/`NJTL` (liste de noms de textures) suivent la même
règle (en-tête LE, contenu BE).

### 6.2 Ninja GC (`.gj`, `GJCM`)

**Vérifié** : 101 `.gj` seuls (ciels), 2 001 `GJCM` dans les BML, toute la géométrie de carte GC,
296 armes et objets de `ItemModel.afs`. Format décrit au §5.1. Les objets de décor Ep2 (portes,
interrupteurs, téléporteurs, arbres…) sont presque tous GJ ; 11 BML mélangent GJ et NJ (dont
`bm_ene_me1_gee`, `bm_ene_recobox`, `bm_boss7_de_rol_le_c`).

Conversion GJ → chunk (**supposé**, à écrire) : lire les attributs de sommets (formats et échelles
GX), décoder les listes d'affichage (triangles, bandes, éventails), refaire des bandes chunk 64/65 (ou
des triangles isolés), traduire les paramètres de matériau en chunks 17–23 et 8. Il faut aussi
choisir une couleur de sommet pour les cartes (`d.rel` DC utilise `CV_D8`). **Difficulté forte.**

### 6.3 Mouvements (`.njm`, `NMDM`)

**Vérifié** sur deux paires (`bm_ene_bm3_fly`) :
- Même `NJS_MOTION` (nombre de trames, type 3, interpolation 2). Le DC place la table des nœuds en
  fin de fichier, le GC juste après la racine.
- **Clés de rotation : 16 octets sur DC** (trame u32 + trois angles s32), **8 octets sur GC** (trame
  u16 + trois angles s16). Les valeurs sont les mêmes.
- Les clés de position sont de 16 octets des deux côtés.

Conversion : élargir les clés d'angle, permuter, reconstruire les pointeurs et `POF0`. **Difficulté
faible à moyenne.** Le drapeau qui annonce les clés courtes sur GC n'est pas identifié.

## 7. Textures

### 7.1 Conteneurs

**Vérifié.** `GVMH` et `PVMH` ont la même disposition : taille (LE), drapeaux et nombre (u16 BE sur
GC, LE sur DC), entrées (id, nom 28 octets, format, dimensions, index global). Les textures GVM n'ont
pas de `GBIX` ; les PVR de PVM en ont souvent un. `GVRT` : taille LE, drapeaux en +0xA, format en
+0xB, largeur et hauteur u16 BE. `PVRT` : taille LE, format de pixel en +8, format de données en +9,
dimensions u16 LE.

### 7.2 Recensement (toutes archives ouvertes, doublons compris)

**Vérifié.**

| GC | n | octets |
|---|---:|---:|
| CMPR (DXT1, 4 bpp, alpha 1 bit) | 16 257 | 144,2 M |
| RGB5A3 (16 bpp) | 714 | 25,1 M |
| CI4 | 29 | 0,7 M |
| CI8 | 13 | 0,8 M |

Côté DC : 8 806 textures, 74,4 M ; surtout RGB565 VQ et SVQ, puis RGB565/ARGB1555/ARGB4444 twiddled,
quelques palettes 4 et 8 bits. Les zones Ep2 testées n'ont **aucune texture non carrée** et pas de
dimension au-delà de 512.

### 7.3 Conversion

| Format GC | Cible DC | Méthode |
|---|---|---|
| CMPR opaque | RGB565 VQ (≥ 16×16) ou SVQ | décoder DXT1, quantifier (codebook 256 entrées de 2×2), twiddler |
| CMPR avec alpha 1 bit | ARGB1555 VQ | idem |
| RGB5A3 | ARGB4444 twiddled (ou ARGB1555 si tout opaque) | conversion par pixel, sans perte pour la partie 4444 |
| CI4 / CI8 | PAL4 / PAL8 twiddled | indices détuilés, palette RGB5A3 → ARGB4444 |
| mipmaps (drapeau 0x08 de `GVRT`) | variantes `_MIP` | régénérer ou recopier les niveaux |

Il faut : un décodeur de tuiles GX (blocs 8×8 de 4×4 pour CMPR), un encodeur VQ (k-moyennes) et le
« twiddle » PVR. **Difficulté moyenne** (algorithmes connus, perte de qualité à surveiller).

### 7.4 Taille VRAM d'une zone

Étalonnage **vérifié** sur Forest 1, présente des deux côtés avec les mêmes textures : DC/GC =
786 720 / 1 348 496 = **0,58** pour la scène, 669 312 / 1 148 864 = **0,58** pour la GSL. Les zones
Ep2 sont estimées avec ce rapport (**supposé**).

| Zone | Scène + GSL (octets texture) | DC réel ou estimé |
|---|---:|---:|
| DC forest01 | 0,79 + 0,67 Mo | **1,46 Mo** (réel) |
| DC cave01 / machine01 | | 1,79 / 1,87 Mo (réel) |
| DC ancient01 / city | | 2,04 / 2,24 Mo (réel) |
| GC jungle01 | 1,41 + 1,37 Mo | ≈ 1,6 Mo |
| GC seabed01 | 1,15 + 1,23 Mo | ≈ 1,4 Mo |
| GC labo | 1,43 + 1,27 Mo | ≈ 1,6 Mo |
| GC ruins01 / space01 | 1,45 + 2,02 / 1,54 + 1,88 Mo | ≈ 2,0 Mo |

Les zones Ep2 restent dans la fourchette des zones DC. Le reste de la VRAM (8 Mo) sert au tampon
d'image, aux joueurs, aux objets et à l'interface. `njSetTextureMemorySize(0x100000)` au démarrage
(`docs/arch/12-rendu.md`) : sens exact de ce paramètre **non établi**.

## 8. Son

### 8.1 Musique ADX

**Vérifié.** Même format CRI ADX : en-tête `80 00`, codage 3, blocs de 18 octets, version 3,
gros-boutiste sur les deux consoles. **23 ADX communs sont identiques à l'octet** (jingles,
22 050 Hz mono).

| | GC | DC |
|---|---|---|
| musiques stéréo | 82 fichiers à **32 000 Hz**, 1 à 44 100 Hz | 34 fichiers à **44 100 Hz** |
| mono 22 050 Hz | 28 | 27 |
| `slbgm_*.afs` | 9 archives (dont jungle, seabed, ruin, space), segments ADX 32 kHz | 5 archives, segments 44,1 kHz |

Conversion : **copie** si le lecteur ADX du DC accepte 32 kHz (**supposé** : CRI décode en logiciel
avec une fréquence libre). Sinon, rééchantillonner et réencoder (×1,38 en taille).

### 8.2 Bruitages

**Vérifié.**
- GC : `sound.bin` (45,9 Mo) est un AFS de 152 entrées, par groupes de quatre (`proj`, `pool`, `sdir`,
  `samp`) : 38 banques **MusyX** (Factor 5). Les `sdir` portent des fréquences de 44 100 Hz. Les
  échantillons sont **supposés** en DSP-ADPCM (format GC habituel).
- DC : 18 banques `SE_*.MLT` (`SMLT`, blocs `SFPW`, `SFPB`…) par zone, pilote `MANATEE.DRV` pour
  l'AICA.

Conversion : décoder le DSP-ADPCM, réencoder en ADPCM Yamaha ou en PCM, construire des banques MLT,
et **remapper les numéros de sons** (macros MusyX contre programmes Manatee). **Difficulté forte.**
Une banque de zone DC fait ~1,8 Mo.

### 8.3 Films

GC : `.sfd` MPEG-1 en flux programme, 640×480 (**vérifié** sur `ult01.sfd`). DC : les cinq
`PSO_OP3600*.SFD` pointent **le même extent** (LBA 56637, 75 388 928 octets) dans la session 1
(**vérifié** dans le listing). Retirer le film libère donc ~72 Mio une seule fois. `MACHINE.ADX` et
`MACHIN_B.ADX` partagent aussi un extent.

## 9. Texte et polices

### 9.1 `TextX.pr2` / `TextX.pr3`

**Vérifié** (déchiffrement et décompression réussis, tailles annoncées exactes) :
- En-tête : taille décompressée et graine, **dans le boutisme natif** (LE DC, BE GC). Le reste est
  chiffré par le chiffrement PSO V2 sur des mots de 32 bits natifs, puis décompressé en PRS (fait
  newserv, recoupé). `TextEnglish.pr2` : 76 756 octets (DC) et 107 616 (GC) après décompression.
- `.pr3` : même enveloppe. Le contenu commence comme un pied REL (0x20, nombre, 1, 0, racine) :
  table des pointeurs du `.pr2` (0x7EA entrées DC, 0xB4C GC).
- Organisation : **DC = 37 collections**, table de racines en fin de fichier. **GC = 44 collections +
  2 claviers**, deux pointeurs en fin de fichier.
- Noms d'objets : **collection 3 sur DC (596 chaînes)**, collection 0 sur GC (831). Descriptions :
  collection 8 sur DC (533), collection 1 sur GC (759). Les techniques sont en collection 0 sur DC.
- Codage : ISO 8859-1 pour l'anglais et les langues européennes, Shift-JIS pour le japonais (fait
  newserv).

Pour ajouter des noms d'objets côté DC : déchiffrer, décompresser, allonger les collections 3 et 8,
réécrire la table des pointeurs, régénérer le `.pr3`, recompresser, rechiffrer. **Difficulté faible**
pour le fichier. **Incertitude** : l'indice de nom vient-il directement de l'identifiant d'objet
(fait newserv pour la V3 : « l'id sert d'index dans la collection 0 ») ? Les tableaux du jeu DC qui
bornent les collections sont à vérifier dans le code.

### 9.2 Polices

`S18all04.fon` (**vérifié**) : bitmap brut, sans en-tête. 647 550 octets DC, 650 880 GC ; 56 octets
diffèrent sur la partie commune. **Copie** possible ; les glyphes en plus du GC sont à examiner.
Textes de boutique : `TextShop*.rel` (GC seulement, REL).

## 10. Objets (armes…)

### 10.1 `ItemPMT.prs`

**Vérifié** (PRS → REL). Les valeurs lues correspondent aux positions annotées par newserv.
- DC : 24 928 octets. Racine de 0x44 : un nombre (0x13) puis 16 pointeurs de tables (armes en
  0x5AFC, armures 0x5A5C…). Arme de **0x18** octets.
- GC : 63 680 octets. Racine de 0x5C : 23 pointeurs (armes en 0xF078…), sans nombre. Arme de
  **0x28** octets. 171 classes d'armes contiguës, 790 armes lues.
- Tables propres au GC (fait newserv) : niveau max des techniques, combinaisons, remappage des sons,
  bonus de techniques, « unwrap », « unsealable », spéciaux à distance. Chaque objet GC a en plus
  `type` et `skin` (modèle et texture, u16) ; armures 0x1C contre 0x18, unités 0x10 contre 0x0C.

Conversion : relire chaque table GC, ne garder que les champs connus du DC, réécrire au format V2 et
reconstruire le REL. **Difficulté moyenne.** Les nouvelles armes demandent aussi du code DC (nombre de
classes, modèles, effets).

### 10.2 Tables de butin, modèles et textures d'objets

- `ItemPT` : 160 REL de 2 528 octets sur GC (variantes `n`, `c`, `l`, `cl`…), 40 entrées brutes de
  2 368 octets sur DC. Structures différentes (**vérifié** pour les tailles seulement).
- `ItemModel.afs` : GJ sur GC (§6.2). `ItemTexture.afs`, `ItemKT.afs` : GVM → PVM (§7).

## 11. Budget disque et mémoire d'une zone Ep2

Base **vérifiée** : tailles des fichiers. Facteurs de conversion **supposés** : textures ×0,58
(§7.4), `n.rel` GJ → `n.rel` + `d.rel` chunk ×0,76 (Forest 1 : 728 768 → 94 176 + 460 000),
`c.rel` ×1,4, GSL ×0,8 (Forest 1 : 1 515 520 → 1 210 368).

| Zone (1re variante, solo) | GC | DC estimé |
|---|---:|---:|
| DC forest01 (réel) : scène 1,46 + GSL 1,21 + placements 0,09 + `SE_FOREST1.MLT` 1,79 | — | 4,6 Mo + musique 15,5 Mo |
| jungle01 : scène 2,67 (textures 1,41, géométrie 1,26) + GSL 2,33 | 5,0 Mo | ≈ 3,8 Mo + bruitages ≈ 1,8 = **≈ 5,6 Mo** |
| seabed01 (3 variantes) : géométrie 6,07 + textures 1,15 + GSL 2,08 | 9,3 Mo | **≈ 10 Mo** avec bruitages |
| labo00 : scène 2,94 + GSL 2,75 | 5,7 Mo | **≈ 6 Mo** avec bruitages |
| musique d'une zone (`slbgm_jungle.afs`) | 14,1 Mo | 14,1 Mo (copie) ou ≈ 19 Mo à 44,1 kHz |

Avec ~24 Mo libres : **une zone avec sa musique, ou trois à quatre zones en réutilisant des musiques
DC**. Le film de la session 1 libérerait ~72 Mio de plus. Les entrées GSL du DC peuvent être
compressées en PRS (champ +0x28, chemin prévu par `TGStream_gsSctLoadFile`, **probable**) : gain
disque possible, aucune entrée ne l'utilise aujourd'hui.

Mémoire centrale (16 Mo) : une GSL GC de zone fait 2,0 à 2,8 Mo contre 1,2 à 2,3 Mo en DC. Les
tampons du DC sont dimensionnés par zone ; leur marge n'est pas mesurée ici (**incertitude**).

## 12. Incertitudes principales

1. Encodage exact des listes d'affichage GJ (formats de sommets, matériaux) : seul un modèle a été
   ouvert à la main.
2. Correspondance des masques de collision GC → DC.
3. Rôle de `bm.bin`, `b.bin`, `i.bin`, `nm.rel` et de la deuxième partie de la racine `fmt2`.
4. Unités des champs `.tam` GC (flottants) contre DC (entiers).
5. Acceptation de l'ADX 32 kHz par le DC ; ADX de la session 1 non lus.
6. Format des échantillons MusyX (supposé DSP-ADPCM) et table des numéros de sons.
7. Ce qui, dans le code DC, borne les collections de texte et les tables d'objets.

## 13. Scripts du brouillon

`../scratch/p141/formats/scripts/` (lancés avec `python3 -I`) :
`extract_dc.py` (extraction de la piste 2), `psofmt.py` (PRS, GSL, AFS, BML, pied REL),
`names.py` et `samecheck.py` (correspondances), `gslx.py` (extraction GSL), `bmlcensus.py`,
`relinfo.py` et `relwords.py` (racines REL, pointeurs), `nrel.py` (sections et type des modèles),
`njwalk.py` (recensement des chunks), `njm.py` (mouvements), `texcensus.py` et `zonetex.py`
(textures), `adxinfo.py`, `pr2.py` (déchiffrement des textes). Résultats intermédiaires dans
`work/`.

## 14. Tableau de synthèse

| Famille | Même format ? | Conversion | Difficulté | Outil à écrire |
|---|---|---|---|---|
| PRS | oui (octets) | aucune | faible | compresseur PRS (newserv en a un) |
| AFS | oui (index LE des deux côtés) | reconstruire avec les entrées converties | faible | packer AFS |
| GSL | oui, champs BE sur GC | permuter l'index, convertir les entrées | faible | packer GSL LE |
| BML | oui, champs BE (sauf mot +8) | permuter l'index, convertir modèles, mouvements, textures | faible (conteneur) | packer BML |
| REL (pied) | oui, BE sur GC | permuter selon un schéma par type | moyenne | convertisseur REL à schémas |
| `e.dat`, `o.dat`, `.evt`, `d.dat` | **identique** (LE) | copie ; renommer ; types Ep2 à gérer dans le code | faible | aucun (renommage) |
| `n.rel` carte | non (`fmt2`, sections 0x34, GJ) | sections 0x3C, séparation `n.rel`/`d.rel`, GJ → chunk | forte | convertisseur de carte |
| `c.rel` | racine oui, faces non | faces indexées → triangles 0x44, masques | moyenne | convertisseur de collision |
| `r.rel` | proche (même racine) | à étudier | moyenne | — |
| `t.rel` | oui (PVR en mots 16 bits inversés) | permutation 16 bits | faible | — |
| `.tam` | non (flottant contre entier) | champ par champ | moyenne | petit convertisseur |
| `.nj` chunk | oui sauf boutisme | permutation guidée (32 bits / 16 bits) | faible | `nj-swap` |
| `.gj` / GJCM | non (propre au GC) | listes GX → bandes chunk, matériaux | forte | `gj2nj` |
| `.njm` | presque (clés d'angle 16 bits sur GC) | élargir les clés, permuter | faible à moyenne | `njm-swap` |
| GVM/GVR → PVM/PVR | non | CMPR → VQ, RGB5A3 → 4444, CI → PAL, twiddle | moyenne | `gvm2pvm` |
| ADX | oui | copie (ou rééchantillonnage 32 → 44,1 kHz) | faible | aucun (ou `ffmpeg` + encodeur ADX) |
| bruitages | non (MusyX/DSP contre MLT/AICA) | décodage, réencodage, banques, remappage | forte | `musyx2mlt` |
| SFD | même famille (MPEG-1) | réencodage si on ajoute un film | moyenne | encodeur Sofdec |
| `.pr2` / `.pr3` | oui (natif), contenu réorganisé | réécrire les collections, rechiffrer | faible | outil texte PR2/PR3 |
| `.fon` | oui (bitmap brut) | copie | faible | — |
| `ItemPMT` | non (V3 contre V2) | réduire les structures, retirer les tables V3 | moyenne | convertisseur ItemPMT |
| `ItemPT` / `ItemRT` | non (tailles différentes) | réécrire par table | moyenne | convertisseur de tables |
