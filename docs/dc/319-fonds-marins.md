# 319 — Phase 199 : les Fonds marins en jeu libre de l'épisode 2

_2026-12-21. Après les leviers des phases 197 (doc 317) et 198 (doc 318). Spec : `specs/199-fonds-marins/`._

## Résultat

Les Fonds marins haut (étage 10) et bas (étage 11) existent en jeu libre de l'épisode 2, comme sur GC. Ils tiennent en mémoire
avec les ennemis déjà portés. Vu dans Flycast : les deux étages se chargent, se dessinent, avec leurs portes et leurs objets.

| Étage | Carte (variantes) | Tas libre après chargement | Plus grand bloc |
|---|---|---:|---:|
| 10, haut | `map_seabed01_00` (19), `_01` (20) | 827 424 | 785 984 |
| 11, bas | `map_seabed02_00` (21), `_01` (22) | 679 008 | 636 928 |

Mesuré sur les variantes 19 et 21. C'est mieux que l'image de mesure de la phase 198 (518 880) : les Fonds marins ont leur init
de zone, sans la GSL de la jungle ni ses familles.

Budget fixé par la coordination pour la suite (bas, 679 Ko, comme limite ; 150 Ko gardés) : 300 Ko pour Dolmolm/Dolmdarl,
Morfos et Recon (Lieux), 230 Ko pour Sinow Zoa/Zele et Deldepth (Objets). Chaque famille mesure son coût dans sa doc.

## Parcours

- **Téléporteur principal** : ligne 10, « Seabed Upper », ouverte après Gal Gryphon (drapeau 0x52) ou l'appel du Labo (0x53),
  comme sur GC (doc 315a). Copie de `ext/zone190` faite par la phase 193 : `READY` 0x3FF, étages 10 et 11 de `ext190_floors`.
- Haut → bas (téléporteur GC, paramètre 0xB) ; bas → Olga Flow (téléporteur de boss, 0xD) ; retours en ville.
- **Côte** : la fin ramène au Centre de contrôle, comme sur GC. La phase 193 l'avait envoyée à Olga Flow, faute de Fonds marins.
- Drapeaux « atteint » du GC posés à l'arrivée : 0x54 (haut), 0x55 (bas). Musique `W_N.adx` (ajoutée au disque).
- Noms de zone (invite du téléporteur, carte en grand) : « Seabed Upper », « Seabed Lower » ; et « Olga Flow » pour la variante
  18, qui prenait jusqu'ici le nom de l'épisode I.

## Init de zone (`ext/zone199`)

`ext199_area_init` remplace `ext193_area_init` dans `area_table` ; pour les variantes 19 à 22 :

| Étape | Contenu |
|---|---|
| sons | `se_tower.mlt` (ceux du Delbiter et du Recobox) |
| archive | `GSL_SEABED.GSL` (1 024 000 octets) : `GSL_VERSUS02` sans les 9 fichiers d'ennemis de l'épisode I, objets ajoutés pour la Tour, porte du Temple (`zone175_door.bml`, `zone175_green.pvm`), aquarium de la Tour (`zone184_tank.bml`) |
| objets | `ext163_object_assets` (jungle), porte du Temple, aquarium |
| ennemis | communs, sonde, Delbiter, Recobox, regard |
| combat | fiches de l'épisode II (`ext175_battle_params`) |
| lumière | zones GC 0x1C (haut) et 0x1D (bas) |

Ailleurs : `ext193_area_init`, et dessous les phases précédentes. `ext175_temple_door_load_assets` et
`ext184_tank_load_assets` / `_release_assets` sont exportées pour cela (une ligne chacune).

## Objets (placements du GC, `tools/dc/zone199.py`)

| GC | Rendu | Note |
|---|---|---|
| 0x0088, 0x0091, 0x0092 (caisses) | caisse de la jungle 0x0200 | mêmes paramètres ; 0x0091 perd sa vague d'ennemis |
| 0x0221, 0x0222 (portes à quatre lampes) | porte du Temple 0x01AB | mêmes paramètres ; **modèle du Temple** |
| 0x0223 (aquarium), 0x00C0 (clé), 0x0160 (brouillard empoisonné) | gardés | classes de la Tour, du DC, du Vaisseau |
| 0x0018 (brouillard) | entrées 17 → 42, 111 → 14 | le DC n'a que 64 entrées ; 10 et 45 ont la même couleur sur DC |
| 0x0001 (particules), 0x0229 (capsule), 0x02B8 (verrou de script) | retirés | comme au Temple ; sans le script de zone du GC |

## Ennemis

Gardés : Delbiter (0xDC), Recobox (0xDF), déjà dans la table commune de la zone 0x12 (phase 184).

Retirés pour l'instant (`LATER` dans `zone199.py` ; la phase qui porte une famille la retire de `LATER`) :

| Type | Famille | Haut (00 / 01) | Bas (00 / 01) | Qui |
|---|---|---:|---:|---|
| 0xDB | Deldepth | 4 / 6 | 0 / 0 | Objets |
| 0xDD | Dolmolm, Dolmdarl | 36 / 33 | 26 / 37 | Lieux (resté en zone 16 depuis la phase 154) |
| 0xDE | Morfos | 0 / 0 | 18 / 14 | Lieux |
| 0xE0 | Sinow Zoa, Zele | 11 / 17 | 11 / 13 | Objets ; 0xE0 est aussi l'Epsilon de la Tour |

Recobox (0xDF : 21 / 19 en haut, 20 / 20 en bas) et Delbiter (0xDC : 2 / 2, 3 / 3) restent.

## Dossier `/PSO/EP2`

La table de `ext/zone191` passe de 256 à **384** places (accord de la coordination) : les quatre cartes portaient le dossier à
260 entrées. +5 632 octets de bss.

## Place

Extension : +1 568 octets de code et données (paquet 296 448 → 298 016), bss 22 912 → 28 576 (table de `/PSO/EP2`, +5 632).
Aucun mot de plus : `area_table` (deux mots de la table générée) vise `ext199_area_init` et `ext199_area_release`.

## Tests

`tests/test_zone199.py` (outil : ennemis, étages, objets, brouillards, extension) ; `test_zone175.Noms` (noms 18 à 22) ;
`test_zone191` (384 places).

Relu dans Flycast (haut, variante 19, liste des objets du jeu) : 60 portes du Temple, 43 caisses de la jungle, 4 aquariums,
pièges (0x0228, 0x0210, 0x0167), 6 ordinateurs, 3 Recobox dans la première salle.

## Pas encore vu

- Combat contre un Delbiter et un Recobox dans les Fonds marins (un téléport de l'essai ne change pas de salle : écran noir) ; passage haut → bas → Olga Flow par les téléporteurs.
- Portes du Temple ouvertes par les interrupteurs des Fonds marins.
- Console.
