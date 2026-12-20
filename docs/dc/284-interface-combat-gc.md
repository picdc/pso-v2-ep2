# 284 — Interface de combat de PSO Ep1&2 sur Dreamcast (phase 171)

_2026-12-20. Demande de l'utilisateur : l'interface de combat GC après les objets manquants. Même contenu, apparence GC.
Code : `ext/ui171/`. Images : `tools/dc/ui171.py`. Disque : `tools/dc/zone171.py`. Tests : `tests/test_ui171.py`._

## En bref

- Plaque du joueur, plaques des coéquipiers, palette d'actions, radar et boussole ont l'apparence GC.
- Menus : barres arrondies, lueur de la ligne choisie, icônes d'état GC.
- **Vu dans Flycast** : Jungle Est, ville et Forêt 1, seul et à deux consoles (newserv local isolé).
- Coût : 36 864 octets de VRAM (mesuré : 1 345 760 → 1 308 896 libres à la Jungle Est), environ 3,5 Ko d'extension.
- Restent au style DC : curseur de visée (`f256_carsol` sur GC), cadre de la carte en grand.

## 1. Ce que fait la GC (lu dans `PsoV3.dol`)

| Élément | Fonction GC | Place | Texture |
|---|---|---|---|
| Plaque du joueur | 8027090C, parties 804D1188 | (28, 37), 228 × 76 | `b256_mainmenu` (0, 0) |
| Anneau de photons | 8026FA8C | centre (44, 30,5), rayon 26, arc 0xD700 | polygones |
| Coin d'écran haut gauche | 8027090C | (0, 0), 69 × 80 | `b256_mainmenu` (118, 80) |
| Coéquipiers | 8030B488, parties 804E8658 | (30, 116), 114 × 46, tous les 55 points | `b256_mainmenu` (0, 180) |
| Palette d'actions | 802433B4, parties 804CE240 | (471, 337), 150 × 107 | `f256_hyouji_c`, plaques de `f256_hyouji_a` |
| Coin d'écran bas droit | 802433B4 | 71 × 83 | `f256_hyouji_c` (0, 163) |
| Radar | 801FADFC, 801FAC48 | carré (480, 64), 128 × 128, noir à 25 % | `RaderMapFrame.GVM` |

Le radar GC **n'a pas de cadre** : un carré assombri, et la boussole dans son coin bas droit.

## 2. Portage

- **Textures.** Deux textures VQ suivent les onze de `F256_HYOUJI.PRS` : `b256_mainmenu` telle quelle, et `ui171_palette`,
  composée. VQ : pas de palette à charger (les 1 024 couleurs de la console sont prises) et 18 Ko chacune au lieu de 128.
  La liste de textures du jeu n'a que 11 places : le mot 8C0DB4E8 désigne une liste de 13 dans l'extension.
- **Fenêtres.** Définitions et rendus de l'extension, posés dans les vtables. Les tâches du jeu tournent telles quelles ;
  l'extension remet ensuite à leur place les parties que le jeu place en dur. Le repère des parties est à (9, 13) de la
  position de la fenêtre.
- **Coéquipiers.** Contenu de la phase 143 (`ext/ui143/party.cpp`), avec la vraie plaque au lieu du cadre ordinaire.
- **Radar.** `rader_map_draw_corner_frame` (8C102614) est remplacée. Boussole GC ajoutée à `RaderMapFrame.PVM` ; l'aiguille,
  additive sur GC, a son noir rendu transparent.

- **Menus.** `f256_hyouji_b` a la même disposition sur les deux disques. Les trois barres (160 × 27), les deux lueurs
  (48 × 18) et les icônes d'état sont remplacées dans la texture du jeu : aucun code. La palette de la phase 159 passe de
  146 à 235 couleurs sur 240, sans perte.

## 3. Écarts voulus avec la GC

- **Hexagones.** La GC montre B rouge, A vert, X blanc. Sur la manette DC ces couleurs désigneraient d'autres boutons : de
  gauche à droite, X jaune, A rouge, B bleu, comme l'ancienne palette.
- **Action de Y.** Elle prend la plaque en haut à gauche, comme sur GC : parler, page, se joindre au Photon Blast.
- **Icônes d'état** décalées de 6 points à droite, sinon la première passe sous la plaque.
- Le fond de la boussole ne change pas de teinte (il clignote légèrement sur GC).

## 4. Essais

- Jauge de photons à 40, 245 et 500 ; PV sous 20 % ; quatre icônes d'état ; touche R ; menu Start, Item Pack et Equip ouverts.
- Partie à deux : plaque, niveau, nom et PV du coéquipier, marques de couleur.
- **Pas essayé** : console ; trois coéquipiers ; plaques « page » et « se joindre » en jeu (vérifiées par les tests) ;
  carte en grand ; marque de chaîne de Photon Blast.
