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
16 ou 20 octets) ; mêmes types des deux côtés (mesuré).

## 4. Compilation directe et sommets

Taille de compilation (lue dans le SDK) : par modèle 0x20 ; par chunk de bandes 64–66, 0x20 si les
sommets sont colorés (35/42), sinon 0x40 ; par bande, 0x20 × longueur. **Vérifiée à l'octet** :
601 344 octets pour `MAP_CITY00_00D.REL`, valeur trouvée dans `pso-ram.bin`.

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
