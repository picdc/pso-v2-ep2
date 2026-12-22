# 09 — Cartes GC → DC (F7)

Chantier F7 : convertir une carte GC complète en fichiers DC. Code : `tools/convert/maps.py`,
commande `cli.py map`, test `tools/convert/tests/test_maps.py`. Sources des faits : code DC décompilé
(`TScene.c`, `str_csnVector.c`, `TRaderMapCore.c`, `TCharaMaking.c`, `sdk/ninja.c` de pso-v2-decomp),
C décompilé GC (hors dépôt, seulement des faits), et comparaison des 109 cartes présentes des deux
côtés. **Mesuré** = vérifié sur les fichiers ou le code. **Supposé** = non vérifié en jeu.

## 1. Fichiers d'une carte

| GC | DC | Conversion |
|---|---|---|
| `map_X n.rel` | `MAP_XN.REL` + `MAP_XD.REL` | sections refaites, GJ → chunk (`gj2nj`), statiques réparties |
| `map_X c.rel` | `MAP_XC.REL` | faces indexées → triangles de 0x44, masques traduits |
| `map_X t.rel` | `MAP_XT.REL` | PVR à vagues : mots 16 bits inversés, taille PVRT recalculée |
| `map_X r.rel` | `MAP_XR.REL` | radar : objets GJ → chunk |
| `map_X.tam` | `MAP_X.TAM` | flottants → s16, boutisme |
| `map_X.GVM`, `s.GVM` | `.PVM` | `gvm2pvm` (F3) |
| `s.gj`, `s.njm` | `S.NJ`, `S.NJM` | ciel : `gj2nj` (F6), `njm` (F2) |

`nm.rel`, `m.GVM`, `m.tam` du GC : variantes multijoueur, ignorées. `map_boss01swn.rel` n'a pas la
racine `fmt1`/`fmt2` : pas une carte (mesuré).

## 2. `n.rel` et `d.rel`

Racine GC (0x30) : `fmt2` ou `fmt1`, nombre de sections (u16, +8), distance de vue (+0xC), sections
(+0x10), NJS_TEXLIST (+0x14). Racine DC (0x18) : s16 nombre, distance, sections, texlist (mesuré).

Section GC 0x34, DC 0x3C. En-tête commun de 0x20 (id, position, angles, rayon), recopié.
Listes DC : statiques (0x30), directes (0xC), animées (0x3C). GC : statiques (0x10), animées (0x20).
Drapeau de section : GC 0x10000 visible, 0x80000 → DC 0x20 (sans transformation). Mesuré sur
forest01 : **16 sections sur 16 identiques** (id, position, angles, rayon, drapeaux).

`d.rel` : même racine, mêmes sections ; seules les statiques servent (drapeaux 8 ou 0x18). Le jeu les
compile au chargement (`scene_compile_direct_objects`) dans un tampon fixe par zone
(`area_direct_compile_buffer_sizes`, 8C28FC28 ; forêt 1 : 0xE5000). `n.rel` contient alors, par
section, autant d'entrées directes (0, 0, 0x1000) que de statiques dans `d.rel` (mesuré).

Entrée GC indirecte (drapeau 0x200) : le mot +0 vise une structure dont +0 est l'objet (lu dans le
code GC). 3 cas sur le disque, suivis.

## 3. Drapeaux d'entrée

Sens (lu dans les deux codes). GC : 1 sans brouillard, 0x20 défilement UV, 0x40 animation de texture,
0x200000 dessin « Easy », 0x400000 dessin « Simple », 0x4000000 pas de mise à jour UV ; 0x2, 0x10
(projection), 0x80, 0x100, 0x200, 0x400 : effets GX propres au GC, perdus. DC : 1 EasyDraw,
2 SimpleDraw, 0x10 sans brouillard, 0x400 défilement UV, 0x800 animation, 0x1000 visible (calculé).

Règle (mesurée par appariement d'objets sur 109 cartes, ex. 0x200001 → `n.rel` 0x11 : 259 sur 259) :

- DC = (2 si GC 0x400000, sinon 1) | (0x10 si GC 1) | (0x400 si GC 0x20 et id dans le `.tam`)
  | (0x800 si GC 0x40 et id dans le `.tam`) ; rien d'animé si GC 0x4000000.
- Statique dans `n.rel` si 0x400, 0x800, Simple, ou Easy sans brouillard. Sinon `d.rel` (8 | 0x10).
- Animées : mêmes drapeaux. Vitesse et trame recopiées (rapport 1,0 dans 5 727 cas mesurés).

Budget : si la compilation dépasse le tampon de zone (`--budget`), les statiques suivantes restent
dans `n.rel` en dessin Easy. Le DC garde aussi 9 statiques dans le `n.rel` de forêt 1 (même cause supposée).

Mouvements des entrées animées : NJS_MOTION recopié en petit-boutiste (types 1/2/4/0x2000, clés de
16 ou 20 octets) ; mêmes types des deux côtés (mesuré). Ordre des pistes : position, rotation (angles
ou quaternion), échelle (lecteur DC 8C0C4854 ; corrigé en phase 153, voir [07](07-convertisseurs.md) §4.3).

## 4. Compilation directe et sommets

Taille de compilation (lue dans le SDK) : par modèle 0x20 ; par chunk de bandes 64–66, 0x20 si les
sommets sont colorés (35/42), sinon 0x40 ; par bande, 0x20 × longueur. **Vérifiée à l'octet** :
601 344 octets pour `MAP_CITY00_00D.REL`, valeur trouvée dans `pso-ram.bin`.

Une entrée statique n'est compilée qu'une fois : `scene_compile_direct_objects` (8C030E2C) met le bit
0x100 de son mot +0x2C et saute ensuite les entrées qui l'ont. Or les sections partagent leurs listes
(DC et GC : `MAP_CAVE01_05`, 128 sections, 16 listes). Le tampon se calcule donc sur les entrées
distinctes. Correction et chiffres : §10.

Les cartes DC remplissent leur tampon à 99,9 % (ville, forêt 1, forêt 2). La compilation coûte par
sommet de bande : il faut de longues bandes. `gj2nj` gagne une option `stitch='best'` (départ sur le
triangle le moins voisin, meilleure des 3 rotations) : forêt 1 passe de 1 060 224 à 984 512 octets
(DC : 936 864).

Limite de sommets : `njInit3D(..., 0x1000)` au démarrage DC → 4 096 par modèle (supposé : non essayé
au-delà). `gj2nj` gagne `max_vertices` : un modèle trop gros est coupé en objets frères. Sur les 158
cartes GC, un seul modèle l'atteint (`map_boss06`, coupé en 2). Les objets animés ne sont jamais
coupés. Option `mat_first` : matériau, puis texture, puis bande, comme les cartes DC ; exigé par le
défilement UV du DC (`cnk_scroll_uv_by_texture_id` modifie le chunk qui suit la texture).

## 5. `c.rel`

Racine : cellules ; cellule 0x18 : maillage, centre, rayon, masque ; liste finie par une entrée nulle.
GC : maillage {nombre de sommets, sommets, nombre de faces, faces de 0x24 (3 indices u16, masque u16,
normale, centre, rayon)}. DC : {nombre, triangles de 0x44 (3 sommets, normale, centre, rayon 3D,
masque u32)}.

Masques (mesuré sur 576 000 triangles, 109 cartes) : bits identiques, sauf GC 0x8000 → DC
0x40000000 (67 704 cas). Confirmé par `csnLookAt` (GC 0x8000, DC 0x40000000). Cellule : centre de
la boîte, rayon XZ, masque = OU des triangles (+ 0x80000000 gardé). Sens des triangles gardé.

## 6. `t.rel`, `r.rel`, `.tam`

`t.rel` : liste de 0xC (indice de texture, PVR, table de vagues), finie par -1. PVR GC = mots 16 bits
inversés ; PVRT 0x818 → 0x808 (8 + 2·l·h). Vagues : 2·l·h octets, identiques.

`r.rel` (radar) : racine {entrées 0x28, texlist, nombre}. Ids recopiés : égaux au DC sur 107 cartes,
décalés de 1 sur forêt 1 seule. Drapeaux mis à 1 (réécrits au chargement par
`rader_map_part_states_load`).

Rayon (+0x20, `f32`) : une pièce se révèle quand le joueur est à moins de ce rayon de position + centre du modèle, **sans**
l'angle (8C102F24). Elle ne se dessine que si sa position est à moins de 650 du joueur (8C103430). Le rayon est recopié ;
sur les cartes Ép. I il est égal à celui du DC, sauf une pièce de forêt 1. Jusqu'à la phase 168 on écrivait 0 : radar vide.
Une pièce tournée est recalculée : sommets tournés, origine au centre, angle nul. Sans cela la Côte (`jungle05`, `jungle06` :
origine commune et quart de tour) révèle la mauvaise pièce.

`.tam` : blocs type 1 (défilement : id, texture, u, v, du, dv) et type 2 (animation : id, trames
{texture, durée}), fin 0xFFFF. GC : flottants ; DC : s16 + 8 octets libres. Même unité (1/256 de
texture par trame, modulo 256 des deux côtés) : arrondi. Les vitesses diffèrent souvent entre disques
(retouches). `map_aboss01.tam` du GC est déjà au format DC : recopié.

## 7. Validation forêt 1 (mesuré)

| | Converti | DC |
|---|---|---|
| Sections identiques | 16/16 | — |
| Texlist | 48 noms, identiques | 48 |
| Entrées appariées | 456 ; même liste et drapeaux : 439 | — |
| Statiques `d.rel` / `n.rel` / animées | 435 / 16 / 36 | 426 / 9 / 36 |
| Compilation directe | 937 824 (tampon 937 984) | 936 864 |
| `c.rel` : cellules, triangles, taille | 69, 1 455, 101 504 | 69, 1 455, 101 504 |
| Boîte de collision | identique au centième | — |
| Triangles appariés (sens gardé) | 1 121 ; masque égal 1 117 ; normale 1 120 | — |
| `t.rel` | 8 384 octets ; pointeurs et vagues identiques | texels retouchés, GBIX autre |
| `r.rel` | 17 entrées, positions et angles identiques | 17 |
| Tas (n, c, t, r, tam) | 229 088 | 214 496 |
| VRAM (texels PVM) | 1 007 088 | 784 160 |

Écarts : 31 objets GC sans frère DC, 15 l'inverse, 334 triangles déplacés ou refaits : contenu
retouché entre versions. Masques : 4 triangles 0x110 ↔ 0x920, même cause. Rendus : section 2 et
collision, côte à côte, `../scratch/p141/maps/test_out/png/`.

Tous les `.tam` GC (137) convertis et relus. Toutes les cartes GC (158 `n.rel`, avec `c.rel`,
`t.rel`, `r.rel`) converties sans erreur, en 38 s.

## 8. Carte Ep2 : Jungle Nord (`map_jungle01_00`)

Choix : première carte de la zone visée par Z4, sans `t.rel` (pas de vagues), 14 sections.

| Fichier | Octets |
|---|---|
| `N.REL` | 515 776 |
| `D.REL` | 420 992 |
| `C.REL` | 63 424 (61 cellules, 899 triangles) |
| `R.REL` | 4 736 (7 entrées) |
| `.TAM` | 602 (5 blocs) |
| `S.NJ`, `S.NJM` | 8 740, 504 |
| `MAP_JUNGLE01.PVM`, `S.PVM` | 813 024, 81 440 |

- Entrées : 112 statiques `d.rel`, 13 `n.rel` (0xC01 : défilement + animation), 273 animées, 9
  mouvements, 89 textures.
- Tas : 584 538 octets (forêt 1 DC : 214 496 ; plus grand DC : `MAP_CAVE01_05`, 992 534).
- Compilation directe : 807 136 octets. Pas de tampon Ep2 au DC : il faudra prendre une zone dont le
  tampon suffit (forêt 2 : 0xF1000 = 987 136) ou agrandir la table (Z4).
- VRAM : 889 088 octets de texels (forêt 1 DC : 784 160). Mémoire vidéo DC : 8 Mo (supposé suffisant).
- Sommets par modèle : 402 au plus (`n.rel`), 148 (`d.rel`) ; DC forêt 1 : 276 ; limite 4 096.

À faire (Z4) : charger ces fichiers dans le jeu (supposé : rien n'est essayé en émulateur), objets
de carte et ennemis Ep2, tampon `d.rel` de la zone.

## 9. Usage

```
python3 -I tools/convert/cli.py map disc/extract/files/Scene map_jungle01_00 SORTIE/ \
    [--budget 0xF1000] [--no-tex] [--log rapport.json]
python3 -I tools/convert/tests/test_maps.py disc/extract/files DC/PSO BROUILLON/ [--no-tex] [--no-png]
```

## 10. Mise à jour (phase 153) : tampon `d.rel` et listes partagées

### 10.1 Pourquoi l'estimateur surestimait (mesuré)

La taille par objet était juste (SDK `njCnkDirectObjectCompileSize`, vérifiée sur la ville). L'erreur
était la somme. `scene_compile_direct_objects` (8C030E2C, `TScene.c`) parcourt les sections ; pour
chaque entrée statique, il saute celles dont le mot +0x2C a le bit 0x100, sinon il compile et met ce
bit. Les sections partagent leurs listes : `MAP_CAVE01_05` a 128 sections pour 16 listes (n.rel et
d.rel). Une entrée n'est donc compilée qu'une fois. L'ancien estimateur la comptait à chaque section.
Deuxième défaut : un pointeur relatif qui vaut 0 mais qui est relogé est une vraie liste (offset 0).

Si une entrée ne tient pas, le jeu met 0 dans l'entrée directe du `n.rel` (objet non dessiné), ne
passe pas à l'entrée suivante et quitte donc la section ; la section suivante reprend. L'estimateur
le reproduit avec `budget`.

**Validation** (`direct_compile_size_drel`, `scene_direct_buffer_used` 8C45C914 lu dans les vidages ;
carte reconnue par ses sections) :

| Vidage | Carte | Réel | Estimé | Avant |
|---|---|---:|---:|---:|
| `pso-ram.bin` | `MAP_CITY00_00` | 601 344 | 601 344 | 601 344 |
| `pso-ram-nol-INIT.bin` | `MAP_FOREST01` | 936 864 | 936 864 | 936 864 |
| `pso-ram-nol-dead-6x4E.bin` | `MAP_CAVE01_00` | 503 136 | 503 136 | 1 510 976 |
| `pso-ram-nol-dead-plain.bin` | `MAP_CAVE01_01` | 583 872 | 583 872 | 1 652 672 |
| `…-patched-no-anim.bin` | `MAP_CAVE01_02` | 495 808 | 495 808 | 1 589 088 |

Écart après correction : **0 octet sur 5 vidages** (avant : jusqu'à ×3,2). Dans ces vidages, aucune
entrée directe du `n.rel` n'est nulle : tout est compilé. Sur les **57 cartes DC**, l'estimation tient
dans le tampon de sa zone (8C28FC28) ; remplissage de 5 % (`MAP_BOSS02`) à 99,99 % (`MAP_CAVE03_01`,
1 272 480 pour 1 272 576). `MAP_CAVE01_05` : 468 576 (avant 2 913 280) pour un tampon de 589 824.
Détail : `../scratch/p153/drel_check.txt`.

### 10.2 Correction du convertisseur

- `maps.direct_compile_size_drel(data, budget=None, report=None)` : entrées distinctes, règle de
  dépassement du jeu ; `report` donne aussi la somme naïve.
- `convert_nrel` garde les listes partagées du GC (`Opts(share_lists=True)`, par défaut) : une liste
  GC (pointeur, nombre) donne une seule liste `n.rel` (statiques, directes, animées) et une seule
  liste `d.rel`. Le budget (`--budget`) se compte sur les entrées distinctes. Rapport :
  `shared_lists`.
- Cartes sans partage (forêt 1, jungle 01 à 06, labo, boss) : fichiers identiques à l'octet à ceux
  de la phase 151. Cartes à partage : seuls `N.REL` et `D.REL` changent (mesuré, `cmp` des 38 dossiers ;
  tailles : `../scratch/p153/cmp_maps.txt`).

`map_cave01_05` converti : compilation 491 744 (DC 468 576, +5 %), dans le tampon de Caves 1 ;
`n.rel` 36 736, `d.rel` 245 632 (avant 3 059 200, 49 600, 272 800). Test : `test_maps.py` §4.

### 10.3 Cartes Ep2 : compilation sans borne (mesuré)

| Carte | Listes partagées | Statiques `d.rel` avant → après | Compilation avant → après |
|---|---:|---:|---:|
| jungle01_00 à jungle06_00, labo00 | 0 | inchangé | inchangé (807 136 à 1 968 192) |
| jungle07_00 (Tour) | 48 | 1 126 → 188 | 3 020 352 → **480 064** |
| ruins01_01 (Temple α) | 58 | 449 → 178 | 2 527 040 → **1 065 600** |
| space01_01 (Vaisseau α) | 68 | 700 → 192 | 2 663 008 → **804 320** |
| seabed01_00 | 83 | 1 245 → 332 | 10 067 552 → **2 977 408** |
| seabed02_00 | 71 | 1 081 → 318 | 8 958 784 → **2 904 000** |

Toutes les variantes : `../scratch/p153/cmp_maps.txt`. Seabed reste au-dessus du plus grand tampon DC
(1,28 Mo) : il faut toujours borner.

### 10.4 Tas des zones Ep2 (tampon borné à 1 Mo, mesuré par `zone_model.py conv`)

Même méthode que l'étude RAM ([11](11-etude-ram.md) §4.3) : budgets Z = 4,25 Mo, 3,73 avec
l'extension ; « pic carte » = carte + tampon + pointe. Les GSL `jungle01`, `seabed01`, `seabed02`
sont maintenant **converties** (avant : estimées, marquées *). Seules les lignes qui changent :

| Zone | Nom | Variante | Tas avant | **Tas** | Marge Z | Marge ext. | Pic carte | VRAM | Tampon |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0x13 | Temple α | ruins01_01 | 3,32 | **2,94** | +1,31 | +0,78 | 2,86 | 2,40 | 1,05 |
| 0x14 | Temple β | ruins02_00 | 3,33 | **2,94** | +1,31 | +0,78 | 2,86 | 2,42 | 1,05 |
| 0x15 | Vaisseau α | space01_01 | 3,47 | **2,93** | +1,33 | +0,80 | 2,24 | 2,07 | 0,80 |
| 0x16 | Vaisseau β | space02_01 | 3,48 | **2,91** | +1,34 | +0,82 | 2,22 | 2,08 | 0,78 |
| 0x17 | jungle01 (CCA) | jungle01_00 | 3,19* | **3,17** | +1,08 | +0,55 | 2,21 | 1,79 | 0,81 |
| 0x1C | Seabed haut | seabed01_00 | 5,16* | **4,43** | **−0,18** | **−0,70** | 3,70 | 1,54 | 1,03 |
| 0x1D | Seabed bas | seabed02_00 | 4,99* | **4,21** | +0,04 | **−0,48** | 3,47 | 1,55 | 0,87 |
| 0x23 | jungle07 (Tour) | jungle07_00 | 3,01 | **2,18** | +2,07 | +1,55 | 1,34 | 1,49 | 0,48 |

Autres zones : inchangées (jungle02 à 06, labo, boss). Tas des GSL converties : jungle01 1 772 616
(estimé avant par jungle02 : 1 784 888), seabed01 1 397 180, seabed02 1 396 368 (estimés ≈ 1,6 Mo).
Sans borne, Seabed haut ferait 5,30 Mo (tampon 2,98 Mo). Détail : `../scratch/p153/zones-ep2-b1M.tsv`,
`zones-ep2-nobudget.tsv`.

**Supposé** : le jeu DC chargerait ces cartes comme les siennes (rien n'est essayé en émulateur).
Seabed reste la seule famille qui dépasse le budget avec l'extension (−0,48 à −0,70 Mo).

Reproduire (brouillon `../scratch/p153/`) :

```sh
../scratch/p153/conv_gsl.sh ; ../scratch/p153/conv_maps.sh ; ../scratch/p153/conv_maps_budget.sh 0x100000
python3 -I ../scratch/p153/drel_check.py                    # vidages et 57 cartes DC
python3 -I tools/study/zone_model.py conv ../scratch/p153/maps_b0x100000 ../scratch/p153/gsl_all ../scratch/p151/boss
```

`gsl_all` : liens vers les GSL converties de p151 et les trois de p153 ; les PVM de carte des dossiers
bornés sont des liens vers `maps/` (la conversion bornée se fait sans textures).

## Grands triangles du sol (phase 174)

Le DC jette tout triangle dont un sommet passe derrière la caméra (dessins Simple et Easy). Le GC le découpe. Le sol de
`map_boss08` a des triangles de 401 unités : vu dans Flycast, des pans entiers du sol disparaissaient sous le joueur.
`cli.py map --split-floor ARÊTE,YBAS,YHAUT` recoupe les triangles du sol trop longs (`gj.split_triangles`), arête par arête,
donc sans fente. Pour cette carte : 120 unités, y de −20 à 20 (60 unités et 8 162 triangles de plus avant la phase 354,
trop lourd pour le TA : `docs/dc/464-budget-ta.md`). À essayer sur toute carte dont le sol
clignote par morceaux.
