# 317a — Phase 197 : Fonds marins, mesure de la mémoire

_2026-12-21. Demande de la session de coordination : mesurer d'abord (doc 21 §2, doc 11). Outil : `tools/dc/zone197.py` (image de
mesure, hors dépôt : `../scratch/p197/`)._

**Correction (étude 340 de la session de coordination, `docs/dc/340-cartes-plus-legeres.md`)** : le D.REL n'est pas gardé
(`scene_load_d_rel` 8C030C28 le lit, le compile dans le tampon de zone, puis le libère). Le manque réel pour la carte seule est
de **0,53 à 0,70 Mo**, pas 0,64 à 0,72. Les sommes ci-dessous comptent encore le D.REL.

## Ce qui a été essayé

La plus grosse carte, `map_seabed01_00` (Fonds marins haut), est la variante 19 de la zone 0x12, à l'étage 10 du jeu libre de
l'épisode 2. Sans ennemis ; objets propres aux Fonds marins retirés (0x88, 0x92, 0xC0, 0x160, 0x221 à 0x223, 0x2B8) ; le
téléporteur vers le bas mène en ville. Lumière GC de la zone 0x1C.

**Résultat dans Flycast : au chargement de l'étage 10, le jeu revient à l'écran titre.** La carte ne tient pas, même sans ennemis.

## Tas libre mesuré après chargement (Flycast, `tas()` sur syMalloc)

| Étage | Carte | Tas libre | Plus grand bloc |
|---|---|---:|---:|
| 0 | Labo | 1 296 544 | 1 296 544 |
| 1 | Temple Alpha | 639 840 | 600 256 |
| 4 | Vaisseau Beta | 371 712 | 321 952 |
| 6 | Jungle Nord | 493 600 | 372 160 |
| 9 | Côte | 337 408 | 296 160 |
| 7 | Jungle Est | **50 464** | 19 680 |

## Taille des cartes converties (DC, octets)

| Carte | N.REL | C.REL | R.REL | D.REL | Somme |
|---|---:|---:|---:|---:|---:|
| Jungle Nord `jungle02_00` | 787 744 | 181 984 | 12 288 | 405 120 | 1 387 136 |
| Jungle Est `jungle03_00` | 898 112 | 299 488 | 5 824 | 391 488 | 1 594 912 |
| Côte `jungle05_00` | 860 992 | 142 336 | 10 240 | 453 568 | 1 467 136 |
| **Fonds marins haut `seabed01_00`** | **1 254 848** | **769 088** | 27 680 | 470 464 | **2 522 080** |

Place laissée à la carte (tas libre + carte de l'étage) : 1,80 à 1,88 Mo (Côte 1 804 544, Jungle Nord 1 880 736, Jungle Est
1 645 376 + 263 088 de modèles Gi Gue et Mericarol). **Manque pour la carte seule : 0,64 à 0,72 Mo.** Il faut ajouter les
modèles des ennemis des Fonds marins, non portés (Dolmolm, Morfos, Recon, Sinow Zoa/Zele, Deldepth ; Delbiter et Epsilon le sont
déjà) : 0,3 à 0,6 Mo estimés d'après les familles de la jungle. **Manque total : 0,9 à 1,3 Mo.**

Fichiers GC : Fonds marins bas (`seabed02`) a un `n.rel` 6 % plus gros et un `c.rel` comparable : même ordre. Le `c.rel`
grossit de ×1,46 à la conversion (527 Ko GC → 769 Ko DC) ; il pèse 2,6 à 5 fois celui des jungles.

## Leviers, chiffrés

| Levier | Gain | Niveau | Coût |
|---|---:|---|---|
| A. Ne pas charger, hors Temple et Vaisseau, les 7 fichiers de la GSL du Temple aux noms d'ennemis Ep1 | estimé 0,91 Mo ; **mesuré 0,16 à 0,28 Mo** (phase 197, doc 317) | taille mesurée ; « inutiles ailleurs » supposé | moyen : liste de la GSL par étage. Profite aussi à la Jungle Est (50 Ko libres) |
| B. Géométrie `nm.rel` (multijoueur) au lieu de `n.rel` | ~0,26 Mo (−21 %) | mesuré sur fichiers GC | faible ; carte un peu moins détaillée |
| C. Réserve de l'extension réduite (211 Ko libres sur 512) | jusqu'à ~0,2 Mo | mesuré | moyen ; prend la marge de la session Objets |
| D. `demo_record_buffer` libéré hors démo | 0,13 Mo | taille mesurée | faible |
| E. Tampon `d.rel` plus petit (plus de `n.rel`, moins de tampon) | 0,2 à 0,5 Mo | supposé | faible ; rendu plus lent |
| F. Collision plus compacte (`c.rel` ×1,46 à la conversion) | inconnu, jusqu'à 0,24 Mo | supposé | à étudier dans le convertisseur |

Proposition : **A + B** (≈ 1,17 Mo) couvrent la carte et une partie des ennemis ; **D** en plus si les ennemis pèsent lourd. A
est le seul levier qui ne retire rien à l'écran (si l'hypothèse tient), et il soulage aussi la Jungle Est.

## Pas mesuré

- La pointe pendant le chargement (le tas est relevé après).
- Les modèles des ennemis des Fonds marins (non convertis).
- La VRAM et la RAM son (marges confortables dans le journal de construction : VRAM +0,34 Mo).
