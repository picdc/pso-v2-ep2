# 474 — Classes GC : écran de création et sauvegarde (phase 374)

_2026-12-23. Suite du doc [473](473-classes-gc-modeles.md). HUcaseal 9, FOmar 10, RAmarl 11._

Les trois classes se créent, se sauvent et se relisent comme les autres. Hors ligne seulement : le réseau est la phase 375.

## 1. Ce qu'on voit

- Douze classes à l'écran de choix, dans l'ordre du GC : quatre chasseurs, quatre rangers, quatre forces.
- Portraits du GC (`ccconsole_e.GVM`), découpés et mis à la taille des bandes du DC.
- Noms composés avec les lettres des noms du DC.
- Descriptions en cinq langues. **Ce sont nos textes**, pas ceux du GC.
- Hexagone des trois classes : **notre choix**, à l'échelle du DC. Je n'ai pas trouvé cette table au GC.

## 2. Fichiers

`tools/dc/creation374.py`, appelé par `classes372.py` (même option, `--classes-gc`).

- `CCCONSOLE.PVM` : une 15e texture (GBIX 0x0C374000). Les 14 autres sont inchangées, à l'octet.
- `TEXT*.PR2` et `.PR3` : noms 9 à 11 de la collection 6, et douze lignes à la fin de la collection 11. Le reste se relit à l'identique.
  Le nom sert aussi aux fenêtres d'état, de carte de guilde et de choix de la fiche.

## 3. Code

- Tables à nous : ordre, caméra, hexagone, images, textures (`tables374.cpp`, écrit à la construction).
- Fonctions du jeu reprises : bandes et panneaux de l'écran de choix, fenêtre de confirmation (8C097BCC).
- Menus de costume et de peau (8C098BF8, 8C098F4C) : le cadre tient dix choix. Avec 18 ou 25, la rangée sortait du cadre et le total
  s'affichait mal. On montre maintenant la dizaine du choix courant, avec des nombres à deux chiffres. Jusqu'à dix choix, rien ne change.
- Mag de départ : sa couleur suit le costume ou la peau, pas la classe. Rien à changer.

## 4. Contrôles

- `tests/test_creation374.py` : 5 tests.
- Image : « contrôle : OK ». Marge de l'extension : 39 872 octets (48 032 avant).
- Panneau des trois classes photographié dans les cinq langues.
- 245 fichiers de quête identiques à l'octet à ceux de la phase 373.
- Flycast, trois classes : choix, panneau, menus, nom, confirmation, ville, sauvegarde. Puis une nouvelle partie relit la carte :
  même nom, même tenue, même classe, à l'octet dans la fiche. Le petit modèle s'affiche au choix de la carte.

## 5. Pas vérifié

- La console réelle.
- Le salon d'habillage (« DRESSING ROOM ») avec les trois classes.
- Les fenêtres de carte de guilde : phase 375.
