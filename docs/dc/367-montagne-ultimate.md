# 367 — Arrivée de la Montagne en Ultimate sur GC (phase 282, étude)

## 1. Question

Banc p261 (doc 380 §4), Montagne en Ultimate, étage 8, variante imposée 1,1. Le GC pose le joueur en (1180, 45, 1505),
près de deux Ul Gibbon (1106, 44, 1245). Le DC le pose au départ habituel (−385, −170, 55). Existe-t-il, dans les fichiers
GC, un point d'arrivée propre à l'Ultimate ?

## 2. Réponse : non, c'est l'arrivée de la carte `_00`

Points d'arrivée (objets de type 0, `TObjPlayerSet`) de `gsl_set_object.gsl`, en coordonnées du monde. Les positions sont
relatives à la section (u16 en +0xC), plus la position de la section lue dans `map_jungle04_XXn.rel`.

| Placements | Section | Joueur 0 | Joueurs 1 à 3 |
|---|---|---|---|
| `map_jungle04_00_00_off`, `_00_01_off` | 9 (1160, 0, 1480) | **(1180, 44, 1505)** | (1180, 44, 1480), (1200, 44, 1500), (1210, 44, 1480) |
| `map_jungle04_01_00_off`, `_01_01_off` | 1 (−370, 0, 70) | **(−385, −170, 55)** | (−405, −170, 75), (−410, −170, 45), (−430, −170, 65) |

Le point du GC en Ultimate est exactement le joueur 0 de la carte `_00`. Le GC a donc chargé `map_jungle04_00`,
alors que la table d'étages relue par le banc donnait [1, 1].

Rien de propre à l'Ultimate dans les fichiers :
- **Cartes** : listes normale (804C9420) et Ultimate (804C96D0) du DOL. Pour la zone 0x1A, la même liste de 3 cartes
  `map_jungle04_00` à `_02`.
- **Placements** : en jeu hors ligne et en Ultimate (difficulté 805D1790 = 3), le GC lit `SetDataTableOffUlti.rel`,
  pas `SetDataTableOff.rel` (sélecteur 80207C7C ; liste 804C97F0 : Off, OffUlti, On, OnUlti). Mais pour la zone 0x1A,
  les deux tables donnent les mêmes noms (`map_jungle04_0M_0S_off`, M et S de 0 à 2). Les fichiers `_02_*` sont
  absents du disque.
- **Point d'arrivée** : `player_find_spawn_set` (GC 801BE070, DC 8C01E888) suit la même règle des deux côtés :
  ensemble 1, sauf pour les passages de genre 1 ou 2.
- **Tirage des variantes** (GC 802072A0) : pas de cas pour l'Ultimate.

## 3. Ce qui reste à voir (banc, côté GC)

Pourquoi le GC charge `_00` en Ultimate alors que la variante 1 est écrite. Piste : la table d'étages (80514940) est
réécrite après l'écriture du banc, par exemple au lancement de la partie en Ultimate. Contrôle proposé : relire
80514940 + 12 × 8 et l'indice de carte chargé (805D2208, rempli par `scene_reload_area_files` 80206218) **après**
l'arrivée.

Pour comparer au même endroit tout de suite : DC en variante 0,x. C'est la carte `_00`, portée en zone 0x12 (doc 255).

Aucun code ni octet modifié par cette phase.
