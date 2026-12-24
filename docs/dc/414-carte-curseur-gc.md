# 414 — Carte en grand et curseur de verrouillage au style GC (phase 299)

_2026-12-22. Décision de la coordination d'après les docs 360 et 361. Spec : `specs/299-carte-curseur-gc/`.
Code : `ext/carte299/`. Outil : `tools/dc/carte299.py`, branché dans `tools/dc/zone249.py` (configure, avec `--gc-files`).
Tests : `tests/test_carte299.py`._

## En bref

- Carte en grand : titre du GC (« Mountain Area »), aide sur quatre lignes, boussole GC à la place de l'hexagone.
- Curseur de verrouillage : liseré noir du GC derrière le modèle du DC. Couleurs du DC gardées.
- Restent au DC : cadre des fenêtres, bordure intérieure de la carte, flèches (identiques), menu Start, titre en mode défi.
- Vu dans Flycast (jungle Ep2, étage 8, variante 1,1) : titre, aide, boussole, liseré noir du verrou.
- Coût : 4 336 octets d'extension, 11 mots posés par le talon (§5).

## 1. Titre

- GC : `dc_get_area_name_text` (80132B88) lit la collection 9 du fichier de textes, par la table 8043E650 (36 zones).
  Zone 0xB en Ultimate : celle de 0xE, comme sur DC (8C04C9D4).
- Le GC a ses titres en cinq langues. Allemand, français et espagnol : mêmes textes que l'anglais. Japonais : propres.
- Épisode I : les titres GC sont en capitales (« FOREST 1 »). Repris tels quels : c'est ce que montre le GC.
- Zone DC 0x12 (épisode II) : variante -> zone GC par `zone154.LIGHT_ZONES` (zone GC de la lumière de chaque variante,
  la même que celle du nom ; 28 variantes à ce jour, Côte de nuit comprise). Labo (variante 1 de la ville) : « Lab ».
- Portage : le mot 8C1D5D4C (constructeur de `TWindowSubAreaMapDisp` appelé par `TWindowSubAreaMap`) vise
  `ext299_map_disp_ctor`. Il appelle le constructeur du jeu, puis remplace le titre (tampon `new[]`, libellé de 0x24 octets,
  comme le jeu). Le mot 8C1D7FD4 reste à `ext175_area_name` (phase 175), que garde aussi le téléporteur.
- Hors table (variante inconnue, zone hors bornes, mode défi) : titre du DC.

## 2. Aide du zoom

- GC 802712B4 : textes 0x11B et 0x11C de la collection 10 (« L Button\nZoom in »), à (+487, +41) et (+487, +97) de la
  fenêtre. Cinq langues (« Bouton L / Zoom av. », « L-Taste / einzoomen »…).
- DC 8C1D8138 : « L:Zoom in » et « R:Zoom out » en dur, en (494, 288), anglais seulement.
- Portage : la vtable de `TWindowSubAreaMapDisp` (8C282408, render) vise `ext299_map_render` : rendu du DC, aide du GC.
  Quatre lignes en (495, 297), (495, 317), (495, 353), (495, 373) : fenêtre DC (8, 256) plus les écarts du GC ;
  interligne 20, comme le DC. Langue : `language` (8C477C88).

## 3. Boussole

- GC (rendu du radar 801FB1F4, mode 1) : boussole du radar (801FAC48), base en (450, 383) + (16, 16), aiguille en
  (450, 373) + (16, 27), aiguille droite (angle remis à 0 en carte en grand). Pas de bordure intérieure.
- DC 8C102810 `rader_map_draw_full_frame` : bordure (quatre quads) et hexagone (deux quads de la texture 1).
- Portage : détour de 8C102810 vers `ext299_full_frame`. Bordure du DC gardée ; boussole GC de la phase 171
  (textures 2 et 3 de `RaderMapFrame.PVM`, `ext171_compass_anim`) en (466, 399) et (466, 400), mêmes priorités que le radar.

## 4. Curseur de verrouillage

Faits (lecture du DOL et des preuves DC) :
- `obj_f_maincarsol.nj` est **identique** au modèle DC 8C2EE3B4 (vlist et plist, octet pour octet ; vérifié à chaque
  construction par `carte299.check_main`).
- `obj_f_zakocarsol.nj` est chargé par le GC (8013DEB4) mais **jamais dessiné** : aucun pointeur ne le garde. Pas porté.
- `obj_f_blackcarsol.nj` : chevron un peu plus grand, un peu derrière (z = −0,041). Le GC le dessine en noir opaque
  (entrée 5, ARGB 1, 0, 0, 0) juste avant le modèle principal :
  - curseur principal (8013B7E8) : pour chacune des trois pièces, seulement à pleine opacité (alpha > 0,99999) ;
  - marque des cibles secondaires (8013DA5C) : toujours.
- Sa texture GC (`f008_white_npr01`, 8 × 8) est blanche et opaque : retirée, avec les UV (bande 65 -> 64).
- Flèche du lobby : le GC dessine ce même modèle, seul et dans la couleur du joueur. Portée à la phase 421 (doc 531).

Portage :
- Modèle noir converti à la construction (`tools/convert/nj.py`), écrit en C dans le dossier de travail
  (`ext299_black_object`, 220 octets).
- `LockOn_draw_action_marker` (8C0D9608) et `TMainCursor_draw_target_marker` (8C0DAE20) : copies des preuves
  (`TLockOnCursor.cpp`) avec le liseré noir avant chaque dessin du modèle, comme le GC ; détours.
- Couleurs : palette du DC (8C312DA4) inchangée ; seul le noir est ajouté (`ext299_black`).
- Correction du doc 360 §2.2 : l'entrée 2 du DC est jaune (1, 1, 1, 0), pas blanche.

## 5. Coût

Mesuré sur l'image zone249 (`--equilibrage gc`) :

| Partie | Octets |
|---|---|
| `carte299.cpp` (.text + données) | 1 768 |
| `carte299_gc.cpp` (textes : 1 043 ; index, variantes ; modèle noir : 220) | 1 696 |
| copies de `LockOn_draw_action_marker` et `TMainCursor_draw_target_marker` | 280 + 592 = 872 |
| **total** | **4 336** |

Mots posés par le talon : 11 (deux mots, trois détours de trois mots). Pas de .bss. Rendu : quatre lignes de texte au lieu
de deux, deux sprites au lieu de deux quads ; curseur : un petit modèle de plus par pièce (quatre sommets).
Marge de l'extension après la phase : 173 376 octets.

## 6. Essais

- `tests/test_carte299.py` (qemu, textes d'essai) : titre par zone, Ultimate, langue inconnue, hors table ; constructeur
  (titre et libellé remplacés, anciens libérés) ; mode défi ; aide en quatre lignes ; boussole (deux sprites, base puis
  aiguille ; rien sans textures) ; curseur principal (noir avant chaque pièce à pleine opacité, rien en fondu) ;
  réservoir de textes.
- Flycast, écran :157, réseau vide (`../scratch/p299/photos.py`) : carte en grand ouverte, trois écarts au Merillia.
  - Carte : « Mountain Area », « L Button / Zoom in / R Button / Zoom out », boussole verte dans le coin de la carte.
    Côte à côte avec la photo GC de la phase 246 : même allure (`carte-gc-dc.png`).
  - Verrou : triangles rouges bordés de noir (`verrou-avant-apres.png`, avant : photo DC de la phase 246).
- Photos hors dépôt : `../scratch/p299/photos/`.
- **Pas vu** : marque des cibles secondaires (cible d'action en plus) ; titre japonais, allemand, français, espagnol ;
  Labo ; zoom L / R ; console réelle. Pas de nouvelle photo GC du verrou (personnage GC sans arme, doc 361).
- L'écusson près de l'épaule (jaune en 246, violet ici) est là sans cible : ce n'est pas le curseur.

## Note de la phase 304 : la carte au Labo

Vu dans Dolphin : au Labo, le GC grise « Area Map » et répond « Area Map cannot be used here. », comme le DC. Au Temple, la ligne est
active. Pas d'écart. Le titre « Lab » (§1) ne peut donc pas s'afficher.
