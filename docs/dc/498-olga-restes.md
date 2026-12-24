# 498 — Restes d'Olga Flow : carrés blancs, cadence de la forme 2, rochers (phase 338)

Suite du doc 493 §4. Outil : `tools/dc/zone193.py`. Code : `ext/enemy193/effets338.cpp`.

## 1. Carrés blancs

Une particule cherche son image par identifiant dans la liste `effect_nt` (`effect_nt_find_index`, 8C0A0630). Un identifiant absent
rend le rang 0 : une icône de clavier logiciel, étirée en carré. Quatre images du combat existent sur GC et pas sur DC :

| Identifiant | Nom | Particules | Place prêtée |
|---|---|---|---|
| 785591 | `f128_granz_aln16` | 0x212 | 50 (752401) |
| 785911 | `f032_fog_npn01` | 0x21A, 0x224, 0x229 | 2 (752703) |
| 785997 | `f064_lens01resize_apn01` | 0x225 | 8 (752704) |
| 785601 | `f064_megido_apr01` | 0x21F | 27 (799704) |

- `ZONE338_FX.PVM` (12 608 octets) porte ces quatre images. Le module d'Olga Flow le charge à l'entrée de l'arène.
- Il prête quatre places de la liste, et les rend à la sortie : l'effet de chargement de quête, deux icônes du clavier logiciel et le
  feu d'artifice. Aucun de nos objets du combat ne les emploie.
- Chaque place a un **genre de sprite** (8C2FB91C, 0x28 octets) : nombre de vignettes, sorte droite ou tournante, demi-taille. Sa file
  de dessin est créée au démarrage pour ce nombre et cette sorte. `granz` est une planche de 16 vignettes : dans une place d'une
  vignette, elle paraît d'un bloc, et changer le nombre bloque le jeu. Chaque image va donc dans une place de même genre ; seule la
  demi-taille est prêtée. Le module vérifie le genre avant de prêter.

Le carré noir de la forme 2 (doc 313 §7) a sans doute la même cause (0x21F et 0x225). Il n'a pas été revu depuis.

## 2. Forme 2 à 21 images/s

Mesuré en coupant le dessin classe par classe, à quatre personnages : sans le décor, 30 images/s ; sans les joueurs, 30 ; sans Olga
Flow, 21. Le décor envoyait 27 000 sommets par image, dont presque aucun à l'écran. La salle 2 est faite d'une trentaine d'objets
centrés sur la salle, un seul de 10 320 points : la caméra est toujours dans leur sphère, rien n'était écarté.

- `cli.py map --split-direct SEUIL,TAILLE` étend aux objets compilés (`d.rel`) la découpe de la phase 309, qui ne touchait que
  `n.rel`. La découpe se fait triangle par triangle : les bandes du GC font le tour de la salle.
- Un morceau compilé garde ses points ; le centre de sa sphère va dans son modèle. Un morceau hors du tampon de compilation passe dans
  `n.rel`, posé à sa place.
- Réglage de `map_boss06` : objets de plus de 1 200 points, en morceaux de 600. Les autres cartes ne changent pas.

Quatre personnages, Flycast, `gdi6` de la 337 contre la 338 :

| Forme 2 | Avant | Après |
|---|---:|---:|
| Cadence en combat | 21 | 31 à 32 |
| Caméra au bord, toute la salle en vue | 21 | 21 (25 000 sommets au lieu de 34 000) |
| Démo d'entrée | 20 à 21 | 20 à 31 |
| Tas libre au plus bas | 562 Ko | 471 Ko |

Vu : attaques de la forme 1 provoquées en mémoire. Avant, rectangles blancs ; après, colonnes d'éclairs. Les quatre places sont
rendues à la sortie de l'arène (lues en mémoire). Non vu : une deuxième entrée dans l'arène dans la même partie.

Carte : `MAP_BOSS06N.REL` 89 312 → 180 000 octets, `MAP_BOSS06D.REL` 455 168 → 470 560. Module d'Olga Flow : +768 octets. Extension
fixe : 0 octet, fin 8CFF9C00 sur 8CFFFC00. Mots du jeu modifiés : aucun. Les 699 autres fichiers de placements et de quêtes comparés
sont identiques à l'octet.

## 3. Rochers

Vus : ils tombent, se posent avec leurs textures et restent. L'attaque a été provoquée en mémoire. Le défaut venait du BML (doc 493).

Tests : `tests/test_decoupe338.py` (mêmes triangles, sphères), `tests/test_enemy193.py` (images, places, genres).
