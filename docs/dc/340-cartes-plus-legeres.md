# 340 — Cartes plus légères : Fonds marins haut (`map_seabed01_00`)

_2026-12-21. Étude seule : aucun fichier du dépôt modifié. Scripts et sorties hors dépôt :
`../scratch/p340/`. **Mesuré** = calculé sur les fichiers produits. **Supposé** = non essayé en jeu._

## 0. En bref

- **Gros gain sans rien changer à l'image : partager les modèles en double du `n.rel`.**
  Le GC réutilise un même modèle pour plusieurs objets (57 modèles, 89 références en plus).
  Le convertisseur les écrit une fois par objet. `N.REL` : 1 254 848 → **632 352** (−622 496, −50 %).
  Mesuré, scène vérifiée identique. Propre aux Fonds marins (bas : −342 656 ; jungles : ~0).
- **Deuxième gros gain : ne plus compiler de `d.rel` pour cette carte.** Le tampon de zone
  (0xE0000 = 917 504) coûte deux fois plus que les mêmes objets laissés dans `n.rel`.
  Avec le partage : `N.REL` 954 880 et plus de tampon. **−1 217 472** contre aujourd'hui.
  Prix : dessin « Easy » partout (plus lent, supposé) et un tampon propre à la carte.
- **La collision ne peut pas maigrir dans le format DC.** Pas de doublon, pas de face
  dégénérée, maillage déjà minimal. Le ×1,46 vient du format (triangle à plat de 0x44).
  Un format indexé gagnerait 0,20 à 0,47 Mo, mais il faut réécrire les tests de collision du DC.
- **Le `D.REL` n'est pas gardé en mémoire.** Le jeu le lit dans un bloc temporaire, le compile
  dans le tampon de zone, puis le libère. Seul le tampon (taille fixe par zone) reste.

## 1. Ce qui reste en mémoire (lu dans `TScene.c`)

`scene_load_area_files` (8C03096C) charge dans cet ordre : `c.rel`, `n.rel`, `t.rel`, `.tam`, PVM,
puis `scene_load_d_rel` (8C030C28) :

1. `syMalloc(area_direct_compile_buffer_sizes[zone])` : le tampon de compilation. Taille **par zone**,
   pas par carte. Zone 0x12 du portage : 0xE0000 (`ext/zone152/zones.json`, `zone152.DBUF`).
2. `syMalloc(taille du d.rel)`, lecture, `scene_compile_direct_objects`, puis **`syFree`** du `d.rel`.

Donc, en permanence : `N + C + R + T + TAM + tampon`. Le `D.REL` ne compte qu'à la **pointe** du
chargement (avant la GSL).

Conséquence pour la doc 317a : sa « somme » compte le `D.REL` comme gardé, des deux côtés. L'erreur
s'annule presque. Recalcul avec la même mesure de tas libre (place pour `N + C + R`, tampon égal) :

| Étage mesuré | Tas libre | N + C + R de l'étage | Place |
|---|---:|---:|---:|
| Côte | 337 408 | 1 013 568 | **1 350 976** |
| Jungle Nord | 493 600 | 982 016 | 1 475 616 |
| Jungle Est (+ 263 088 de modèles d'ennemis) | 50 464 | 1 203 424 | 1 516 976 |

Besoin des Fonds marins haut aujourd'hui : `N + C + R` = 1 254 848 + 769 088 + 27 680 = **2 051 616**.
Manque : **0,53 à 0,70 Mo** pour la carte seule (317a : 0,64 à 0,72). Les ennemis viennent en plus.

## 2. `N.REL` (rendu)

### 2.1 Contenu (mesuré, `nrel_stats.py`)

Carte convertie avec `--budget 0xE0000` (comme `zone152.DBUF`) : 100 sections, 258 statiques dans
`n.rel` (dont 223 hors tampon), 109 dans `d.rel`, 41 animées, 299 modèles.

| Part du `N.REL` (1 254 848) | Octets | % |
|---|---:|---:|
| Positions des sommets (3 flottants) | 556 176 | 44,3 |
| UV dans les bandes | 271 328 | 21,6 |
| Couleurs de sommet | 185 392 | 14,8 |
| Indices des bandes | 136 420 | 10,9 |
| Longueurs de bandes | 25 776 | 2,1 |
| Nœuds, entrées, sections, matériaux, textures, table REL, mouvements | 79 756 | 6,3 |

- Sommets : type 35 seulement (position + couleur). **Pas de normales** : rien à retirer là.
- Couleurs : 4 055 valeurs distinctes (éclairage cuit). 49 modèles seulement ont une couleur unique.
  Les retirer change l'image.
- Le format chunk n'a que des positions flottantes : pas de précision réduite possible.

### 2.2 Modèles en double : le levier principal

`gc_model_sharing.py` : 408 objets racines, 319 modèles GJ distincts, **57 modèles partagés** par
plusieurs objets (89 références en plus). Le cache de `convert_nrel` est par objet, pas par modèle :
chaque objet réécrit son modèle. Au total, 100 modèles du `N.REL` sont des copies exactes.

Prototype `dedup_models.py` (post-traitement d'un `n.rel`/`d.rel` DC) : garde la première copie,
fait viser les nœuds dessus, retire les octets des autres, refait la table REL.
Exclus : modèles d'objets à défilement UV (0x400) ou animation de texture (0x800), que le DC modifie
en place (35 modèles). `cnk_scroll_uv_by_texture_id` remet d'ailleurs l'UV après le dessin.

| Fichier | Avant | Après | Gain |
|---|---:|---:|---:|
| `N.REL` (tampon 0xE0000) | 1 254 848 | **632 352** | **−622 496** |
| `D.REL` (temporaire) | 470 464 | 369 856 | −100 608 (pointe seulement) |

Vérification (`verify_same.py`) : racine, 100 sections, toutes les entrées (champs hors pointeurs),
arbres d'objets (champs des nœuds), contenu de chaque modèle, mouvements, texlist : **identiques**.
Le contrôle rend bien « DIFFÉRENTS » sur deux fichiers qui diffèrent. Compilation directe relue sur
le `d.rel` partagé : 909 024 (inchangée : le jeu compile par entrée).

Autres cartes (même tampon, `dedup_all.py`) :

| Carte | `N.REL` | Après partage | Gain |
|---|---:|---:|---:|
| Fonds marins bas `seabed02_00` | 1 131 168 | 788 512 | −342 656 |
| `jungle01_00` | 515 808 | 506 624 | −9 184 |
| `labo00_00` | 636 320 | 632 576 | −3 744 |
| jungle02 à 07, `ruins01_01`, `space01_01` | — | — | 0 à −384 |

Point à tester : **les cartes DC d'origine ne partagent jamais un modèle** entre nœuds (0 sur 4 225
modèles `n.rel`, 0 sur 24 734 `d.rel`, `dc_sharing.py`). Le dessin Ninja ne modifie pas le modèle
(supposé, sauf défilement UV, exclu) : à voir dans Flycast.

### 2.3 Qui va dans le tampon : objets à modèles propres

Avec le partage, un objet dont le modèle sert ailleurs ne coûte presque rien dans `n.rel`. Le compiler
coûte plein tarif dans le tampon. `smart_direct.py` laisse ces objets dans `n.rel` :

| Tampon 0xE0000 | Compilation | `N.REL` partagé | `D.REL` |
|---|---:|---:|---:|
| Choix actuel (glouton) | 909 024 | 632 352 | 470 464 |
| Modèles propres seulement | 902 176 | **571 072** | 476 960 |

Gain de plus : **−61 280**. Aucun effet visible (mêmes objets, même dessin direct ou Easy).

### 2.4 Pistes mesurées et écartées

| Piste | Résultat (`N.REL`, tampon 0xE0000) |
|---|---|
| Sommets fusionnés par valeur (et non par indice GX) | −11 456 (−18 688 sans tampon). Petit, gratuit |
| Bandes refaites par `_stitch_best` à la place des bandes GX | **+75 456** : les bandes GX sont meilleures |
| Normales | aucune dans cette carte |
| Faces dégénérées, doublons | aucun |

`geo_variants.py`, sortie `geo_variants_n.txt`.

## 3. `D.REL` et tampon de compilation (levier E de 317a)

- Rôle : les statiques « directes » (dessin le plus rapide du DC). Le jeu les compile une fois au
  chargement (`njCnkDirectObjectCompile`) dans le tampon de zone. Ce qui ne tient pas n'est pas
  dessiné : le convertisseur le laisse donc dans `n.rel` en dessin Easy (`--budget`).
- Taille : une valeur par zone, `area_direct_compile_buffer_sizes` (zone 0x12 : 0xE0000).
- Coût : compilé, un triangle coûte environ deux fois plus que dans `n.rel` (0x20 octets par sommet
  de bande, contre ~16 + 6 dans `n.rel`). Un plus petit tampon **libère** de la mémoire.

Mesure (`budget_sweep.py`, `sweep_dedup.py`) : coût permanent = `N.REL` + tampon.

| Tampon | `N.REL` | N + tampon | `N.REL` partagé | Partagé + tampon |
|---|---:|---:|---:|---:|
| aucun `d.rel` | 1 717 760 | **1 717 760** | 954 880 | **954 880** |
| 0x40000 | 1 587 904 | 1 850 048 | 852 448 | 1 114 592 |
| 0x80000 | 1 456 736 | 1 981 024 | 781 888 | 1 306 176 |
| 0xC0000 | 1 323 520 | 2 109 952 | 661 216 | 1 447 648 |
| **0xE0000 (actuel)** | 1 254 848 | **2 172 352** | 632 352 | 1 549 856 |
| 0x100000 | 1 194 112 | 2 242 688 | 593 664 | 1 642 240 |
| 0x140000 | 1 047 680 | 2 358 400 | 519 968 | 1 830 688 |

- Sans `d.rel` : **−454 592** seul, **−1 217 472** avec le partage. Le `D.REL` temporaire disparaît
  aussi (pointe −470 464).
- Image : la même (mêmes modèles, mêmes couleurs ; Easy au lieu de direct). Supposé : à regarder.
- **Prix : vitesse.** 17 000 triangles de plus en Easy (déjà 42 000). Le jeu ralentit déjà sur
  Dreamcast réelle (phase 180) : à mesurer sur console, pas dans Flycast.
- Il faut un tampon **propre à cette carte**. La table est par zone : la zone 0x12 sert à toutes les
  cartes Ep2 du portage. Deux voies : une zone DC à part pour les Fonds marins (sa propre entrée,
  sans code), ou un petit crochet dans `scene_load_d_rel` (pas de `d.rel` → pas de tampon, ou taille
  lue dans la racine du `d.rel`).

## 4. `C.REL` (collision)

### 4.1 Pourquoi ×1,46

- GC : par cellule, sommets partagés (12 octets) + faces indexées de 0x24. 11 204 faces,
  9 535 sommets : 526 912 octets.
- DC : par cellule, triangles **à plat** de 0x44 (3 sommets recopiés, normale, centre, rayon,
  masque). 11 204 × 0x44 = 761 872, plus 197 cellules : 769 088.
- Le DC lit tous ces champs (`str_csnVector.c`) : `csn_under_test_cell_polys` (8C011B94) lit les
  sommets, la normale, le centre x/z, le rayon, le masque ; `csn_vector_test_cell_polys` (8C011960)
  les sommets, la normale, le masque. Le résultat garde un pointeur sur le triangle (+0x1C).
  Les boîtes `TObjMapCsn` utilisent le même format de 0x44.

### 4.2 Plus compact dans le format DC : non (mesuré)

| Piste | Résultat |
|---|---|
| Triangles en double entre cellules | 0 (`crel_stats.py`) |
| Triangles dégénérés | 0 |
| Zones planes refaites avec moins de triangles (même masque, même plan) | 4 faces retirables (`crel_coplanar.py`) |
| Faces « visée » seules (GC 0x8000 → DC 0x40000000) simplifiées sur une grille | 0 face à 4 unités, 64 à 8, 480 à 16 (`crel_los_decimate.py`) : arête médiane 100 unités, déjà grossières |
| Masques jamais testés par le DC | aucun. 0x40000000 sert à `csnLookAt`, aux tirs (0x40000100) et à la vue des ennemis (0x400008E0). GC 0x4000 (402 faces) ne sert qu'aux tests 0xFFFFFFFF : 27 336 octets, pour un changement de jeu |

Les Fonds marins ont 43 % de faces « visée » seules (4 800 ; jungles : 7 à 19 %). Les retirer
gagnerait 326 400 octets, mais on viserait et on serait touché à travers les murs. **Non.**

### 4.3 Format indexé (code DC à réécrire)

Taille exacte calculée sur les données (`crel_formats.py`), rien n'est écrit ni essayé :

| Format | Taille | Gain |
|---|---:|---:|
| Actuel (0x44) | 768 264 | — |
| A : sommets partagés + triangle 0x28 (indices, normale, centre, rayon, masque) | 568 972 | −199 292 |
| B : idem sans centre ni rayon (recalculés au vol) | 389 708 | −378 556 |
| C : B avec normale en 3 × s16 | 300 076 | −468 188 |

Travail : réécrire en SH4 les trois tests de polygones, marquer les cellules au nouveau format (un
bit du masque de cellule) pour garder les boîtes `TObjMapCsn`, vérifier les lecteurs du pointeur de
triangle du résultat. B et C coûtent aussi du calcul à chaque test de sol. **Fort**, risque moyen.

## 5. Autres idées

| Idée | Verdict |
|---|---|
| Chargement par section du `n.rel` | Le `n.rel` est un seul bloc REL relogé. Il faudrait un chargeur nouveau et un découpage du fichier. Très fort |
| Partage avec Fonds marins bas | Jamais chargés ensemble (étages différents) : aucun gain sur la pointe |
| `nm.rel` (multijoueur) en plus du partage | Tampon 0xE0000 : `N.REL` 357 728 (choix des modèles propres) contre 571 072 ; −213 344 de plus. Carte moins détaillée |
| Partage des modèles dans le convertisseur | Cache des modèles par contenu dans `convert_nrel` / `gj2nj.convert_tree`. Faible ; vaut aussi pour Fonds marins bas |

## 6. Tableau des leviers

Gains sur la mémoire **permanente** de la carte, contre aujourd'hui (`N + C + R + tampon`).

| Levier | Gain | Niveau | Visible | Travail |
|---|---:|---|---|---|
| **G1. Partage des modèles en double (`n.rel`)** | **−622 496** | mesuré | non (moteur à tester) | faible (convertisseur) |
| G2. Tampon donné aux objets à modèles propres | −61 280 | mesuré | non | faible (convertisseur) |
| G3. Sommets fusionnés par valeur | −11 456 | mesuré | non | faible |
| **E. Pas de `d.rel` pour cette carte (tampon 0)** | −454 592 seul ; **−1 217 472 avec G1** (au lieu de −683 776 pour G1+G2) | mesuré (tailles) ; vitesse supposée | non ; plus lent | moyen : zone à part ou crochet `scene_load_d_rel` |
| B. `nm.rel` | −213 344 après G1+G2 ; −155 328 après G1+E | mesuré | oui, moins de détail | faible |
| F. Collision indexée (A / B / C) | −199 292 / −378 556 / −468 188 | calculé | non | fort (SH4) |
| Collision : retirer les faces « visée » | −326 400 | mesuré | jeu changé | **déconseillé** |

## 7. Bilan pour la carte seule

Place mesurée (§1) : 1 350 976 à 1 516 976 pour `N + C + R` avec le tampon de 917 504 en plus.

| Scénario | `N.REL` | Tampon | Marge (carte seule) |
|---|---:|---:|---:|
| Aujourd'hui | 1 254 848 | 917 504 | **−0,70 à −0,53 Mo** |
| G1 + G2 (fichiers `out_s1/`) | 571 072 | 917 504 | −0,02 à +0,15 Mo |
| G1 + G2 + B | 357 728 | 917 504 | +0,20 à +0,36 Mo |
| **G1 + E** (fichiers `out_s2/`) | 954 880 | 0 | **+0,52 à +0,68 Mo** |
| G1 + E + B | 799 552 | 0 | +0,67 à +0,84 Mo |

Les ennemis des Fonds marins demandent 0,3 à 0,6 Mo (estimé, 317a). Le levier A rend 0,16 à 0,28 Mo
(mesuré par la session Lieux).

## 8. Recommandation

1. **G1 + G2 dans le convertisseur, tout de suite.** −0,68 Mo, rien de visible, faible travail.
   La carte seule tient à peu près. Fonds marins bas en profite aussi (−0,34 Mo).
2. **Puis E pour les Fonds marins** (tampon propre, 0 ou petit), si la vitesse sur console le
   permet. Avec G1 : marge de +0,5 à +0,7 Mo, de quoi loger les ennemis.
3. Garder B (`nm.rel`) en secours. La collision indexée (F) seulement si tout le reste manque.

## 9. À vérifier dans Flycast

- Charger `out_s1/MAP_SEABED01_00N.REL` + `D.REL` : l'image doit être identique à l'actuelle
  (objets dont le modèle est partagé : rochers, piliers, décor répété). Premier test du partage de
  modèles par le moteur DC.
- Tas libre après chargement (`tas()`) : gain attendu ≈ 0,68 Mo contre l'image actuelle.
- Pour E : une image où la zone a un tampon de 0 (ou un crochet), avec `out_s2/` ; tas libre et
  pointe. Vitesse : à juger sur console réelle.
- Défilement UV et animation de texture des 41 objets animés et des statiques 0x411 : inchangés.
- Tampon de sommets Ninja (836 384) : plus d'objets en Easy ne devrait pas le dépasser (supposé).

## 10. Reproduire

Depuis `pso-v2-ep2-168`, `S=../scratch/p340`, `G=disc/extract/files/Scene` :

```sh
python3 -I tools/convert/cli.py map $G map_seabed01_00 $S/base --budget 0xE0000 --no-tex --log $S/base/log.json
python3 -I $S/nrel_stats.py $S/base/MAP_SEABED01_00N.REL                   # §2.1
python3 -I $S/gc_model_sharing.py $G/map_seabed01_00n.rel                  # §2.2
python3 -I $S/dedup_models.py $S/base/MAP_SEABED01_00N.REL $S/dedup/MAP_SEABED01_00N.REL
python3 -I $S/verify_same.py $S/base/MAP_SEABED01_00N.REL $S/dedup/MAP_SEABED01_00N.REL
python3 -I $S/dc_sharing.py ../scratch/p141/formats/dc/PSO/SCENE/MAP_*N.REL
python3 -I $S/dedup_all.py $G map_seabed02_00 map_jungle03_00              # autres cartes
python3 -I $S/smart_direct.py $G map_seabed01_00 n 0xE0000                 # §2.3
python3 -I $S/geo_variants.py $G map_seabed01_00 n none 0xE0000            # §2.4
python3 -I $S/budget_sweep.py $G map_seabed01_00 ; python3 -I $S/sweep_dedup.py $G map_seabed01_00 [nm]   # §3
python3 -I $S/crel_stats.py $G/map_seabed01_00c.rel                        # §4
python3 -I $S/crel_coplanar.py $G/map_seabed01_00c.rel
python3 -I $S/crel_los_decimate.py $G/map_seabed01_00c.rel 4 8 16
python3 -I $S/crel_formats.py $G/map_seabed01_00c.rel
python3 -I $S/make_variants.py $G                                          # out_s1/, out_s2/ + vérification
```

Sorties texte : `budget_sweep_n.txt`, `sweep_dedup_n.txt`, `sweep_dedup_nm.txt`, `geo_variants_n.txt`,
`smart_direct.txt`, `dedup_all.txt`, `make_variants.txt`. Chaque script tourne en quelques secondes
(sans textures).
