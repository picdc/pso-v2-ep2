# 369 — Banc : variante imposée en épisode 1 côté DC (phase 284)

_2026-12-22. Demande de la coordination : en Forêt 1 Ultimate, un essai DC sur 2 ou 3 n'a aucune vague (doc 368 §3).
Défaut du banc ou du jeu ? Spec : `specs/284-banc-variante-ep1/`. Banc : `tests/jeu/banc_gc_dc.py`. Test :
`tests/test_banc284.py`. Relevés : `../scratch/p284/banc/`._

## En bref

| Question | Réponse |
|---|---|
| Défaut du banc ou du jeu ? | **Du banc.** La variante demandée n'était pas imposée en épisode 1 |
| Essai vide | variante tirée au hasard par le jeu : [0,1] au lieu de [0,2] ; pas de vague à la position imposée |
| Correction | variante écrite aussi quand `quest_floor_maps_active` vaut 0 ; variante relue après chargement, arrêt si elle diffère |
| Après correction | 5 essais sur 5 en [0,2] ; ep : 4 Booma à chaque essai ; gc : 2 Booma à chaque essai, 0 écart de fiche |
| Mesures touchées | côté DC de la Forêt 1 (phase 261 et 283) : essais sur des variantes mêlées. La Montagne (épisode 2) ne l'est pas |
| Écart ouvert | à monstres égaux, le DC reçoit deux fois plus de coups que le GC (§3) |

## 1. Cause

- `dc_aller` écrivait la variante dans `map_variations[étage]` (8C4F23C0) seulement si `quest_floor_maps_active`
  (8C527F44) vaut 3. Cette valeur est celle du jeu libre de l'épisode 2 (doc 310).
- En épisode 1 hors ligne, elle vaut **0** pendant tout le chargement (relevé à chaque image). Rien n'était écrit : le jeu
  tirait la variante.
- Relevé de 5 essais avant correction : [0,2], [0,1], [0,1], [0,2], [0,1]. Monstres : 2, 0, 0, 2, 0. Chaque essai vide est
  en [0,1].
- Le côté GC écrit la table des étages directement (`gc_aller`) : pas touché.

## 2. Correction (banc seulement)

- Variante écrite à chaque image du chargement si `quest_floor_maps_active` vaut 3 ou 0. La table des étages
  (8C4F2450) reste écrite à 3 seulement.
- Après chargement, la variante est relue. Si elle diffère de la demande : `Panne`, l'essai n'est pas compté.
- Chaque essai note les valeurs vues de `quest_floor_maps_active`, la variante relue et la position finale du joueur.
- Écrans permis : :151 à :159 (coordination) et :93 à :99 (Lieux).
- **Jeu, extension, image : inchangés.**

## 3. Relevés après correction (Forêt 1, Ultimate, variante 0,2)

Mêmes réglages que la campagne 261 : 4 essais, 1 800 trames de coups reçus, 900 de coups donnés. Référence GC : phase 261.

| Côté | Monstres par essai | Coups reçus par essai | Dégâts (normal / critique) | Coups donnés |
|---|---|---|---|---|
| GC (261) | 2, 2, 2, 2 | 21, 16, 21, 23 (moy. 20,2) | 203 / 305 | 364 à 552 |
| DC image ep (261) | 4, 4, 4, 4 | 40, 40, 41, 39 | 543 / 815 (fiches EP) | 0 |
| DC image gc (283) | 2, 2, 2, 2 | 39, 40, 39, 40 (moy. 39,5) | 203 / 305 | 363 à 548 |

- Les fiches et les dégâts sont égaux au GC sur l'image gc. Les positions des Booma sont celles du GC (à 40 unités près).
- **Écart ouvert** : un même Booma frappe toutes les **45 trames** (médiane, 150 intervalles) sur DC, **97** sur GC
  (73 intervalles). Même unité de trame des deux côtés (doc 343 §1). Le doc 380 §5 mettait l'écart de coups reçus sur
  le nombre de monstres : à monstres égaux, il reste du simple au double. Cause non cherchée ici.
- ep, 0 coup donné : déjà le cas à la phase 261. Non cherché.

## 4. Pas vu

- Grottes et Forêt 2 au banc.
- La cause de l'écart de cadence (IA du Booma, recul du joueur, lecture du banc GC toutes les 0,25 s).
