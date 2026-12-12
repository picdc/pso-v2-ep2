# 11 — Étude : la différence de RAM est-elle un vrai obstacle au portage de l'Ep2 sur DC ?

_Phase 151 (étude, aucune image construite), 2026-12-12. Question de l'utilisateur : « regarde si la
différence de RAM pourrait avoir un vrai impact »._

Légende : **mesuré** = lu dans le code (DC décompilé, C GC hors dépôt), dans un vidage RAM, sur les
disques, ou produit par nos convertisseurs ; **supposé** = déduit, non vérifié en jeu.
Scripts : `tools/study/` (texte, chemins en argument, `python3 -I`). Brouillon : `../scratch/p151/`.

## 0. Verdict

- La RAM **compte**, mais elle ne **bloque** qu'une famille : les **Fonds marins** (Seabed). Leur
  géométrie dépasse le budget de zone du DC d'environ 0,7 à 0,9 Mo (mesuré sur la conversion).
- Toutes les autres zones Ep2 tiennent dans le tas DC **sans l'extension** de 512 Kio, avec 0,3 à
  1,1 Mo de marge. Mais Jungle Est, Jungle Nord, Côte et Olga Flow dépassent la plus grosse zone DC
  actuelle (3,26 Mo) de 0,5 à 0,7 Mo : terrain jamais essayé par le jeu d'origine.
- **Avec** la réserve de 512 Kio de l'extension (docs/dc/247), ces quatre zones passent à 0 ou en
  dessous. Leviers chiffrés au §7 : de quoi regagner 0,5 à 2 Mo.
- La **VRAM** n'est pas un problème (toutes les zones Ep2 ≤ 2,4 Mo de textures pour 2,95 Mo libres).
- La **RAM son** est **coûteuse** : les banques Ep2 font 1,0 à 2,3 Mo à 22 kHz pour ~0,87 Mo de place.
  Il faut du 11 kHz partout et un tri des sons pour Olga Flow et la Tour.
- Les **tableaux fixes** (placements, objets) tiennent. Le **code** Ep2 (~0,2 à 0,3 Mo SH-4) tient
  dans l'extension.

| Ressource | Verdict | Pour quoi |
|---|---|---|
| Tas principal (syMalloc) | **bloquant** pour Seabed ; **coûteux** pour Jungle N/E, Côte, Olga Flow si l'extension reste à 512 Kio ; **négligeable** ailleurs | géométrie Seabed ; tampon `d.rel` ; modèles GJ → NJ plus gros (×1,2 à ×1,5) |
| VRAM (textures) | **négligeable** | marge ≥ 0,54 Mo partout |
| RAM son (AICA) | **coûteux** | 11 kHz et tri des sons ; Olga Flow et Tour : tri obligatoire |
| `obj_heap`, placements | **négligeable** | marges mesurées ≥ 25 % |
| Code Ep2 | **négligeable** si l'extension suffit ; sinon chargement par zone | ~0,19 Mo SH-4 pour ennemis, boss, objets |
| 4 joueurs en écran partagé | **coûteux** (hors périmètre conseillé) | le GC lui-même charge des cartes et textures allégées |

### Mise à jour (phase 153, 2026-12-12)

L'estimateur de compilation `d.rel` surestimait (chaque entrée statique n'est compilée qu'une fois, et des
sections partagent leurs listes) ; corrigé, il tombe juste à l'octet sur 5 vidages (docs/09 §10). Les GSL
`jungle01` et `seabed01/02` se convertissent maintenant (mouvements NJM 0x2001). Tas remesuré (tampon `d.rel`
borné à 1 Mo), en Mo :

| Zone | Avant | Après | Marge avec la réserve de l'extension |
|---|---:|---:|---:|
| Seabed haut / bas | 5,16* / 4,99* | 4,43 / 4,21 | −0,70 / −0,48 |
| jungle01 | 3,19* | 3,17 | +0,55 |
| Temple α/β | 3,32 / 3,33 | 2,94 / 2,94 | +0,78 |
| Vaisseau α/β | 3,47 / 3,48 | 2,93 / 2,91 | +0,80 / +0,82 |
| Tour (jungle07) | 3,01 | 2,18 | +1,55 |

`*` : estimé avant la correction. Les autres zones ne changent pas. **Seabed reste la seule famille au-dessus du
budget**, de 0,5 à 0,7 Mo avec la réserve de l'extension : un levier du §7 suffit (modèles d'ennemis par étage,
ou géométrie `nm.rel`, −21 %). Première zone portée (phase 152, jungle04) : 3,11 Mo mesurés sur l'image, marge
0,62 Mo avec la réserve (`docs/dc/255-zone-ep2-1.md`).

## 1. Matériel et usage réel de chaque mémoire

| | GameCube (mesuré dans PsoV3.dol) | Dreamcast (mesuré dans le code DC) |
|---|---|---|
| RAM principale | 24 Mio 1T-SRAM : exe, tas **et textures** | 16 Mio : exe, tas, tampons Ninja |
| Mémoire de textures | dans la RAM principale : tas dédié de 0x518000 (5,09 Mio) | VRAM 8 Mio : **4 Mio libres** pour les textures après tampons d'image et tampons du TA (`_nj_tex_max_free_size` = 0x400000, 8C58CAC8, 23 vidages) |
| Tampons d'image | 2 XFB 640 × 574 × 2 = 2 × 734 720 o en RAM principale ; EFB 2 Mo embarqué | en VRAM (640 × 480 RGB565, 2 surfaces) |
| Mémoire auxiliaire | ARAM 16 Mio : son **et données du jeu** (§3.2) | aucune |
| RAM son | (dans l'ARAM : 12 Mio réservés à MusyX) | AICA 2 Mio, banque de zone + pilote |

Les textures n'occupent pas la RAM principale du DC (VRAM à part). À l'inverse, le GC paie ses
textures et ses XFB sur ses 24 Mio. À la fin, le **tas de données** est presque le même des deux
côtés (§3.3).

## 2. Budget DC (mesuré)

### 2.1 Carte mémoire

Sources : `decomp/symbols/memory-map.csv`, `decomp/docs/arch/10-moteur.md`, globales `_B_BGN`, `_BSG_END`.

| Zone | Adresses | Octets |
|---|---|---:|
| système, IP.BIN, vecteurs | 8C000000..8C010000 | 65 536 |
| pile (marquée « SEGA ») | 8C00C000..8C00F400 | 13 312 |
| code du jeu | 8C010000..8C26C140 | 2 474 304 |
| vtables, initialiseurs | 8C26C140..8C28FB30 | 145 904 |
| données du jeu | 8C28FB30..8C34D000 | 775 376 |
| SDK (code et données) | 8C34D000..8C418C84 | 834 692 |
| `.bss` (jeu + SDK) | 8C419060..8C5DDC00 | 1 854 368 |
| **tas syMalloc** | 8C5DDC20..8D000000 | **10 626 016** |
| dont réserve de l'extension (docs/dc/247) | 8CF80000..8D000000 | 524 288 |

`system_init` (8C03071C) : `syMallocInit(0x8C5DDC20, 0xA223E0)`. Allocateur K&R du SDK, unités de
32 octets, en-tête de 32 octets, découpe par le haut du premier bloc libre (`syMalloc_default_malloc`
8C379C6A, lu dans `decomp/build/src/sdk/shinobi.c`). Dans le tas : `obj_heap` (0x60000, objets
`TObject`), `alt_heap` (0x10000), tas du lecteur asynchrone (0x4000).

### 2.2 Occupation du tas dans les vidages

Méthode : `tools/study/dc_heap.py` parcourt les blocs physiques du tas (en-têtes `{next, units}`) et
la liste libre (sentinelle `sygMallocBase` 8C57820C). Le parcours couvre tout le tas sans trou dans
les 23 vidages. **Prudence** : 22 vidages viennent d'un serveur newserv avec patchs (code modifié) ;
on ne lit ici que l'occupation, pas le code. Tous sont **en ligne**. Aucun vidage en Ruines ni en boss.

| Vidage | Étage | Tas pris | Libre (1 bloc) | `obj_heap` libre / 0x60000 | VRAM textures libre / 4 Mio |
|---|---|---:|---:|---:|---:|
| `pso-ram.bin` (vierge) | 0 Ville | 7 722 304 | 2 903 712 | 328 104 | 1 140 256 |
| `pso-ram-nol-INIT.bin` | 1 Forêt 1 | 8 335 872 | 2 290 144 | 233 624 | 1 463 616 |
| 10 autres vidages en Forêt 1 | 1 | 8 335 200 à 8 336 864 | 2 289 152 à 2 290 816 | 229 624 à 240 584 | 1 459 392 à 1 463 616 |
| `pso-ram-nol-dead-plain.bin` | 3 Caves 1, variante 1 | 8 874 336 | 1 751 680 | 214 648 | 1 288 224 |
| 4 autres vidages en Caves 1 | 3 | 8 855 200 à 8 895 776 | 1 730 240 à 1 770 816 | 213 960 à 216 808 | 1 288 224 |

La VRAM libre est lue comme le fait `kmiFBgetfreemem` (8C3BF980) : listes Kamui 8C4107F8..8C410820
(`vram_free` dans `dc_heap.py`). Plus grand bloc VRAM libre en Forêt 1 : 731 136 octets.

### 2.3 Ce qui occupe le tas en permanence

`tools/study/dc_heap_refs.py` nomme les blocs par les globales qui pointent sur leur début.
Partie fixe de Forêt 1 (en ligne) : **6 374 898 octets** (§2.4). Ses plus gros blocs :

| Bloc | Octets | Nom (globale) | Remarque |
|---|---:|---|---|
| 8CB3D680 | 1 886 816 | `PlyMotionData` (pr2 déchiffré et décompressé : 1 886 772 o, vérifié) | **sur GC : en ARAM** |
| 8CE78660 | 836 384 | tampon de sommets Ninja | `njInitVertexBuffer(-4, 0, 0x2C000, 0, 0x7000)` : (0x33064 × 4 + 0x160) + en-tête |
| 8CD87060 | 649 248 | `font_file_data` | police |
| 8CF9FFA0 | 393 248 | `obj_heap` | 0x60000 |
| 8CE383C0 | 262 176 | `bml_tmp_buffer` | lecture des BML et petits fichiers |
| 8CF4C2C0 | 262 176 | `nj_texture_buffer` | `njInitTextureBuffer` |
| 8CACF100 | 202 400 | `map_object_sets` | 0xBA0 entrées, tous étages ; **sur GC : en ARAM** |
| 8CD0A0E0 | 152 608 | `pl_model_pool` | modèles des joueurs |
| 8CA81240 | 131 104 | `demo_record_buffer` | enregistrement de démo |
| 8CD67040 | 131 104 | `font_texture_data` | |
| 8CAB59A0 | 104 288 | `map_enemy_sets` | 0x5A8 entrées ; **sur GC : en ARAM** |
| autres (≈ 300 blocs) | ≈ 1 360 000 | objets, PNJ, effets, VMU… | |

### 2.4 Modèle d'une zone et étalonnage

`tools/study/zone_model.py dc` calcule, pour chaque zone DC et sa variante la plus lourde :
tas = fichiers de carte gardés (`n.rel`, `c.rel`, `t.rel`, `r.rel`, `.tam`, ciel) + tampon `d.rel`
(`area_direct_compile_buffer_sizes` 8C28FC28) + contenu « tas » de la GSL de zone
(`tools/study/gsl_census.py` : modèles BML, `.rel`, `.bin`) + fichiers de boss.

Étalonnage sur les vidages (partie fixe F = tas pris − tas de zone) :

| Vidage | Tas pris | Tas de zone (modèle) | F |
|---|---:|---:|---:|
| Forêt 1 | 8 335 872 | 1 960 974 | 6 374 898 |
| Caves 1, variante 1 | 8 874 336 | 2 529 738 | 6 344 598 |

Écart 30 Ko (0,5 %) : le modèle tient. Le DC charge donc toute sa GSL de zone. On retient
F = 6 374 898 (en ligne, terrain). En ville, F = 5 589 686 (moins d'objets communs).

**Budget de zone** (terrain, en ligne, mesuré) :

- sans extension : Z = 10 626 016 − 6 374 898 = **4 251 118 octets (4,25 Mo)** ;
- avec la réserve de 512 Kio : **3 726 830 octets (3,73 Mo)**.

Pointe de chargement (lu dans `scene_load_area_files` 8C03096C et `area_*_init`) : la carte se
charge **avant** les modèles de la GSL. Le `d.rel` est lu en entier dans un `syMalloc` pendant sa
compilation (`scene_load_d_rel`, `TScene.c`), puis rendu. Un PVM de plus de 0x40000 aussi
(`LoadPvmFileTls` 8C1188F0, supposé pour le PVM de carte). Deuxième contrainte : carte + tampon
`d.rel` + pointe ≤ Z. La banque de sons (≤ 2 Mo) est lue avant tout le reste : sans effet.

### 2.5 Zones du DC

Sortie de `zone_model.py dc` (octets ; « pic » = pointe passagère) :

| Zone | Variante | Carte | Tampon `d.rel` | GSL / boss | **Tas** | Pic | VRAM |
|---|---|---:|---:|---:|---:|---:|---:|
| CITY | CITY00_00 | 179 968 | 602 144 | 1 350 506 | 2 132 618 | 1 075 552 | 2 224 320 |
| FOREST01 | — | 216 288 | 938 016 | 806 670 | 1 960 974 | 753 856 | 1 488 400 |
| FOREST02 | — | 157 504 | 987 168 | 1 017 866 | 2 162 538 | 855 584 | 1 754 656 |
| CAVE1 | 01_05 | 992 672 | 589 856 | 1 282 506 | 2 865 034 | 910 080 | 1 789 024 |
| CAVE2 | 02_00 | 592 032 | 622 624 | 1 019 354 | 2 234 010 | 943 712 | 1 930 912 |
| CAVE3 | 03_00 | 573 312 | 1 272 608 | 1 358 110 | 3 204 030 | 813 568 | 1 925 152 |
| MACHINE1 | 01_00 | 512 416 | 1 130 528 | 718 030 | 2 360 974 | 992 896 | 1 863 176 |
| MACHINE2 | 02_00 | 420 160 | 1 114 144 | 730 986 | 2 265 290 | 1 028 352 | 1 917 048 |
| ANCIENT1 | 01_00 | 685 728 | 741 408 | 928 818 | 2 355 954 | 729 920 | 2 045 616 |
| ANCIENT2 | 02_00 | 798 368 | 1 048 608 | 990 470 | 2 837 446 | 693 184 | 2 028 656 |
| ANCIENT3 | 03_01 | 813 984 | 1 048 608 | 1 082 974 | 2 945 566 | 959 904 | 2 373 264 |
| BOSS01 Dragon | — | 16 192 | 106 528 | 1 320 776 | 1 443 496 | 284 224 | 555 568 |
| BOSS02 De Rol Le | — | 14 592 | 1 048 608 | 1 152 512 | 2 215 712 | 32 064 | 733 472 |
| BOSS03 Vol Opt | — | 42 912 | 1 048 608 | 259 964 | 1 351 484 | 325 472 | 991 320 |
| BOSS04 Dark Falz | — | 140 736 | 344 096 | 1 712 112 | 2 196 944 | 832 064 | 2 485 488 |
| VERSUS1 (Temple) | VS01_01 | 711 232 | 1 277 984 | 1 272 394 | **3 261 610** | 1 021 280 | 2 120 064 |
| VERSUS2 (Vaisseau) | VS02_02 | 640 192 | 1 277 984 | 1 244 842 | 3 163 018 | 1 172 224 | 2 426 592 |

- Plus grosse zone DC : **VERSUS1, 3,26 Mo** ; en aventure : **CAVE3, 3,20 Mo**.
- Marge du DC sur sa pire zone : 0,99 Mo sans extension, **0,47 Mo avec**.
- **Supposé à vérifier** : la pire pointe DC (VERSUS1 : 0,71 + 1,28 + 1,02 = 3,01 Mo) reste sous
  3,73 Mo. L'extension ne casse donc aucune zone d'origine d'après ce modèle.
- Les placements (`map_*_sets`) sont chargés pour tous les étages au début de la partie : ils sont
  dans F, pas dans la zone.

### 2.6 VRAM

- **Mesuré** : 4 194 304 octets libres au démarrage. Utilisés en Forêt 1 : 2 730 688 ; modèle de la
  zone : 1 488 400. Partie commune (joueurs, interface, objets, police) : **1 242 288** (1 117 056 en
  Caves 1). Budget de textures de zone : **V = 2 952 016 octets (2,95 Mo)**.
- Plus grosse zone DC : Dark Falz 2,49 Mo, VERSUS2 2,43 Mo. Marge ≥ 0,47 Mo.
- Fragmentation : plus grand bloc libre 731 136 en Forêt 1, 642 048 en Caves 1. Une seule texture
  Ep2 ne dépasse pas 512 × 512 (docs/02 §7.2) : sans risque.

### 2.7 RAM son

`tools/study/sound_budget.py` (MLT du disque, `mlt.py`). Partie commune (pilote, DSP, banques 0, 1,
2, 5) : 1 189 536 à 1 230 944 octets en terrain (1 547 136 en ville). Place pour les banques de
zone 3 et 4 jusqu'à 0x200000 : **866 208 à 907 616 octets** (fin de RAM son supposée libre,
docs/10 §6). Banques de zone DC actuelles : 244 704 (De Rol Le) à 812 544 (VERSUS1).

**Correction (phase 154, mesuré ; `docs/dc/256-ennemis-ep2-2.md` §5).** La fin de la RAM son n'est pas libre :
les anneaux de flux ADX prennent 0x1EBEC0..0x1FFFC0 (5 × 0x4000, dans les 23 vidages). Place réelle pour les banques
de zone : 82 240 octets de moins que ci-dessus, soit **783 968 à 825 376 octets**. La plus haute MLT du disque finit
544 octets sous le premier anneau.

## 3. Budget GC (mesuré)

### 3.1 Carte mémoire

`tools/study/gc_layout.py` (sections du DOL, rendermode 804808C0 ; le reste suit l'init 8000FB58).

| Zone | Adresses | Octets |
|---|---|---:|
| texte (jeu + SDK) | 8000C000.., 8000F740.. | 4 349 856 |
| données | 7 sections | 887 072 |
| `.bss` | 804FEFE0.. | 910 468 |
| 2 XFB (640 × 574) | 805EF480..80756080 | 1 469 440 |
| FIFO GX | 80756080..80796080 | 262 144 |
| **tas de textures** | 807960A0..80CAE0A0 | **5 341 184** (`OSCreateHeap` 803DBB04 ; tailles par 803D9C4C) |
| **tas `xmalloc`** | 80CAE0A0..81700000 | **10 821 472** (`OSCreateHeap` 803DD2F4) |
| au-dessus de 0x81700000 | — | ArenaHi de l'amorce (0x81700000 par défaut dans `OSInit`) |

- Exe + `.bss` : GC 6 147 396 octets, DC 6 085 664. Quasi égaux.
- `obj_heap` GC : 0x7A000 (499 712) ; `alt_heap` 0x17000 (`init_main_task__9TMainTaskFv` 8022xxxx).
  Le DC a 0x60000 et 0x10000, avec des objets plus gros (`TObject` 0x20 contre 0x1C, docs/03 §3).

### 3.2 ARAM : le GC y range aussi des données

Allocateur ARAM 8037DCB4 (pile simple). Appelants du jeu (C décompilé, hors dépôt) :

| Appelant | Octets | Contenu |
|---|---:|---|
| init du son (8022xxxx) | 12 582 912 | échantillons MusyX (`803B9644(…, 0xC00000)`) |
| 8020DDBC | 1 048 576 | placements par étage (entrées 0x44 et 0x48), rapatriés par 8001D718 |
| 802A7538 | 1 491 904 | **`PlyMotionData.rlc`**, lu par morceaux (802A74C4 → 8001D550) |
| 8025E31C | 686 080 | `Ask_n.dic` (dictionnaire de saisie) |
| 8032C5B0 | 524 288 | tampon de sauvegarde générique |

Le GC sort donc de sa RAM principale ce que le DC garde dans son tas : mouvements des joueurs
(1,89 Mo sur DC) et placements (0,31 Mo sur DC).

### 3.3 Comparaison des tas de données

| | GC | DC |
|---|---:|---:|
| tas général | 10,82 Mo | 10,63 Mo (10,10 avec l'extension) |
| y vivent aussi | — | `PlyMotionData` 1,89 Mo, sommets Ninja 0,84 Mo, placements 0,31 Mo |
| textures | tas à part, 5,34 Mo | VRAM à part, 4,19 Mo |
| son | 12 Mo d'ARAM | 2 Mo (≈ 0,87 Mo pour la zone) |

À taille de zone égale, le GC a donc ~2,5 à 3 Mo de plus pour une zone (supposé : la partie fixe du
GC n'est pas mesurée, faute de vidage GC). Les zones Ep2 ont été faites pour ce budget.

### 3.4 Code de l'Ep2

`analysis/gc-classes-propres.tsv` (classes GC sans équivalent DC, octets PPC propres) ; rapport
PPC/SH-4 de 1,57 mesuré par l'apparieur (docs/06).

| Groupe | Classes | PPC | SH-4 estimé |
|---|---:|---:|---:|
| ennemis Ep2 | 39 | 100 188 | ~64 000 |
| boss 5 à 8 | 67 | 118 080 | ~75 000 |
| objets de carte | 73 | 83 524 | ~53 000 |
| interface | 110 | 118 756 | ~76 000 |
| autres | 38 | 39 004 | ~25 000 |

Mesure réelle : Dolmolm, 8 408 octets PPC avec ses aides (docs/dc/250). Ennemis + boss + objets
≈ 0,19 Mo SH-4 : ils tiennent dans les 511 Kio de l'extension, avec les tables de données (supposé).

## 4. Zones Ep2 converties

### 4.1 Méthode

- Cartes : `cli.py map` sur les 36 cartes Ep2 (`../scratch/p151/conv_maps.sh`), puis avec
  `--budget 0x100000` (`conv_maps_budget.sh`) : le tampon `d.rel` est borné à 1 Mo (taille des
  tampons DC de BOSS02/03, ANCIENT2/3), le surplus reste dans `n.rel` en dessin Easy.
- GSL : `cli.py conv` sur les GSL de zone (`conv_gsl.sh`). Échec du convertisseur sur
  `gsl_jungle01`, `gsl_seabed01`, `gsl_seabed02` (mouvement NJM de type 0x2001 non pris en charge).
  Pour elles : taille GC × rapport mesuré (tas ×1,3 ; textures ×0,665 ; Jungle 01 = GSL Jungle 02
  convertie, même contenu). Marquées * ci-dessous.
- Boss : `cli.py conv` sur les BML et GVM des boss (`../scratch/p151/boss/`).
- Mesure : `zone_model.py conv`, variante la plus lourde.

Étalonnage du convertisseur sur les GSL Ep1 (GC converti contre DC d'origine, tas) : forêt 1
837 390 / 806 670, Caves 1 1 275 562 / 1 282 506, Ruines 1 940 934 / 928 818, ville 1 429 290 /
1 350 506. **Écart −4 % à +6 %**. Textures : +3 à +24 % (encodeur VQ moins serré).

Facteur GC → DC des modèles de boss (GJ → chunk) : Gryphon ×1,49, Olga Flow ×1,32, Gol Dragon ×1,52.

### 4.2 Le tampon `d.rel`

Sans borne, la compilation directe demande (estimateur de `maps.py`, vérifié à l'octet sur la ville) :

| Carte | Triangles | Statiques `d.rel` | Compilation |
|---|---:|---:|---:|
| jungle01_00 | 38 790 | 112 | 807 136 |
| jungle02 / 03 | 50 935 / 52 935 | 238 / 106 | 1 509 376 / 1 539 168 |
| jungle05 (= jungle06) | 48 215 | 403 | 1 968 192 |
| jungle07 | 13 594 | 1 126 | 3 020 352 |
| labo00 | 38 846 | 172 | 1 904 896 |
| ruins01_01 / space01_01 | 21 075 / 15 766 | 449 / 700 | 2 527 040 / 2 663 008 |
| **seabed01_00** | **59 428** | **1 245** | **10 067 552** |
| DC : plus grand tampon | — | — | 1 277 952 (VERSUS) |

Le tampon le plus grand du DC est 1,28 Mo. Il faut donc borner. Attention : sur `MAP_CAVE01_05` du
DC, l'estimateur donne 2 913 280 pour un tampon de 589 824 : il surestime certains contenus. Les
chiffres bornés ci-dessous sont donc des **majorants**.

### 4.3 Résultat par zone (tampon `d.rel` borné à 1 Mo)

Numéros de zone GC (table de création 804991A8, GSL 8049CF08). Les noms usuels sont **supposés**
(nombre d'ennemis et de variantes ; jungle06 a la géométrie de jungle05) : jungle01 = CCA (docs/09
l'appelait « Jungle Nord »), 02 Jungle Nord, 03 Jungle Est, 04 Montagne, 05 Côte, 06 Côte de nuit,
07 Tour.

Budgets (§2) : tas Z = 4,25 Mo (3,73 avec l'extension) ; VRAM V = 2,95 Mo ; son ≈ 0,87 Mo.

| Zone | Nom | Tas (Mo) | Marge Z | Marge avec ext. | Pic carte | VRAM | Son 22 kHz / 11 kHz |
|---|---|---:|---:|---:|---:|---:|---|
| 0x12 | Labo (ville) | 3,39 | +0,86 | +0,34 | 2,69 | 1,97 | 0,12 / 0,06 |
| 0x13 | Temple α | 3,32 | +0,93 | +0,41 | 3,24 | 2,40 | 1,00 / 0,50 |
| 0x14 | Temple β | 3,33 | +0,92 | +0,39 | 3,25 | 2,42 | idem |
| 0x15 | Vaisseau α | 3,47 | +0,78 | +0,25 | 2,79 | 2,07 | 1,14 / 0,57 |
| 0x16 | Vaisseau β | 3,48 | +0,77 | +0,25 | 2,79 | 2,08 | idem |
| 0x17 | jungle01 (CCA) | 3,19* | +1,07 | +0,54 | 2,21 | 1,73* | 1,23 / 0,62 (jeu commun 0x17–0x1B) |
| 0x18 | jungle02 | 3,76 | +0,49 | **−0,03** | 2,66 | 1,61 | idem |
| 0x19 | jungle03 | **3,98** | +0,27 | **−0,26** | 2,81 | 1,53 | idem |
| 0x1A | jungle04 | 3,31 | +0,94 | +0,41 | 2,16 | 1,53 | idem |
| 0x1B | jungle05 | 3,78 | +0,47 | **−0,05** | 2,79 | 1,71 | idem |
| 0x1C | Seabed haut | **5,16*** | **−0,91** | **−1,43** | **4,20** | 1,51* | 1,15 / 0,58 |
| 0x1D | Seabed bas | **4,99*** | **−0,74** | **−1,27** | 4,03 | 1,51* | idem |
| 0x1E | Gal Gryphon | 3,00 | +1,25 | +0,73 | 1,63 | 0,93 | 0,57 / 0,29 |
| 0x1F | Olga Flow | 3,72 | +0,53 | +0,00 | 1,57 | 1,21 | **2,26 / 1,13** |
| 0x20 | Barba Ray | 1,34 | +2,91 | +2,39 | 0,37 | 1,38 | 0,38 / 0,19 |
| 0x21 | Gol Dragon | 2,30 | +1,95 | +1,42 | 1,21 | 0,85 | 0,49 / 0,25 |
| 0x22 | jungle06 (Côte de nuit) | 3,23 | +1,02 | +0,49 | 2,79 | 1,48 | 0,93 / 0,47 |
| 0x23 | jungle07 (Tour) | 3,01 | +1,24 | +0,72 | 2,17 | 1,49 | **1,58 / 0,79** |

Détail (octets) : `../scratch/p151/zones-ep2-b1M.tsv` ; sans borne : `zones-ep2-nobudget.tsv`.

- Son : estimation = durée des échantillons distincts des banques 3, 4, 6 × fréquence / 2 (ADPCM
  4 bits). Étalonnage sur les jeux Ep1 : banques DC réelles = 0,7 à 1,1 × l'estimation à 22 kHz.
- Le Labo est une ville : sa partie fixe est plus faible (F ville = 5,59 Mo), sa marge réelle aussi
  plus grande (supposé).
- Seabed : la carte seule (n + c + tampon) fait déjà 2,3 à 2,5 Mo. La GSL (≈1,6 Mo) fait le reste.

### 4.4 Classement

| Zone | Classe | Réduction nécessaire |
|---|---|---|
| Barba Ray, Gol Dragon, Gal Gryphon | **tient tel quel** | son 22 kHz possible (≤ 0,57 Mo) |
| jungle01 (CCA), jungle04, jungle06, jungle07, Temple α/β, Vaisseau α/β, Labo | **tient tel quel** sans extension ; **tient** avec (marge 0,25 à 0,72) | son en 11 kHz ; Tour : tri des sons (0,79 Mo à 11 kHz, au ras) |
| jungle02, jungle03, jungle05, Olga Flow | **tient avec réductions** si l'extension reste à 512 Kio | 0,05 à 0,3 Mo à trouver : ennemis du seul étage (§7), `d.rel` plus petit, extension plus petite ; Olga Flow : son trié < 0,87 Mo |
| Seabed haut et bas | **ne tient pas** tel quel | −0,75 à −1,45 Mo : géométrie (LOD, `nm.rel` multijoueur −21 %, sections découpées) **et** leviers du §7 |

## 5. Autres ressources liées à la RAM

### 5.1 Tableaux fixes du DC

`tools/study/set_counts.py` : entrées de placement de la variante la plus peuplée, par zone,
sommées sur les étages d'un épisode. Capacités DC (`decomp/docs/arch/35-cartes.md` §5) :
`map_enemy_sets` 0x5A8 = 1 448, `map_object_sets` 0xBA0 = 2 976, `map_enemy_states` 0xB50.

| Épisode | Ennemis | Objets |
|---|---:|---:|
| Ep1 (15 zones, disque GC) | 1 312 (91 %) | 2 099 (71 %) |
| Ep2 (16 zones hors Côte de nuit et Tour) | 1 065 (74 %) | 2 379 (80 %) |

Par zone, l'Ep2 ne dépasse pas l'Ep1 : 122 ennemis au plus (jungle05) contre 178 (Ruines 3) ;
255 objets (Seabed bas) contre 251 (Ruines 2). Mesuré. `obj_heap` : 214 à 240 Ko libres sur 384 Ko
en jeu (en ligne). Le GC a 0x7A000 : marge supposée suffisante, à surveiller en Ep2 (plus d'objets
animés).

### 5.2 Quatre joueurs

- En ligne à 4 : le coût par joueur dans le tas syMalloc est quasi nul (vidage `nol-5mates` :
  +512 octets contre `nol-INIT`, `obj_heap` −2,5 Ko). Les modèles vont dans `pl_model_pool` (fixe) et les objets dans
  `obj_heap`. **Mesuré.**
- Écran partagé 4 joueurs (GC seulement) : le GC charge alors des données **allégées** :
  `map_jungle01_00nm.rel` 642 784 contre 1 193 952 (n.rel), `map_jungle01m.GVM` 700 672 contre
  1 262 336 octets de texels, `gsl_jungle01_multi` 1 378 996 contre 1 462 508 (tas). Le GC lui-même
  manque de place dans ce mode. Sur DC : quatre rendus par trame en plus. **Coûteux**, hors priorité.

### 5.3 Tampon de sommets Ninja

836 384 octets fixes (§2.3). Il borne les polygones envoyés par trame. Seabed (59 428 triangles par
variante) et Jungle Est (52 935) en envoient plus que les cartes DC (forêt 1 : ~38 000, supposé
d'après la conversion). Non mesuré en jeu : à surveiller au premier essai Flycast.

## 6. Comparaison et causes

1. **Géométrie.** Les cartes Ep2 ont 1,5 à 2 fois plus de triangles. Le format direct du DC coûte
   cher (0x20 octets par sommet de bande). C'est la cause principale (tampon `d.rel`, `n.rel`).
2. **Modèles.** GJ → chunk grossit les modèles de ×1,2 à ×1,5 (boss mesurés ; GSL jungle : 1,47 Mo
   GC → 1,78 Mo DC).
3. **Données que le GC met en ARAM.** Mouvements des joueurs et placements : 2,2 Mo dans le tas DC.
4. **Son.** 12 Mo d'ARAM contre 0,87 Mo de place : les banques Ep2 sont 1,2 à 2,6 fois trop grosses
   à 22 kHz.
5. **Textures.** Pas un problème : le DC a 2,95 Mo de VRAM pour une zone ; l'Ep2 en demande ≤ 2,42.

## 7. Leviers (chiffrés)

| Levier | Gain | Niveau | Coût |
|---|---:|---|---|
| Ne charger que les ennemis du set de l'étage (la GSL jungle porte les 7 ennemis des 5 zones, 1,58 Mo de modèles) | 0,3 à 0,8 Mo par zone jungle | supposé (dépend des sets) | moyen : liste de ressources par étage |
| `PlyMotionData` à la demande (le GC le lit par morceaux depuis l'ARAM) | jusqu'à ~1,4 Mo (ne garder que les classes présentes) | supposé (structure du fichier non lue) | fort : code joueur |
| Extension chargée par zone (code des seuls ennemis de la zone) au lieu de 512 Kio réservés | 0,3 à 0,45 Mo | supposé | moyen |
| Tampon `d.rel` plus petit (0x80000) : plus de `n.rel` Easy, moins de tampon | 0,2 à 0,5 Mo selon la carte | supposé (le `n.rel` grossit moins que le tampon ne baisse) | faible ; rendu plus lent |
| `demo_record_buffer` libéré hors démo | 131 104 | mesuré (taille), supposé (inutile en jeu) | faible |
| Placements des seuls étages Ep2 (déjà le cas : 18 étages) ; GC : en ARAM | 0 | mesuré | — |
| Code et tampons réseau en mode hors ligne | faible dans le tas (fichier de cartes de guilde 0x3314 octets) ; le reste est dans `.bss`, non récupérable sans relink | mesuré (tas) | fort pour peu |
| Travail des flux BGM ADX (`bgm_adxt_work` 8C481280, 2 × 184 516 en `.bss`) : un seul flux | 184 516 | mesuré (taille), supposé (un flux suffit) | moyen : relink ou réemploi |
| Police (`font_file_data` 649 248 + textures 131 104) réduite aux glyphes latins | jusqu'à ~0,5 Mo | supposé | moyen (texte japonais perdu) |
| GDI (docs/dc/254) : plus de place disque → variantes allégées par zone, `nm.rel`, GSL par étage | indirect | — | permet les leviers ci-dessus |
| Seabed : géométrie `nm.rel` (multijoueur) | ~0,3 Mo (1 162 176 contre 1 466 208 octets GC) | mesuré (fichiers) | faible ; carte moins détaillée |
| Son : 11 kHz, tri des sons rares | ÷2 et plus | mesuré (estimation) | faible ; qualité |

Les zones moyennes (jungle 02/03/05, Olga Flow) n'ont besoin que d'un levier. Seabed en demande
deux ou trois (géométrie + ennemis par étage + une réserve d'extension plus petite).

## 8. Ordre recommandé

1. **Barba Ray** et **Gol Dragon** : tiennent largement (1,3 et 2,3 Mo). Le coût est le code des
   boss, pas la RAM.
2. **jungle01 (CCA)**, **jungle04**, **jungle07 (Tour)**, **jungle06** : marge ≥ 0,4 Mo avec
   l'extension. jungle01 est déjà convertie (Z4). Son en 11 kHz.
3. **Temple** et **Vaisseau** Ep2 (marges 0,25 à 0,41) ; le **Labo** si une ville Ep2 est voulue.
4. **Gal Gryphon** (marge 0,73).
5. **jungle02, jungle03, jungle05** et **Olga Flow** : après le premier levier (ennemis par étage
   ou extension par zone). Olga Flow : tri des sons d'abord.
6. **Seabed** en dernier : après la mesure en jeu du tampon de sommets et deux leviers.

Avant tout portage : un vidage Flycast **hors ligne** en Forêt 1 et en Ruines 3 pour mesurer F hors
ligne (tous nos vidages sont en ligne) et la pointe réelle d'une grosse zone.

## 9. Limites

- F est mesuré **en ligne** (vidages newserv). Hors ligne, il est probablement plus petit (supposé).
- Pas de vidage en Ruines ni en boss : leurs chiffres DC viennent du modèle étalonné (écart 0,5 %
  sur deux zones).
- La GSL est comptée entière : c'est ce que fait le DC (étalonnage), mais une zone Ep2 portée peut
  charger moins.
- Les fichiers convertis n'ont jamais été chargés en jeu (docs/07).
- Partie fixe GC non mesurée (pas de vidage GC) ; ArenaHi réel inconnu (0x81700000 par défaut).
- Rôle exact du tampon ARAM de 8020DDBC (placements) : probable, d'après les tailles 0x44 et 0x48.

## 10. Reproduire

```sh
S=tools/study ; DC=../scratch/p141/formats/dc/PSO ; GC=disc/extract/files
python3 -I $S/dc_heap.py decomp/dumps/*.bin --tsv                  # tas et VRAM des 23 vidages
python3 -I $S/dc_heap.py decomp/dumps/pso-ram-nol-INIT.bin --blocks 40
python3 -I $S/dc_heap_refs.py decomp/dumps/pso-ram-nol-INIT.bin decomp/symbols/globals.csv --min 30000
python3 -I $S/dc_heap_diff.py decomp/symbols/globals.csv decomp/dumps/pso-ram.bin decomp/dumps/pso-ram-nol-INIT.bin
python3 -I $S/gsl_census.py --tsv $DC/GSL_*.GSL                     # DC : tas et textures par GSL
python3 -I $S/zone_model.py dc $DC                                  # §2.5
python3 -I $S/gc_layout.py $GC/PsoV3.dol                            # §3.1
python3 -I $S/sound_budget.py $DC $GC                               # §2.7 et son du §4.3
python3 -I $S/set_counts.py $DC/SET $GC                             # §5.1
../scratch/p151/conv_gsl.sh ; ../scratch/p151/conv_maps.sh ; ../scratch/p151/conv_maps_budget.sh 0x100000
python3 -I $S/zone_model.py conv ../scratch/p151/maps_b0x100000 ../scratch/p151/gsl ../scratch/p151/boss
```

Les conversions durent environ 25 minutes (textures VQ). Le dossier DC est la piste 2 extraite (docs/07).
