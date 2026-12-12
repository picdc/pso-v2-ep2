# 07 — Convertisseurs de données GC → DC (F1 à F5)

_Phase 141, 2026-12-12. Outils dans `tools/convert/`, Python 3.14, sans dépendance obligatoire
(numpy accélère le VQ s'il est présent). Écrits d'après les fichiers des deux disques et des faits
de newserv ; aucune ligne de newserv n'est reprise._

**Mesuré** : vérifié par un script sur les fichiers (chiffres ci-dessous, rejouables).
**Supposé** : déduit, non vérifié en jeu. Aucun fichier converti n'a encore été essayé dans Flycast.

## 1. Usage

Toujours `python3 -I`, scripts hors de `disc/`, sorties dans `../scratch/` :

```sh
C="python3 -I tools/convert/cli.py"
$C list FICHIER                       # AFS, GSL, BML, GVM, PVM
$C unpack FICHIER DOSSIER             # extrait (entrées décompressées)
$C conv GC.bml DC.BML [--tex-mode auto|tw|vq] [--mips keep|always|never] [--log x.json]
$C conv GC.gsl DC.GSL                 # idem pour .afs, .nj, .njm, .gvm, .gvr
$C tex2png FICHIER DOSSIER            # GVM/GVR/PVM/PVR (ou PRS) -> PNG
$C prs-d / prs-c ENTRÉE SORTIE
$C itempmt GC/ItemPMT.prs DC/ITEMPMT.PRS SORTIE.prs --gc-text GC/TextEnglish.pr2 \
   --dc-text DC/TEXTENGLISH.PR2 --report rapport.json
$C text-dump PR2 PR3 [--col 3]
$C text-set PR2 PR3 SORTIE2 SORTIE3 --col 3 (--index K | --append) --text "NOM"
$C text-add-names PR2 PR3 SORTIE2 SORTIE3 rapport.json   # noms des nouveaux ids (ItemPMT)
```

Tests (chemins des disques en argument, rien n'est écrit dans le dépôt) :

```sh
python3 -I tools/convert/tests/test_roundtrip.py ../scratch/p141/formats/dc/PSO [--gc disc/extract/files]
python3 -I tools/convert/tests/test_convert.py ../scratch/p141/formats/dc/PSO disc/extract/files \
    ../scratch/p141/conv/test_out
```

Le dossier DC est la piste 2 extraite (`../scratch/p141/formats/scripts/extract_dc.py`, voir
[02](02-formats-gc-dc.md) §13).

## 2. Modules

| Module | Rôle |
|---|---|
| `prs.py` | PRS : décompression ; compression LZ77 (chaînes de hachage, un pas d'anticipation) |
| `afs.py`, `gsl.py`, `bml.py` | conteneurs : lecture, écriture, boutisme ; détection du boutisme pour GSL et BML |
| `rel.py` | pied REL et table des pointeurs |
| `nj.py` | Ninja chunk : permutation guidée par l'arbre (objets, modèles, sommets en 32 bits ; polygones en 16 bits), POF0, lecture des bandes |
| `njm.py` | mouvements NMDM et NCAM : clés d'angle 8 → 16 octets, quaternions, caméra, disposition DC ou GC, POF0, échange d'octets |
| `gvr.py` | GVM, GVR, GVPL : décodage de tous les formats GX courants (I4, I8, IA4, IA8, RGB565, RGB5A3, RGBA8, CI4, CI8, CMPR) |
| `pvr.py` | PVM, PVRT : twiddle, VQ/SVQ (avec mipmaps), 16 bits (avec mipmaps), RECT ; encodeur VQ (k-moyennes) |
| `gvm2pvm.py` | choix des cibles et conversion GVM → PVM, GVR → PVR |
| `itempmt.py` | ItemPMT V2 (lecture, écriture) et V3 (lecture) ; conversion V3 → V2 |
| `text.py` | chiffrement PSO V2, `.pr2`/`.pr3` DC (lecture, écriture, édition), lecture `.pr2` GC |
| `auto.py` | conversion selon le contenu, et des conteneurs entiers |
| `png.py` | écriture PNG (zlib) et PSNR |
| `cli.py` | interface commune |

## 3. Formats établis pendant ce lot (mesuré)

- **BML** : 20 BML GC (`pl?nj.bml`) alignent leurs blocs sur 0x800 malgré le drapeau 0x100 ; un BML
  GC (`fe_obj_hira_kage.bml`) est petit-boutiste (reste du DC). Le lecteur détecte les deux cas.
- **Mot +0x24 des entrées BML** : ni le nombre de textures de l'entrée, ni celui de la première, ni
  la somme des précédentes. Gardé tel quel (supposé : indice de texture, valable si l'ordre des
  textures est gardé).
- **NJ** : les pointeurs trouvés en parcourant l'arbre sont exactement ceux de POF0 (198 `.nj` GC,
  126 DC). Les listes de polygones, couleurs de matériau comprises, sont des mots de 16 bits.
- **NJM** : la table POF0 du DC liste aussi les pointeurs nuls de la table des nœuds (487 fichiers
  sur 488 ; `armor_scan.njm` d'`ITEM.BML` les omet). L'aller-retour garde le choix de l'original
  (phase 153). Les angles DC suivent le plus court chemin
  entre deux clés : il faut « déplier » les angles 16 bits, pas seulement étendre le signe
  (4 572 clés identiques sur 4 588 contre 4 557).
- **PVR, mipmaps** : 16 bits : 2 octets de bourrage avant le niveau 1x1. VQ : le premier octet après
  le dictionnaire est le niveau 1x1. SVQ_MIP 32x32 : dictionnaire de 64 entrées. Méthode : PSNR du
  niveau 1 décodé contre le niveau 0 réduit ; pic net (VQ 28,6 dB au bon décalage contre 12 dB à
  côté ; 16 bits 34 à 41 dB contre 10 à 20).
- **PVR, bourrage** : un bloc PVRT de PVM DC fait un multiple de 32 octets, en-tête de 16 compris
  (vrai pour tous les formats relevés). L'écrivain fait de même.
- **PVM** : le DC n'a aucun GBIX dans ses PVM ; drapeaux 0x109 (52 PVM), 0x10F, 0x11F. L'en-tête
  est suivi d'un bourrage de longueur variable, gardé tel quel.
- **GVR** : drapeau 0x01 = mipmaps (188 textures, tailles exactes) ; 0x02 = palette externe (les 26
  CI4/CI8) ; 0x08 : inconnu.
- **Textes DC** : certaines entrées des collections ne sont pas des pointeurs (fin de la collection
  9, collection 12) ; le `.pr3` le dit. Des pointeurs visent le milieu d'une chaîne (suffixe
  partagé). L'id d'un objet est l'indice de son nom : collection 3 sur DC (Saber = 0x4E),
  collection 0 sur GC (Saber = 0x94).
- **`.pr2` GC** : les deux derniers mots sont (claviers, table des 44 collections).
- **`PRIME.PRS`** (DC) n'est pas un flux PRS lisible (chiffré ?). Non traité.

## 4. Validation

### 4.1 Allers-retours sur le disque DC (`test_roundtrip.py`, 43 s)

| Famille | Résultat |
|---|---|
| PRS (`.PRS`) | 24/24 : décompression, compression, relecture identiques ; taille 1,023 fois celle de Sega en moyenne |
| PRS (entrées des BML) | 947/947 relus identiques |
| AFS | 26/26 identiques à l'octet |
| GSL | 15/15 identiques |
| BML | 105/105 identiques (et 293/293 BML GC dans leur boutisme) |
| NJ | 126 `.nj` + 431 `.nj` de BML : LE → BE → LE identiques ; POF0 = pointeurs parcourus (126/126) |
| NJM | 515/515 réécrits identiques, et LE → BE → LE identiques (phase 153 ; avant : 487/488, 27 non pris en charge) : 488 NMDM, 25 NCAM, 2 NMDM 0x2001 |
| PVM | 60/60 + 204 PVM de BML identiques |
| PVRT | 587 textures décodées puis réencodées identiques (TW 159, SVQ 138, VQ 200, TW_MIP 3, SVQ_MIP 20, VQ_MIP 67) ; 20 PAL4 non décodées |
| PR2/PR3 | 6/6 déchiffrés puis rechiffrés identiques ; 5 textes : collections et relocations reconstruites identiques |
| ItemPMT | relu et réécrit identique (24 928 octets) |

### 4.2 Conversions comparées au DC (`test_convert.py`, 15 s)

**NJ** : 122 paires de même nom. Aucune n'est identique : le GC est un réexport. 13 ont la même
taille ; pour elles, tous les octets différents (760) sont dans les listes de polygones, et les 21
modèles ont exactement les mêmes triangles orientés. Sur toutes les paires comparables (332
modèles), 191 modèles ont les mêmes triangles ; 12 137 triangles DC sur 15 214 (80 %) se
retrouvent. Le reste vient de géométries réexportées (sommets réordonnés), pas de la conversion.
Le sens des triangles est toujours le même (comparaisons avec et sans le sens égales).

**NJM** (`bm_ene_bm3_fly_a`, 15 mouvements) : 1 identique, 14 de même taille (même disposition).
Clés d'angle : 4 572 identiques sur 4 588, 4 578 à ±1 près ; positions : écart max 9,5e-7.
Deux nœuds ont un nombre de clés différent (réexport).

**BML** (`bm_ene_bm3_fly_a`) : 17 entrées, mêmes noms et même ordre que le DC ; 97 472 octets
contre 96 672.

**Textures** (PSNR en dB sur RGB ; PNG dans `../scratch/p141/conv/test_out/png/`) :

| Fichier | Converti/GC | Converti/DC | GC/DC | Taille GVM → PVM (DC) |
|---|---:|---:|---:|---|
| `biri_ball` (1 texture) | 38,7 | 33,0 | 34,2 | 2 144 → 2 144 (8 320, DC en 16 bits) |
| `obj_boss2_common` (66) | médiane 35,1, min 24,5 | 33,1 | 34,0 | 749 072 → 491 232 (579 008), 9 s |

La perte de conversion (CMPR → VQ) est du même ordre que l'écart entre les deux versions du jeu.
Contrôle visuel fait sur `ha_u128_domizu000`, `a256_02boss1` et la texture de Gibbles (Ep2) : pas
de défaut visible. Les textures à alpha 1 bit ne se comparent pas sur RGB (couleur des texels
transparents arbitraire : 11,7 dB pour `a256_02boss1al`).

**ItemPMT** (GC V3 → V2, ids et bouche-trous pris au DC) :

- 565 objets communs (même code) ; 170 ont les mêmes valeurs. Les autres diffèrent par l'équilibrage
  V3 (ATA 204 objets, ATP 161, grind 134…).
- 497 communs ont le même nom ; 67 non : orthographe (GOD'S/GODS…), et surtout la **classe d'outils
  0x0E réorganisée** (DC : badges, cartes ; GC : Berill Photon, amplificateurs) et des anneaux
  devenus « Barrier ». Même code, objet différent : à trancher avant tout usage.
- Bornes DC appliquées : classes d'armes 0x89 à 0xAA retirées (34 classes, dont MUSASHI, YAMATO…) ;
  classes d'outils 0x10 à 0x18 retirées (9) ; 207 objets au total.
- 109 nouveaux ids (0x254 et suivants), noms ajoutés à la collection 3 par `text-add-names`
  (596 → 705 entrées, relu identique).
- **Taille : 37 344 octets, le tampon DC fait 0x6800 (26 624)** : ne tient pas. Ids jusqu'à 0x2C0,
  au-delà du dernier id d'étoiles du DC (0x215). Tables V3 retirées : niveaux max des techniques,
  combinaisons, remappage des sons, bonus de techniques, emballages, objets non scellables, spéciaux
  à distance. Portées : 0x89 + 6 entrées de fin, comme le DC ; les 6 de fin GC diffèrent du DC sur
  une valeur. `shield_effect` : 82 entrées GC pour 135 boucliers.

Ces points sont **signalés, pas corrigés** : agrandir le tampon (8C1583D4 `item_pmt_load`), la borne
0x88 des armes et la table des étoiles est un travail de code DC (O1).

### 4.3 NJM : types 0x2001, 0x2005 et NCAM (phase 153, mesuré)

**Ce qu'est 0x2001.** Le mot de type de NJS_MOTION a un bit par élément. 0x2000 = quaternion. Lu dans
le lecteur de mouvement du DC : `motion_player_set_track_evaluators` (8C0C4854) met l'évaluateur
de quaternion (8C0C3F30) à la place des angles quand le bit 0x2000 est là ;
`motion_key_interp_quaternion` (8C0C3F78) lit des clés de 0x14 octets (trame u32, 4 flottants) et
fait un `njQuaternionEx`. Donc **0x2001 = position + quaternion**, 0x2005 = position + quaternion +
échelle. L'ordre des emplacements de la table des nœuds est position, rotation (angles ou
quaternion), échelle (ordre des évaluateurs 0x30, 0x34/0x3C, 0x38) ; vérifié sur 0x2005 (la 2e
piste a des quaternions de norme 1). Les clés de quaternion font 20 octets aussi sur GC : rien à
élargir, seulement le boutisme.

**NCAM.** Bloc IFF d'un mouvement de caméra : le même NJS_MOTION (0xC), type 0x1C1 (position,
cible 0x40, roulis 0x80, angle de vue 0x100), interpolation 4. Clés : 16 octets (position, cible),
8 octets (roulis, angle : trame u32 + angle s32). Même disposition que NMDM sur DC. Aucun NCAM sur
le disque GC.

| Recensement | DC | GC |
|---|---:|---:|
| NMDM 0x3 / 0x7 (dont spline 0x42) | 1 166 / 273 | 3 774 / 761 |
| NMDM 0x2001 | 2 (Dark Falz) | 14 (`tobira`, dauphins de Seabed, lobby) |
| NMDM 0x2005 | 0 | 2 (fauteuils du lobby) |
| NCAM 0x1C1 | 25 (caméras de boss et de cinématiques) | 0 |

Occurrences (fichiers seuls, BML, BML des GSL). Les 17 NMDM petit-boutistes du GC (restes DC) sont
comptés avec les GC.

**Allers-retours** (`rt_njm.py` du brouillon `../scratch/p153/`, et `test_roundtrip.py --gc`) :
relu puis réécrit dans son format, échange d'octets aller et retour, conversion GC → DC relue :
**identiques à l'octet sur tous les cas** (DC 1 466, GC 4 551 ; 9 102 occurrences GC dans le test,
BML comptés seuls et dans les GSL). Les sorties GC → DC des types déjà pris en charge sont
identiques à l'octet à celles d'avant (4 518 sur 4 518).

Les GSL `gsl_jungle01`, `gsl_seabed01`, `gsl_seabed02` se convertissent sans erreur (mesuré,
`../scratch/p153/gsl/`).

## 5. Choix de conversion

- Textures, mode `auto` : RGB565 si opaque, ARGB1555 si alpha 0/255, ARGB4444 sinon ; CMPR carré
  → VQ (SVQ jusqu'à 64, VQ_MIP/SVQ_MIP si mipmaps) ; RGB5A3 et CI → 16 bits twiddlé ; non carré →
  RECT_TW sans mipmaps. `--mips always` régénère des mipmaps (le DC en met sur 62 des 66 textures
  d'`OBJ_BOSS2_COMMON`, le GC sur 2).
- CI4/CI8 : décodées avec leur palette GVPL puis passées en 16 bits ; sans palette, niveaux de gris
  (signalé). Pas de PVP produit.
- Conteneurs : sortie DC (AFS à index de 0x80000 sans table de noms, GSL et BML LE) ; `.gvm` →
  `.pvm` dans les noms de GSL. Les entrées PRS sont recompressées.
- GJ (GJCM/GJTL) : convertis en chunk depuis F6 ([08](08-gj.md)). REL, `.bin` : recopiés tels quels et signalés (`unsupported` ou `copy` dans le
  journal). Un REL GC reste gros-boutiste : il faut un schéma par type (F7).

## 6. Limites

- Pas d'essai en jeu (Flycast) : la lecture par le DC des sorties est **supposée** d'après le format.
- `nj` : seuls les blocs NJCM, NJTL, POF0 ; les modèles « basic » (NJBM) ne sont pas traités
  (aucun vu). Opcodes de sommets 32 à 50, polygones 0 à 75.
- `njm` : position, angles, quaternion, échelle, vecteur, caméra (cible, roulis, angle). Pas de
  formes (sommets 0x10, normales 0x20) ni de lumières (0x200 et plus) : aucun sur les disques.
  Roulis et angle de vue sur GC : format supposé identique au DC (aucun NCAM GC).
- `pvr` : PAL4/PAL8 non décodés ; YUV422, BUMP non pris en charge ; SVQ_MIP seulement en 32x32
  (seule taille observée) ; encodeur VQ : 12 itérations de k-moyennes, ≈ 1 s par texture 256x256
  avec numpy, très lent sans numpy.
- ItemPMT : ItemPT et ItemRT ne sont **pas** convertis (structures différentes, non étudiées ici).
- Textes : seul le `.pr2` DC est écrit. La lecture GC ne sert qu'à récupérer des noms. Les
  descriptions (collection 8) des nouveaux objets ne sont pas ajoutées. Les bornes du code DC sur
  les collections restent à vérifier.
- PRS : la compression n'est pas celle de Sega (fichiers différents, relecture identique).

## 7. Ce qui reste

- **F6 `gj2nj`** : listes d'affichage GX → bandes chunk ; 296 des 303 modèles d'objets et toute la
  géométrie des cartes. Le décodeur de bandes (`nj.strip_triangles`) et le comparateur de triangles
  des tests serviront à le valider.
- **F7 cartes** : `n.rel` (sections 0x34 → 0x3C, `d.rel`), `c.rel` (faces indexées → triangles
  0x44), `.tam` ; le module `rel.py` fournit le pied et la table des pointeurs.
- **F8 bruitages** : MusyX → MLT.
- ItemPT/ItemRT ; palettes PVP ; patch DC du tampon ItemPMT et des bornes (O1).
