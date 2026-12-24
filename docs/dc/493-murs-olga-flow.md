# 493 — Murs du puits d'Olga Flow (phase 333)

Défaut 1 du test global (doc 480) : puits noir avec des points de lumière, et carré gris autour d'Olga pendant l'intro.

## 1. Cause

L'octet 9 de l'en-tête d'un BML dit si des textures suivent les modèles. `TBinModel_load_bml` (8C03D954) s'en sert pour l'alignement
et pour sauter les textures. `zone193.py` joint le GVM du tube au premier modèle, mais laissait cet octet à 0. Le jeu lisait donc les
textures à la place du deuxième modèle. En mémoire, `light01` était bon, `light02` et `tube01` (les murs) étaient nuls.

`ZONE193_ROCK.BML` (rochers de la forme 2) avait le même défaut : six modèles sur sept perdus. Aucun autre des 160 BML de l'image.

Le carré gris était le plan de roche de la carte, vu à travers les murs absents. Il a disparu avec eux.

## 2. Correction

`bml.write` met l'octet 9 à 1 dès qu'une entrée porte des textures.

## 3. Coût des murs

Dessinés comme sur GC, les murs faisaient tomber le combat de 31 à 15-21 images/s à quatre. Trois mesures :

- **Compilés une fois** à la création du tube (`njCnkDirectObjectCompile`), puis `njDirectDrawObject`, comme le tunnel de De Rol Le.
  Le cadre est remis à l'écran entier avant (`njUserClipping`), sinon les murs ne sortent que dans le carré du radar.
  Libérés à la destruction du tube, avant la salle 2. Sans mémoire, le dessin ordinaire reprend.
- **Découpés** : murs en 8 secteurs sur 2 étages, grande couronne de lumières en 8 secteurs. Chaque morceau a sa sphère et s'écarte
  seul. L'anneau entier entourait la caméra : il n'était jamais écarté.
- **Murs jusqu'à 2 800 unités** de la caméra. Au-delà, seulement les lumières : les murs y sont presque noirs.

À quatre personnages, Flycast :

| | Sans murs (332) | Murs, dessin GC | Phase 333 |
|---|---:|---:|---:|
| Cadence du combat | 31 | 15 à 21 | 30 à 31 |
| Cadence de l'intro, au plus bas | 30 | 20 | 21 (deux relevés sur vingt sous 30) |
| TA au plus haut (intro) | 0,446 | 0,864 | 0,668 |
| Tas libre, forme 1 | 968 Ko | 909 Ko | 756 Ko |
| Tas libre au plus bas, forme 2 | 637 Ko | — | 562 Ko |

- Module `ZONE193_CODE.BIN` : seul code changé. Extension fixe : 0 octet. Mots du jeu modifiés : aucun.

Tests : `tests/test_bml333.py` (lecture comme le jeu, triangles conservés par la découpe).

## 4. Reste (repris par la phase 338, doc 498)

- Rochers de la forme 2 : les sept modèles se lisent maintenant ; pas encore vus à l'écran (l'attaque n'est pas sortie pendant l'essai).
- Forme 2 à quatre : 21 images/s, comme avant cette phase. Cause non cherchée.
- Un rectangle blanc paraît pendant une attaque de la forme 1. Cause non cherchée.
