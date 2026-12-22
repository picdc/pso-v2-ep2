# 429 — Jungle Est : la nappe de reflets, et l'ordre des salles (phase 309)

_2026-12-22. Suite du doc 428. Code : `ext/zone161/tampon308.cpp`, `ext/zone169/cull169.cpp`, `tools/convert/gj.py`, `maps.py`,
`cull.py`. Test : `tests/test_nappe309.py`. Brouillon : `../scratch/p309/`._

## En bref

- **Corrigé.** Les reflets sur l'eau restent visibles à l'angle où ils manquaient.
- La découpe demandée ne suffisait pas. Ce qui compte : **dessiner d'abord les salles proches**.
- Une bande qui sortirait de la liste est refusée **avant** d'être écrite.
- **À régler** : sur les vues chargées, on envoie à la puce plus que sa zone de VRAM. L'épisode 1 d'origine ne le fait pas (§4).

## 1. La cause

Le jeu dessine les salles dans l'ordre du fichier. À la Jungle Est, le joueur est dans la salle 6. Les salles 0 à 4 passent avant,
dont la salle 4, à plus de 1 400 unités, avec sa propre nappe. La liste est pleine quand vient la salle du joueur.

## 2. Les corrections

- **Ordre des salles** (`draw_near_first`) : zones nouvelles seulement (après 0x11). Les salles visibles sont dessinées de la plus proche à
  la plus lointaine (distance à la caméra, rapportée au rayon). Ce qui est sauté est donc loin. Au-delà de 48 salles visibles : ordre du jeu.
- **Découpe** (`--split-big 1200,400`, `map_jungle03_00` seulement) : cinq grands objets fixes deviennent 50 objets, jugés un par un par le test
  hors écran. Plus grande bande de la carte : 0x1ED00 -> 0x51E0 octets. Mêmes triangles.
- **Refus avant écriture** (`ext309_fits`) : les bandes de chaque objet fixe ou animé sont comptées avant le dessin. Un objet dont une bande
  sortirait de la liste n'est pas dessiné. Cela lève la condition du doc 428 pour le décor. Aucun refus pendant les essais.
- **Contrôle à la construction** : une carte avec une bande translucide de plus de 0x24000 octets arrête l'outil. La plus grande
  restante : 0xEA60 (`map_boss08`).

Coût : extension +896 octets, aucun mot du jeu de plus. Tas de la Jungle Est : environ 55 Ko de moins (q494 : 297 536 -> 242 560 libres).

## 3. Essais (Flycast)

Jungle Est, q494, salle (-180, 0, 180), caméra posée, 8 angles :

| | Phase 308 | Découpe seule | Découpe et ordre |
|---|---|---|---|
| Bandes sautées par image, angle 0x6000 | 20 | 34 | 3 |
| Reflets à l'écran | absents | absents | présents |

Balayage (12 sections au plus, 8 angles, 40 images par vue), tas sain et réserve intacte partout :

| Parcours | Étages |
|---|---|
| Jeu libre | 15 |
| q494 | 7, 9 |
| q222 (image sur le master f6c5207) | 16 |
| q239 (image avec découpe seule) | 5 à 10 |

- Côte (étage 9), caméra posée, 16 vues : rien de sauté sur 14. Sur 2, à l'entrée (-2040, 0, -100), 12 à 14 bandes et 19 à 50 modèles par
  image, parmi les salles lointaines. Ces deux vues n'ont pas été comparées à l'œil avec la version précédente.
- q239, étage 10 : 115 648 octets libres, sous le seuil de 150 Ko. Usage de cet étage par la quête : non vérifié.

## 4. Total envoyé à la puce

**Méthode, côté SH4.** Pointeur de la liste opaque (envoyée directement au TA) plus octets de la liste translucide (en RAM, puis
DMA). C'est le flux d'entrée du TA : 32 octets par point, avant élimination et avant rangement en VRAM. Ce n'est pas l'occupation
réelle de la VRAM. Lu au vblank, 20 lectures par vue, 4 angles, 8 sections au plus : **c'est un minimum**, un pic peut être manqué.
La liste percée (environ 2,5 Ko) n'est pas comptée.

La zone fait 0x10F700 octets dans nos images (`TA_ISP_LIMIT` moins `TA_ISP_BASE`, lus en jeu). Même valeur dans le jeu
d'origine, lue dans `pso-ram.bin` par la phase 316 (doc 436). _Corrigé le 2026-12-22 : ce doc donnait 0xCF700, un chiffre sans source._

| Parcours | Étage | Variante | Vues au-dessus de la zone | Pire total | Opaque max | Translucide max | Médiane |
|---|---|---|---|---|---|---|---|
| q494 | 5 | 3 | 0 sur 28 | 0x102f20 | 0xacb60 | 0x56440 | 0xb0180 |
| q494 | 6 | 2 | 19 sur 32 | 0x210be0 | 0x12cb60 | 0xe5940 | 0x13f9a0 |
| q494 | 7 | 4 | 19 sur 32 | 0x1e1b00 | 0x101620 | 0xe04e0 | 0x177d60 |
| q494 | 8 | 0 | 2 sur 20 | 0x138fa0 | 0x968c0 | 0xa26e0 | 0x7a180 |
| q494 | 9 | 5 | 6 sur 28 | 0x194680 | 0xa5f40 | 0xee740 | 0xb6720 |
| q494 | 16 | 27 | 0 sur 28 | 0x3cd00 | 0x18a60 | 0x242a0 | 0x34f80 |
| q494 | 17 | 17 | 0 sur 32 | 0x77b60 | 0x4ebe0 | 0x29060 | 0x3700 |
| Jeu libre | 1 | 10 | 0 sur 32 | 0xbede0 | 0x9e660 | 0x20780 | 0x8ec20 |
| Jeu libre | 2 | 12 | 0 sur 32 | 0xdbf40 | 0xbcee0 | 0x1f060 | 0x7d800 |
| Jeu libre | 3 | 13 | 1 sur 32 | 0x11ace0 | 0x1096c0 | 0x11620 | 0xc1520 |
| Jeu libre | 4 | 15 | 8 sur 32 | 0x15b180 | 0x1427e0 | 0x189a0 | 0x841a0 |
| Jeu libre | 5 | 3 | 0 sur 28 | 0xc7dc0 | 0x8b0e0 | 0x3cce0 | 0x4cda0 |
| Jeu libre | 6 | 2 | 20 sur 32 | 0x221640 | 0x143240 | 0xde400 | 0x142640 |
| Jeu libre | 7 | 4 | 13 sur 32 | 0x1ff520 | 0x112b60 | 0xee740 | 0x105200 |
| Jeu libre | 8 | 1 | 6 sur 20 | 0x1ac340 | 0xe1900 | 0xcaa40 | 0xdf5c0 |
| Jeu libre | 9 | 5 | 2 sur 28 | 0x130180 | 0x7c160 | 0xb4020 | 0x9dee0 |
| Jeu libre | 10 | 19 | 21 sur 32 | 0x1bab40 | 0x19d280 | 0x1d8c0 | 0x12c500 |
| Jeu libre | 11 | 22 | 11 sur 32 | 0x1e6a80 | 0x1ba6a0 | 0x2c440 | 0xe2b60 |
| Jeu libre | 12 | 6 | 0 sur 4 | 0xf2140 | 0xaf040 | 0x43140 | 0x81820 |
| Jeu libre | 13 | 18 | 0 sur 12 | 0xf42a0 | 0xd7020 | 0x1d3e0 | 0x5f0c0 |
| Jeu libre | 14 | 7 | 0 sur 8 | 0x96520 | 0x7f960 | 0x16d60 | 0x92360 |
| Jeu libre | 16 | 8 | 4 sur 4 | 0x16c960 | 0xef580 | 0x7d840 | 0x112fc0 |

- **Épisode 1 d'origine, 10 étages : jamais au-dessus de sa zone.** Pire : 0xB6A00 (étage 8). Médianes de 0x2CC00 à 0x6F460.
- Doc 428 : 0x20DA20 à la Jungle Est et 0x1A8D40 à la Côte de nuit, relevés avec la phase 308.
- Limiter la liste translucide ne suffit pas : à la Jungle Est, l'opaque seul atteint 0x101620 (q494) et 0x112b60 (jeu libre).
- Effet sur console : inconnu. Flycast ne reproduit pas cette limite.
