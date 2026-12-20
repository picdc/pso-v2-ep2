# 283 — Interface et sabre invisibles : décor hors de l'écran (phase 169)

_2026-12-20. Suite de `264-montagne-corrigee.md` §2. Code : `ext/zone169/cull169.cpp`, `tools/convert/cull.py`._

## 1. Le défaut

Au départ de la Jungle Est 1, et à la Côte selon la caméra, il manque le sabre, l'ombre, la plaque, la palette et le fond du
radar. Vu aussi dans l'image 168, donc antérieur à la phase 169.

- **Mesuré** : la liste transparente (0xF0000 octets) est remplie jusqu'au bout (0xEF81C au pas de mesure). Ce qui se
  dessine ensuite est perdu.
- Textures, palette de couleurs et mémoire vidéo libre : identiques dans une zone saine.
- Le garde-fou de la phase 161 ne couvre que le décor animé en dessin « Easy ». Le décor fixe suffit à tout remplir.
- Les maillages transparents le sont à raison : textures détourées, ou alpha par sommet.

## 2. La correction

Le jeu envoie tout le décor des salles visibles, même hors de l'écran. On ne l'envoie plus.

- `cull.py` calcule pour chaque élément une sphère autour de sa position. Elle contient tous ses sommets, sous toute
  rotation et à toute position clé. La sphère des modèles GC ne convient pas : elle laisse parfois dépasser des sommets.
- Le rayon va dans un champ inutilisé : +4 (fixe), +8 (animé). Il vaut 0 dans les 12 108 éléments des 124 cartes
  d'origine, et 0 veut dire « toujours dessiné » : **ces cartes ne changent pas**.
- `cull169.cpp` refait 8C031A68 et 8C031B80, avec un test d'écran en plus.

## 3. Mesures dans Flycast

Remplissage de la liste dans la même vue, rayons mis à 0 puis remis :

| Vue | Sans tri | Avec tri |
|---|---:|---:|
| Jungle Est 1, départ | plein | 0x8D01C |
| Côte 1, départ | 0x7981C | 0x4801C |
| Côte 1, vue 2 | **plein** | 0x9901C |
| Côte 1, vue 3 | 0xD381C | 0x6981C |
| Montagne 2, départ | 0xCD81C | 0xA901C |
| Montagne 2, vue 3 | 0xCE01C | 0xCA01C |

Décor perdu à tort : aucun vu. L'écart entre les deux images est proche de celui de deux images successives (huit vues),
sauf là où la liste débordait sans le tri.

## 4. Contrôles et limites

- `tests/test_cull169.py` : rayon 0, mêmes appels que les fonctions du jeu ; une sphère qui touche l'écran est toujours
  gardée ; chaque sommet animé reste dans sa sphère (Jungle Est, Côte).
- Les grandes vues de la Montagne gagnent peu : le garde-fou de la phase 161 y reste utile.
- Non trié : le décor compilé (`d.rel`). Pas mesuré : gain de vitesse, console, reste des parcours.
