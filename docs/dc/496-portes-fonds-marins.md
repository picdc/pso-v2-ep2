# 496 — Portes des Fonds marins (phase 336)

Défaut du test global, doc 480 : portes brunes du Temple dans les Fonds marins.

## 1. Cause

Le GC a deux portes propres à la zone : 0x0221 `TODoorFourLightSeabed` (battants épais) et 0x0222 `TODoorFourLightSeabedU` (battants
fins). Depuis la phase 199, le portage les écrit toutes deux 0x01AB, la porte du Temple. Leur son, 0x4001B, était en plus celui d'un
autre objet : dans la banque des Fonds marins, ce numéro est un son du Mericarol.

## 2. Correction

- `ext/doors336/doors336.cpp` : tant que la zone est chargée, elle crée elle-même les objets 0x01AB (`ext175_door_create_other` dans
  `ext/zone175`). Le Temple garde sa porte.
- **Épaisse ou fine** : déduit de l'écart entre la porte et le centre de sa salle, sur l'axe le plus long. 40, 125 et 245 : fine ;
  70, 115, 120, 200, 240 et 360 : épaisse. Vrai pour les 656 portes de `gsl_set_object.gsl`. Placements et quêtes ne changent donc pas.
- Mêmes règles que la porte du Temple : ouverture à 70, fermeture à 100, une lampe par interrupteur, vertes une fois déverrouillée.
- Porte fermée à clé : lampes dessinées sans brouillard, comme sur GC. Les couleurs de lumière sont déjà dans les sommets du GC.
- **Une seule face** quand la porte est fermée, celle de la caméra. La conversion ajoute à chaque modèle deux arbres, « devant » et
  « derrière », aux bandes recousues, qui partagent les sommets du modèle entier.
- **Au-delà de 250 unités**, la face d'une porte fermée est une image de 64 x 64 sur un octogone, avec les vraies lampes devant.
  `tools/dc/doors336.py` (`bake`) dessine cette image à la conversion, à partir du modèle et des textures du disque. En mouvement ou
  ouverte, la porte est dessinée en entier.

Sans ces deux règles, le TA passait la limite : 888 sommets par porte épaisse, et onze portes en vue aux pires points. Il en reste
350 de près et 32 de loin, lampes comprises.
- Textures : une liste par niveau (les six de la porte épaisse, la lampe allumée, les deux images de loin) au lieu de quatre. La porte
  fine reprend celles de l'épaisse. 37 Ko par niveau.
- Son du GC 0x4004A80C, à l'ouverture et à la fermeture : 0x40028, à la suite de la banque 4 de `SE_TOWER.MLT`. Fin de la RAM son
  0x1E1260 sur 0x1EBEC0.

Fichiers : `tools/dc/doors336.py`. Dans `GSL_SEABED.GSL`, `zone336_atui.bml`, `zone336_usui.bml`, `zone336_haut.pvm` et
`zone336_bas.pvm` remplacent les deux fichiers du Temple (+32 Ko). Mots du jeu modifiés : **aucun**.
Extension fixe : fin 8CFF9B60 sur 8CFFFC00 (phases 337, 414 et 415 comprises ; 8CFF8480 à la 335). Contre l'image de la 335 : 700 fichiers de placements et de quêtes identiques à l'octet.

## 3. Mesures

Quatre personnages, équipe la plus lourde, Flycast, aux pires points déjà connus de chaque carte :

| Carte | TA : 335 | Portes entières | Phase 336 | Tas libre au plus bas : 335 → 336 |
|---|---:|---:|---:|---:|
| Haut, variante 0 | 0,812 | 0,840 | 0,755 | 363 → 331 Ko |
| Haut, variante 1 | 0,890 | 0,951 | 0,894 | 384 → 351 Ko |
| Bas, variante 0 | 0,881 | 0,961 | 0,865 | 250 → 218 Ko |
| Bas, variante 1 | 0,887 | 0,928 | 0,889 | 332 → 299 Ko |

Vu en jeu, aux deux niveaux : portes épaisses et fines, fermée à clé avec sa lampe rouge, libre et ouverte. Interrupteur posé en
mémoire : la porte s'ouvre ; retiré : elle se referme. Pas vérifié : le son à l'oreille.

Tests : `tests/test_doors336.py`.
