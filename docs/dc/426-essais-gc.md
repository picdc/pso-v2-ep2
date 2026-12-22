# 426 — Les « pas vus » des phases 301 à 305 contre le GC (phase 306)

_2026-12-22. Suite des docs 421 à 425. Code : `ext/zone152/zones.json`. Test : `tests/test_ciel306.py`. Banc : `tests/jeu/cadence300.py`
(`--hz60`, `--recaler`). Brouillon : `../scratch/p306/`._

## En bref

- **Ciel de l'épisode 2 : défaut corrigé.** Toutes les cartes de la zone 0x12 montraient le ciel de `map_jungle04_00`.
- Caméras de q201 : mêmes valeurs dans Dolphin et dans Flycast, pour les quatre.
- Anti dans Dolphin : le lanceur seul au niveau 1, le groupe dès le niveau 2, portée 60 du niveau 2 au niveau 5. La règle 3 est juste.
- **Écart trouvé, pas corrigé** : les décors `map_*d.dat` du GC n'étaient pas portés (§5). Fait en phase 307 (doc 427).
- **Pas fait** : la cadence d'un second monstre sur GC (§4), le coup fort en 60 Hz, q201 jouée en entier.

## 1. Le ciel

Trouvé en comparant la même vue de la Côte de nuit : étoiles sur GC, nuages clairs sur DC. Le modèle en mémoire était celui de `MAP_JUNGLE04_00S.NJ`.

- `TSceneSora_load_assets` (8C09F48C) prend le nom de la carte dans `map_variations[zone]`. Ce tableau a 18 entrées. Pour la zone 0x12, il lit
  le premier mot de `quest_floor_maps`, qui vaut 0 : toujours la variante 0. Le doc 253 avait vu cette lecture et la supposait sans effet.
- Correction : la fonction lit la variante courante (8C45C908), que `scene_load_area_files` vient de poser. Le GC prend aussi la
  variante réelle (80206E74).
- En jeu, image reconstruite, les 16 étages du jeu libre : chacun a le ciel de sa carte, ou aucun si la carte n'en a pas.
  Côte de nuit et Temple vus avec la correction écrite en mémoire.
- Coût : modèles de 2 à 15 Ko, 9 Ko pour l'ancien ; les Fonds marins prennent 6 Ko de plus. Textures plus petites qu'avant, sauf arène de Gol Dragon.
- Effet possible en épisode 1 : une quête qui désigne ses étages prend maintenant le ciel de la carte désignée. Pas essayé.

## 2. Caméras de q201

Dolphin, copie locale du disque où q201 remplace les quêtes (hors dépôt), scènes lancées par un fil d'essai. Œil / cible :

| Scène | GC et DC |
|---|---|
| 1 | −1282, 32, 267 / −1090, 4, 327 |
| 2 | −1357, 47, 7 / −1352, 44, −12 |
| 3 | −1384, 183, 372 / −1389, 185, 326 |
| trajet, à la fin | −887,4 ; 59,0 ; 525,2 / −958,7 ; 214,4 ; 127,1 ; temps 8646 |

## 3. Anti

Dolphin, FOmarl niveau 1 (classe et TP écrits en mémoire), PNJ allié de quête maintenu en place, les deux empoisonnés, Anti lancé par la palette.

| Anti | Bonus de classe | Allié guéri à | Pas guéri à |
|---|---|---|---|
| 1 | avec et sans | — | 12, 30 |
| 2 | annulé en mémoire | 30, 57, 62 | 75 |
| 3, 4, 5 | annulé en mémoire | 57 | 75 |
| 2 | FOmarl | 45 à 124 | 140, 180 |
| 5 | FOmarl | 57 à 124 | 180 |

- Le jeu calcule une portée de 120 pour la FOmarl : 60 × 2. Une cible à 62 ou 124 passe encore : le test tient sans doute compte de sa taille (supposé).
- Le doublement est un **bonus de classe du GC** (table de pointeurs 804C4EA0, par classe puis technique). Il double la portée :
  FOmarl et FOnewearl, Resta et Anti ; FOmarl et FOmar, Shifta et Deband. Le DC n'a pas été vérifié sur ce point. Pas porté : ce serait une règle de plus.

## 4. Cadence d'un second monstre

Savage Wolf, Forêt 1 Ultimate. **Côté GC, aucun chiffre** : à la première position, aucun monstre ; à la seconde (530, 14, −336, variante 0),
deux loups, mais aucun coup en 3 629 pas. Rien ne peut donc être comparé. Côté DC seulement :

| Relevé DC | Règles 5 et 6 | Coups | Écart médian | Recul | Invincibilité |
|---|---|---:|---:|---:|---:|
| un point dégagé (−291, 17, −340) | actives | 16 | 289 | 9,9 | 59 |
| | coupées | 18 | 248 | 0 | 29 |
| contre un mur (variante 0) | actives | 102 | 87 | 0 | 59 |
| | coupées | 207 | 42 | 0 | 29 |

Contre un mur, le recul est nul, comme prévu (un obstacle n'est pas traversé) ; les coups y sont deux fois plus rares avec les règles.

Coup fort : le GC reste celui du doc 424 (88 à 89 pas, en 50 Hz). Pas refait en 60 Hz.

## 5. Décors `map_*d.dat`

À la Côte de nuit, le GC a dix `TOJungleDesign` et un rocher de plus. Ils viennent de `map_jungle06d.dat`, le fichier des objets créés près de la caméra.
L'image ne porte ce fichier que pour le Labo. Les 29 fichiers de l'épisode 2 ont environ 3 000 entrées : particules, lumières, sons, poissons, bois.

## 6. Place

Extension : 0 octet. Mots du jeu : 4 (8C09F498, 8C09F49C, 8C09F4A0, 8C09F528). Image sur b937796 : contrôle OK, 109 détours, 237 écritures.
