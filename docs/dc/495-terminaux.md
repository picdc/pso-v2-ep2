# 495 — Terminal à écran vert (phase 335)

Défauts 4 (« boîte bleue » du Centre de contrôle) et 6 (terminal gris de la Côte) du test global, doc 480. Une seule cause.

## 1. Cause

`TObjComputer` (0x008B) charge deux modèles selon la zone sur GC (8018881C) : `fs_obj_tanmatu02` dans la Jungle, les Fonds marins, la
Côte de nuit et la Tour ; `fe_obj_tanmatu02` ailleurs. Le portage chargeait partout le second, celui de l'épisode 1.

## 2. Correction

- `ext/terminal335/terminal335.cpp` : une ressource de plus dans la liste de la zone. Aux variantes 0 à 5, 17, 19 à 22 et 27, elle
  libère le terminal d'origine et charge celui du GC dans les mêmes variables. L'objet et la libération restent ceux du jeu.
- L'écran défile (v avance de 0,2 par image), comme sur GC. Il faut effacer le blocage au bord de la texture (bits 0x3000) : sinon
  le bas de l'écran devient noir. Corrigé dans `ext334_scroll_v`.
- Non dessiné hors de l'écran.

**Écran « sans lumière ».** Le dessin Easy du DC éclaire tout sommet qui a une normale, même avec le drapeau « sans lumière » : l'écran
était sombre et bleu au Centre de contrôle. `tools/convert/unlit.py` réécrit ces sommets sans normale, en blanc (type 0x23). À utiliser
pour tout objet lumineux converti et dessiné ainsi.

Fichiers ajoutés : `ZONE335_TERM.BML`, `ZONE335_TERM.PVM`. Mots du jeu modifiés : **un**, 8C2703BC (8C086288 → `ext335_terminal_render`).
Extension fixe : +768 octets depuis la 334 (phases 411 à 413 comprises) ; fin 8CFF8480 sur 8CFFFC00. Placements et quêtes : identiques à l'octet (698 fichiers).

## 3. Mesures

Quatre personnages, équipe la plus lourde, Flycast :

| Zone | TA au plus haut | Tas libre au plus bas |
|---|---:|---:|
| Jungle Nord (240 vues) | 0,897 | 757 Ko |
| Jungle Est, autour du pire point connu | 0,939 (exception acceptée : 0,961) | 314 Ko |
| Centre de contrôle | 0,498 | 1 118 Ko |
| Montagne | 0,631 | 793 Ko |
| Côte | 0,780 | 716 Ko |
| Fonds marins haut | 0,698 | 364 Ko |
| Fonds marins bas | 0,650 | 251 Ko |

Pas de mesure à la Tour ni à la Côte de nuit : elles n'ont pas été rejouées.

Tests : `tests/test_terminal335.py`.
