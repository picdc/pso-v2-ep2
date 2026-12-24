# 531 — Cadre des menus, bordure de la carte, flèche du salon au style GC (phase 421)

_2026-12-24. Spec : `specs/421-cadres-gc/spec.md`. Code : `ext/cadre421/`, lié par `ext/carte299/core.json`.
Tests : `tests/test_cadre421.py`, `tests/test_carte299.py`. Photos : `tests/jeu/menus421.py`. Suite des docs 261, 284 et 414._

## 1. Ce que voit le joueur

- **Menus** : le fond noir devient le fond rayé turquoise du GC. Un filet cyan entoure la vue du jeu, avec un coin arrondi.
- **Menu Start** : une seule plaque sous celle du joueur, au lieu de six boutons. Ligne choisie en orange, menu parent en cyan.
- **Reflet** : une lueur très pâle passe de temps en temps sur les cadres.
- **Carte en grand** : plus de bordure bleue ; la zone de la carte est assombrie.
- **Salon** : la flèche est un peu plus grande. Ses couleurs sont les mêmes.

Les touches, l'ordre et le contenu des menus ne changent pas.

## 2. Ce que fait le GC, et le portage

Le bord arrondi des fenêtres était déjà celui du GC (phase 159). L'écart venait du reste.

| Élément | GC | Dreamcast |
|---|---|---|
| Fond | 8024C6B0 : carreau de 16 × 16 (19, 239) étiré à gauche et en bas ; coin (1, 239) ; deux filets | `ext421_menu_render`, dans le rendu de `TWindowMainMenu`, vide jusque-là |
| Fondu du fond | 8024C524 : 0,09 par image | idem |
| Plaque Start | 802AD6B4 : quatre morceaux de `b256_mainmenu`, 116 points de large, hauteur selon le nombre de lignes | idem, sous la plaque du joueur, en (29, 84) |
| Ligne | 802ACCCC : 16 points ; barre orange ou cyan | `ext421_command_render` : la fenêtre du jeu garde sa place et ses états ; seul le dessin change |
| Reflet | 8024540C et 80245258 : une ligne sur quatre, additive ; départ toutes les 1 à 2 secondes (80245B94) | `ext421_frame_end`, après le tracé du cadre (8C0DB938) |
| Carte | 801FADFC, mode 1 : (32, 288), 448 × 128, noir à 25 % | `ext421_map_shade` |
| Flèche du salon | 801C70C4 : un seul modèle, `obj_f_blackcarsol` (8013E550), dans la couleur du joueur ; 13 couleurs identiques | un mot : 8C03B5C4 vise `ext299_black_object`, là depuis la phase 299 |

Les images viennent toutes de `b256_mainmenu`, déjà dans la VRAM (phase 171). **Aucune texture en plus.**

## 3. Écarts gardés

- Le GC dessine les mots du menu Start avec des images. Ici, c'est la police du jeu, resserrée à la largeur de la plaque.
- Le bord de la vue 3D est franc. Au GC, elle s'efface un peu sous le fond.
- Le contour tracé pendant l'ouverture d'une fenêtre (un huitième de seconde) garde ses coins coupés.
- Le menu garde les entrées du DC : ni Status, ni Trade Window, ni Info Board.

## 4. Coût

- Extension : **1 664 octets** (marge 5 120 -> 3 456, sans la phase 341). Le code est compilé avec `-cw_inline noauto` : 1 072 octets
  de moins que sans cette option.
- TA (sonde de la phase 316, Forêt 1, neuf menus) : au plus 0,010 de plus ; pic 0,186. Menu fermé : aucun changement (0,162).
- Cadence : 121 images dessinées sur 240, avant et après.
- VRAM : aucune texture en plus. Tas : rien n'est alloué.

## 5. Vérifié

- qemu : `test_cadre421`, `test_carte299`.
- Flycast : neuf menus, avant et après ; photos du GC pour cinq d'entre eux et la carte.
- Reflet : deux instants comparés image par image. Il est très pâle, comme le veut la couleur du GC (0x282828).
- Flèche du salon : newserv local isolé, quatre couleurs (`tests/jeu/fleche421.py`).
- Image : contrôle OK, 267 quêtes identiques.
- Photos : `photos/menus-421-avant-apres-gc.png`, `menus-421-autres.png`, `fleche-salon-421-avant-apres.png`.

## 6. Pas vérifié

- La console : lisibilité sur un téléviseur, cadence.
- Les boutiques et la banque : même cadre, donc même reflet ; pas photographiées.
- La flèche du salon au GC : lue dans le code, pas photographiée.
