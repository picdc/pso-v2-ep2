# 12 — Différences Ver.2 / Ep1&2 et candidats à l'import

_2026-12-19. Étude ; le lot A du §2 a été construit ensuite (phase 159, `docs/dc/261-ui-arrondie.md`). Synthèse des docs 02, 03, 07, 11 et `docs/dc/`, plus une lecture
nouvelle : l'interface arrondie (§2)._

**Mesuré** = lu dans le code, les disques ou nos sorties ; **supposé** = déduit. Rien n'a encore tourné en jeu
(docs/dc/260).

## 1. Différences

| Domaine | Ver.2 DC | Ep1&2 GC | État du portage |
|---|---|---|---|
| Code du jeu | 1 148 vtables | 674 classes communes, 327 propres | même source recompilé (docs/03) |
| Zones | 18 | 36 (18 à 35 : Ep2) | table étendue à 19 ; Montagne (`jungle04`) portée |
| Ennemis Ep2 | 0 | 15 familles | 6 portées : Dolmolm, Gibbon, Gibbles, Merillia, Gee, Sinow Berill |
| Boss Ep2 | 0 | 4 (Gal Gryphon, Olga Flow, Barba Ray, Gol Dragon) | aucun |
| Objets | 228 modèles | 303 modèles ; 207 objets hors des bornes DC | 1 arme (DARK BRIDGE) |
| Équilibrage | — | 565 objets communs, 170 aux mêmes valeurs | non repris |
| Interface | cadres biseautés bleus | cadres arrondis turquoise, plaques redessinées | §2 |
| Fenêtres nouvelles | — | échange, tableau d'informations, coût, messages défilants | coût, messages et équipe portés (143) |
| Écran partagé à 4 | non | oui | écarté (docs/11 §5.2) |

Ennemis restants : Mericarol, Gi Gue, Del Depth, Delbiter, Morfos, Recobox/Recon, Sinow Zoa, Epsilon, Ill Gill.

## 2. Interface arrondie

### 2.1 L'arrondi est dans la texture (mesuré)

- `TWindowBase_draw_frame` : DC 8C0DB938, GC 802457E0 (et `_row` 8C0DBB64 / 802455AC). Même algorithme, mêmes UV :
  neuf morceaux de 32 × 32 pris dans le carré (0, 0)-(96, 96) de la texture 1 (`f256_hyouji_b`, 256 × 256, 8 bits).
- Ce carré contient le cadre biseauté sur DC et le cadre arrondi sur GC.
- Cette fonction sert aux menus et à la plupart des sous-fenêtres (`TWindowMenu_render` compris).
- La GC ajoute un reflet animé (8024540C), facultatif.

### 2.2 Ne pas échanger les fichiers entiers (mesuré)

Les planches sont réorganisées : le curseur de menu est en (194, 48) sur DC, en (151, 57) sur GC (et dans la
texture 2). Remplacer `F256_HYOUJI.PRS` casserait curseurs, icônes et plaques. Il faut composer une planche :
celle du DC, avec le carré du cadre GC.

### 2.3 Palette (mesuré)

- La palette des fenêtres (0x100..0x1FF) est pleine : 256 entrées sur 256. 6 des 11 couleurs du cadre GC y manquent.
- Planche DC + cadre GC : 146 couleurs en ARGB4444.
- Appels `njSetPaletteData` du jeu : 0x000 (16), 0x080 (128), 0x100 (256), 0x200 (16), 0x300 (16).
  0x310..0x3FF : 240 entrées sans usage recensé.
- Donc : indices 16 à 255, banque 0x30 pour la texture 1. Changements de code : charger cette palette, et
  `njSetPaletteBankNum(1, 0x30)` au lieu de 0x10 dans 8C0DB3A0. Même taille en VRAM et en RAM.

### 2.4 Lots

| Lot | Contenu | Travail |
|---|---|---|
| A | cadres arrondis | planche composée, palette, petit patch de 8C0DB3A0 |
| B | barres de sélection, curseur, plaques simples | texture ; coordonnées DC à reprendre (8C312E70, `window_draw_frame_quads`) |
| C | plaques d'état du joueur et des coéquipiers, palette d'actions | texture `b256_mainmenu`, disposition et code ; suite de la phase 143 |

`f256_hyoujismall` (une seule texture) ne sert qu'à la création de personnage (8C034618), sans ces cadres.

Défaut de la table d'appariement : `gc-dc-match.tsv` apparie 80256654 à 8C0DBCF0
`TWindowAddition_draw_frame` (score 1,11). C'est faux : 80256654 dessine une jauge. Table non modifiée.

Brouillon : `../scratch/etude-ui-arrondie/` (planches, simulation `mock.png`, scripts).

## 3. Ordre proposé

1. Essayer en jeu la Montagne (phase 154) : elle valide carte, ennemis, extension, son et RAM d'un coup.
2. UI, lot A.
3. `jungle01` (CCA, nom supposé ; marge de tas 0,55 Mo avec l'extension) : sa table de création a 7 familles, les
   5 de la Montagne plus Mericarol et Gi Gue, à écrire.
4. UI, lots B et C ; puis Barba Ray (1,34 Mo, la plus légère des zones de boss).
5. En dernier : Seabed, au-dessus du budget de 0,5 à 0,7 Mo avec l'extension.
