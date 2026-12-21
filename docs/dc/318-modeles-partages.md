# 318 — Phase 198 : modèles partagés dans les cartes (G1 + G2)

_2026-12-21. Leviers G1 et G2 de l'étude 340 ([340-cartes-plus-legeres.md](340-cartes-plus-legeres.md)), choisis par la session
de coordination. Spec : `specs/198-modeles-partages/`._

## Résultat

Le convertisseur n'écrit plus qu'une fois un modèle que le GC réutilise. **Les Fonds marins haut tiennent** (carte seule,
sans ennemis) : 518 880 octets de tas libre, au lieu du retour au titre de la phase 197 (doc 317a). Rien ne change à l'écran.

## G1 : un modèle, plusieurs objets (`tools/convert/share.py`)

Le GC réutilise un même modèle GJ pour plusieurs objets du décor. `maps.convert_nrel` écrivait un arbre complet par objet, donc
une copie du modèle par objet. Les cartes DC d'origine ne partagent jamais un modèle (étude 340, §2.2).

`share.share_models` relit le `n.rel` (ou le `d.rel`) produit : deux modèles chunk identiques (liste de sommets, liste de
polygones, centre, rayon) n'en font plus qu'un. Les nœuds visent le premier, les octets des autres sont retirés, la table REL
est refaite. Un bloc (liste) n'est retiré que si tous les modèles qui le visent le sont.

Exclus : les modèles des entrées à défilement UV (0x400) ou animation de texture (0x800). Le jeu modifie alors le chunk en
place (`cnk_scroll_uv_by_texture_id`) ; partagé, il ferait défiler les autres objets.

Le `d.rel` aussi : il n'est que temporaire (lu, compilé dans le tampon de zone, puis libéré), mais sa taille compte à la pointe
du chargement. La compilation, elle, est faite par entrée : même taille dans le tampon.

## G2 : le tampon de compilation aux modèles propres

Un objet dont un modèle GJ sert aussi à un autre objet reste dans le `n.rel` (dessin Easy) : son modèle y est déjà, partagé,
presque gratuit. Le tampon de compilation directe (0xE0000 en zone 0x12) va aux objets à modèles propres.

## Réglage

Par défaut. `tools/convert/cli.py map … --no-share` : un modèle par objet, comme avant (`maps.Opts(share_models=False)`).

## Tailles (image de la phase 198 contre celle de la phase 197, octets)

| Fichier | Avant | Après | Écart |
|---|---:|---:|---:|
| `MAP_SEABED01_00N.REL` (Fonds marins haut, mesure seulement) | 1 254 848 | 571 072 | −683 776 |
| `MAP_SEABED01_00D.REL` (temporaire) | 470 464 | 408 544 | −61 920 |
| `MAP_SEABED02_00N.REL` (Fonds marins bas, hors image) | 1 131 168 | 726 496 | −404 672 |
| `MAP_BOSS08N.REL` | 249 504 | 140 032 | −109 472 |
| `MAP_JUNGLE01_00N.REL` | 515 808 | 506 624 | −9 184 |
| `MAP_BOSS05N.REL`, `BOSS06N`, `JUNGLE03_00N` | | | −1 504, −960, −384 |
| `d.rel` (temporaires) : `JUNGLE01_00`, `BOSS05`, `RUINS*` ×4, `SPACE*` ×4, `JUNGLE07_00`, `BOSS07` | | | −49 888, −28 480, −17 248 chacun, ~−28 800 chacun, −2 304, −640 |

Les autres `n.rel` (jungles 02, 04, 05, Temple, Vaisseau) sont identiques, octet pour octet.

## Mesure (Flycast, tas libre après chargement, octets)

| Étage | Phase 197 | Phase 198 |
|---|---:|---:|
| 5 Centre de contrôle | 1 162 944 | 1 172 128 (+9 184) |
| 6 Jungle Nord, jeu 0 | 905 536 | 905 536 |
| 7 Jungle Est | 402 048 | 402 432 |
| 8 Montagne | 842 400 | 842 400 |
| 9 Côte | 625 344 | 625 344 |
| 16 Gol Dragon (arène) | 1 058 464 | 1 167 936 (+109 472) |
| 12 Gal Gryphon (arène) | 463 264 (calculé : A mesuré + D) | 464 768 (+1 504) |
| 14, 1, 3 : Olga Flow, Temple Alpha, Vaisseau Alpha | — | 1 286 688 ; 769 472 ; 537 920 |
| **Fonds marins haut (étage 10, sans ennemis, image de mesure)** | **retour au titre** | **518 880** (plus grand bloc 469 184) |

Images du Centre de contrôle et de l'arène de Gol Dragon : identiques à la phase 197 (même rectangle sombre au centre de
l'anneau, déjà là avant). Gal Gryphon, Olga Flow, Temple et Vaisseau : dessinés. Fonds marins : carte dessinée (coraux, murs, couloirs).

## Tampon de sommets Ninja

- La liste opaque ne passe pas par la mémoire : `nj_km_list_opaque` vaut 0x10030180, la file du TA. Les objets laissés en
  Easy par G2 (opaques pour la plupart) ne remplissent donc pas le tampon de 836 384 octets.
- Les listes translucide (8CE8D180, 638 240 octets) et punch-through (8CF28EA0, 105 440) sont en mémoire.
- Mesure par motif écrit dans ces listes : **Flycast s'arrête** (le TA les lit en direct). Écarté.
- Lecture seule (blocs non nuls) : la zone n'est pas remise à zéro entre deux usages, le chiffre ne sépare pas les étages.
  Rien de lisible au-delà de « pas de dépassement visible ».

## Tests

`tests/test_share198.py` : même scène avec et sans partage (`n.rel` et `d.rel` des Fonds marins haut) ; un modèle qui défile
n'est visé que par un nœud ; Jungle 05 identique octet pour octet ; Fonds marins haut à 571 072 octets avec G2.

## Place

Aucun octet d'extension, aucun mot : changement du convertisseur seul.

## Pas encore vu

- Combats et quêtes sur les cartes changées.
- Console.
