# 465 — Rais de lumière des jungles (phase 355)

_2026-12-23. Suite du doc 427. Code : `ext/zone355/komorebi.cpp`, `tools/dc/zone355.py`. Test : `tests/test_rais355.py`.
Brouillon : `../scratch/p355/`._

## En bref

- Les rais de lumière sous les arbres sont là : Jungle Nord (31), Jungle Est (30), Montagne (6 par variante), Côte (23).
- Lumière ajoutée à l'écran, même caméra que sur GC : 11,02 contre 11,06 en Jungle Est, 2,27 contre 2,25 en Jungle Nord.
- Coût : environ 4 Ko de tas, 1 024 octets d'extension. Cadence : −0,6 image en Jungle Est, rien de net ailleurs.

## 1. Le GC et le DC diffèrent

La classe 0x85 existe des deux côtés (DC : `TKomorebi`, 8C081A8C à 8C081C14). Lu dans PsoV3.dol :

| | DC (Forêt) | GC |
|---|---|---|
| Facteurs x, y, z du placement | x : vitesse, y : décalage de la texture | échelle (z, y, z) ; partie entière de x : pas de la texture |
| Défilement | chaque rai a le sien | un pas par image pour tous |
| Éclairage | aucun (drapeau de bande) | la lumière de zone assombrit le rai |

On garde le constructeur du DC, avec le modèle du GC (`bm_fe_obj_komo.bml`), et on remplace la mise à jour et le dessin.

## 2. Un piège : le défilement du DC

`cnk_scroll_uv_by_texture_id` (8C0344F0) attend la bande juste après le bloc de texture. Nos modèles convertis ont un bloc de matière
entre les deux : la fonction lit la matière comme une bande et le jeu se fige à la première image. Le module a son propre défilement.
**À retenir pour tout modèle converti dont la texture défile.** Le décalage reste entre 0 et 255.

## 3. La teinte

Sans correction, les rais du DC étaient trois fois trop clairs. Mesure : dans Dolphin, on éteint les rais en changeant une constante du
jeu (distance minimale, 805D8090), et on soustrait les deux images. Même chose dans Flycast, même place et même caméra.

| Carte | Part de la lumière brute sur GC | Méthode | Teinte |
|---|---|---|---|
| Jungle Est | 0,29 à 0,31 | images DC et GC | 0x50 |
| Jungle Nord | 0,13 à 0,16 | images DC et GC | 0x20 |
| Montagne | 0,25 à 0,35 (9 cases seulement) | calcul avec la caméra du GC | 0x50 |
| Côte | 0,33 à 0,35 | calcul avec la caméra du GC | 0x50 |

Le calcul projette les rais et leur texture ; il rend le DC brut à 6 % près (corrélation 0,92).
La teinte est une constante mesurée, pas l'éclairage du GC refait.

## 4. Mesures

Flycast, étages avec rais. Libre au plus bas, tas principal et `obj_heap` :

| | tas principal | `obj_heap` |
|---|---|---|
| Jeu libre | 355 872 (Jungle Est) | 227 800 (Montagne) |
| q216 | **195 584** (Jungle Est) | 277 704 (Côte) |
| q494 | 252 992 (Jungle Est) | 251 048 (Montagne) |
| q239 | 570 112 | 337 112 |
| q201 | 475 104 (Côte) | 348 024 |

- TA : 0,79 de 0x10F700 au plus.
- Cadence moyenne sans puis avec, mêmes vues (q494) : Jungle Est 24,56 et 23,94 ; Jungle Nord 27,19 et 27,06 ; Côte 30,14 et 30,00 ;
  Montagne 30,85 et 30,85.
- Ces mesures datent d'avant la teinte, qui ne change que des couleurs. Le jeu libre a été rejoué sur l'image finale.

## 5. Mots du jeu et octets

- Aucun mot du jeu modifié. Une entrée de création (0x85) et une paire de ressources de plus dans les tables de la zone 0x12.
- Extension : 1 024 octets. Fin de la bss à 8CFE9080, marge 93 056.
- Disque : `ZONE355_KOMO.BML` (3 840 octets) et cinq `MAP_JUNGLE*D.DAT` plus longs. **Fichiers de quête identiques à l'octet.**

## 6. Reste à voir

- Dans Flycast par défaut, des blocs sombres se voient dans le feuillage derrière un rai. Ils disparaissent avec le tri par pixel, plus
  proche de la console.
- Rien n'est essayé sur console. La Forêt de l'épisode 1 n'a pas été rejouée ; son code et son modèle ne changent pas.
- Les 0x85 placés dans les quêtes restent retirés (`quest320.py`).
- Suite : 1116 tests, 0 échec, 17 sautés.
