# 269 — Jungle Nord et Centre de contrôle (phase 166)

_2026-12-19. Suite de `268-montagne-rochers.md`. Image : `pso/scratch/p166/gdi/disc.gdi`, piste 3 `9b2094ca…`.
Outil : `tools/dc/zone166.py`. Essai console à faire._

## 1. Ce qui est ajouté

Même quête, même guide. Il demande d'abord la zone, puis le parcours : Mountain (4), Jungle North (3), Control Center (3).

| Parcours | Étage DC | Placements GC | Ennemis | Sortie |
|---|---|---|---:|---|
| 1 à 4, Montagne | 0x11, 0x10, 0x0A, 0x09 | `map_jungle04_*` | phase 164 | phase 164 |
| 5, Jungle Nord | 0x08 | `map_jungle02_00_off` | 36 | (70, 5, -110) |
| 6, Jungle Nord | 0x07 | `map_jungle02_01_off` | 37 | (-265, -16, -185) |
| 7, Jungle Nord | 0x06 | `map_jungle02_02_off` | 36 | (-744, 32, -821) |
| 8, Centre de contrôle | 0x05 | `map_jungle01_00_off` | 19 | (-1800, 50, 560) |
| 9, Centre de contrôle | 0x04 | `map_jungle01_01_off` | 18 | (-1800, 50, 560) |
| 10, Centre de contrôle | 0x03 | `map_jungle01_02_off` | 18, dont 15 atteignables | (-1800, 50, 560) |

Les nouvelles cartes sont des variantes de la zone 0x12, comme les deux de la Montagne. Ennemis, objets et sons sont
communs. La texture, l'animation de texture (`.TAM`) et la lumière changent avec la variante (`map_variations[18]`).

- Parcours 10 : l'événement 53 (3 ennemis, vagues 4 et 5 de la salle 5) n'est appelé par aucun objet ni événement du jeu
  GC. C'est le seul cas des neuf parcours hors ligne de `jungle01` à `jungle03`.
- Au Centre de contrôle, des Sinow Berill tombent du plafond : leur hauteur GC est gardée.
- Lumière du Centre de contrôle : entrée 0x17 de `lightentry.bin`, couleur (0,3 ; 0,3 ; 0,7), ambiante 0,15. Personnages
  et caisses sont donc très sombres. Les valeurs sont celles du GC ; le rendu GC n'a pas été comparé.

## 2. Défaut trouvé dans le convertisseur de cartes

Le Centre de contrôle bloquait le jeu au chargement. Dans un `.rel`, notre convertisseur lisait un pointeur vers la
position 0 comme « pas de pointeur » et ne l'inscrivait pas dans la table des adresses. Le bloc posé en tête était perdu :

| Fichier | Bloc perdu |
|---|---|
| `n.rel` | premier objet dessiné ou animé |
| `d.rel` | premier objet compilé |
| `c.rel` | premières données de collision |
| `r.rel` | première pièce du radar |

**Toutes les cartes converties depuis la phase 152 sont touchées, Montagne comprise.** Au Centre de contrôle, l'objet
perdu avait une texture animée : `cnk_model_set_texture_id` (8C0345CC) parcourait alors de la mémoire quelconque sans fin.

Correction (`tools/convert/maps.py`) : 32 octets nuls en tête de ces quatre fichiers. `t.rel` et les mouvements ne
changent pas.

## 3. Contrôles

- `tests/test_zone166.py` : menu, étages, plafond, lumière, aucun objet en position 0. `test_maps.py` : pas d'échec.
- Suite complète : 0 échec (15 tests longs sautés).
- Image 165 refaite avec les outils modifiés, seule la correction du §2 étant désactivée : piste 3 `4ee6ccf6…`, identique.
  Avec la correction, les images 152 à 165 changent ; elles n'ont pas été refaites.

Flycast, écran virtuel, joueur déplacé par le pilote et ennemis achevés par lui :

| Contrôle | Résultat |
|---|---|
| guide | les deux listes s'affichent, les six nouveaux parcours s'ouvrent |
| ennemis vus | 36/36, 37/37, 36/36, 19/19, 18/18, 15/15 atteignables |
| portes | interrupteurs de toutes les vagues posés ; parcours 7 : les 4 portes ouvertes |
| serrure 0x90 (parcours 7) | une pression pose l'interrupteur 110, qui ouvre la porte (-96, 0, -525) |
| sorties | les six ramènent en ville |
| tas libre | Jungle Nord 301 Ko, Centre de contrôle 698 Ko, Montagne 572 640 octets ; stable après une dizaine de zones |

## 4. Pas fait, pas vu

- Console, sons, combat normal de bout en bout, parcours à pied entre les salles.
- Laissés de côté : grande porte du Centre de contrôle (0x204), téléporteur de boss (0x19, remplacé par une sortie),
  0x20A, 0x2BA, capsule (0x229), brouillard (0x18), icônes radar (0x27).
- Étages libres : 1 et 2 seulement. La Jungle Est et la Côte demandent une autre quête ou moins de parcours.
