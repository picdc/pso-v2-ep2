# 333 — Phase 215 : Sinow Zoa / Zele et Deldepth dans les Fonds marins

_2026-12-21. Suite des phases 199 (doc 319), 213 (doc 331), 214 (doc 332) et 230 (Dolmolm, doc 350). Spec :
`specs/215-fonds-marins-ennemis/`._
_Outil : `tools/dc/zone215.py` ; code : `ext/zone215/` ; tests : `tests/test_zone215.py`._

## Résultat

Les deux familles sont à leurs places GC aux étages 10 et 11 du jeu libre de l'épisode 2. Image complète construite,
« contrôle : OK ». **Pas encore essayé dans Flycast.**

`zone215.py` reprend `zone230.py` (Dolmolm, qui reprend `zone199.py`), sans les modifier : il passe 0xDB et 0xE0 de `LATER`
à `LIVE`. Morfos (0xDE) reste retiré. Une seule chaîne d'init : `area_table` → `ext215_area_init` → `ext230_area_init` →
`ext199_area_init` (et de même pour la libération).

## Code chargé à la demande

Le code des deux familles est un **module** (mécanisme de la phase 192, doc 312) : `ZONE215_CODE.BIN`, dans `/PSO/EP2`.

| | Octets |
|---|---:|
| Code et données (zoa, bp213, gc_data213, deldepth, bp214, gc_data214) | 35 424 |
| bss | 1 344 |
| Fichier | 37 056 |
| Code résident ajouté (`zone215.cpp`, six relais) | environ 500 |

- Chargé par `ext215_area_init` aux variantes 19 à 22 seulement, avant l'init de la phase 230.
- Libéré par `ext215_area_release`, après celle de la 230 (objets déjà détruits, modèles libérés).
- Ailleurs, les six relais rendent 0. Un seul module à la fois : les arènes de boss n'en chargent pas en même temps.

Pourquoi : 35 Ko de code de moins dans l'extension, alors que Lieux va y ajouter trois familles. Les deux classes ne sont
utiles qu'aux Fonds marins et n'ont pas de données lues par le résident (l'outil le vérifie). Coût : le code passe au tas
des Fonds marins (36 768 octets, plus un bloc temporaire de 37 056 pendant la lecture, rendu aussitôt).

Marge de l'extension après la phase 215 : **187 616 octets** (voir « Place »). Avec le code résident, elle serait plus
petite d'environ 37 000.

## 0xE0 : Epsilon ou Sinow Zoa

La table de création de la zone 0x12 est commune. Sa ligne 0xE0 vise maintenant `ext215_e0_create` (au lieu de
`ext184c_epsilon_create`). Elle choisit par la variante courante (`ext166_variant`), comme `ext184_flower_create` pour 0x61 :

- variantes 19 à 22 (Fonds marins) : `ext213_zoa_create` (relais du module) ;
- ailleurs (Tour, variante 17) : `ext184c_epsilon_create`.

**Enfants réservés.** La colonne « enfants » de la table reste 4 (l'Epsilon). Elle ne sert pas aux Fonds marins :

- jeu libre : le jeu réserve d'après `enemy_create_tables[étage]` (`map_enemy_sets_assign_ids`, 8C186B5C). Étages 10 et 11 :
  pas de 0xE0 (lu dans `pso-ram.bin` : 0xA1..0xA9 et 0xC0) ;
- la fiche est lue d'abord : `zone154.children` y écrivait 4 pour toute fiche 0xE0 à 0. `zone215.py` remet 0 aux fiches des
  Fonds marins (et s'arrête si une fiche GC de Sinow Zoa a des enfants) ;
- quêtes de la Tour : la fiche porte toujours 4 (inchangé).

## Modèles

| Fichier | Octets | Tas fixe | Étages |
|---|---:|---:|---|
| `ZONE213_ZOA.BML` (clés réduites 0x80 ; 0,05) | 136 320 | 91 384 | 10 et 11 |
| `ZONE214_DELD.BML` (clés réduites 0x80 ; 0,05) | 83 392 | 63 364 | 10 seulement |

Le bas (étage 11) n'a aucun Deldepth au GC : son modèle n'y est pas chargé (l'outil s'arrête si une fiche en mettait un).
Clés réduites aussi pour Deldepth (doc 332 : gain 17 296 octets), parce que le code passe au tas.

## Coût en tas (pire cas : tous vivants)

| Étage (variante la plus chargée) | Module | Modèles | Ennemis | Total |
|---|---:|---:|---:|---:|
| 10, haut (20 : 17 Zoa, 6 Deldepth) | 36 768 | 91 384 + 63 364 | 17 × 1 108 + 6 × 3 036 | **228 568** |
| 11, bas (22 : 13 Zoa / Zele) | 36 768 | 91 384 | 13 × 1 108 | **142 556** |

Budget de la coordination : 230 Ko pour les deux familles. Tenu aux deux étages, module compris.

Tas libre estimé (repère de la coordination après la phase 230, sans nous, moins le total ci-dessus) :

| Étage | Après la 230 | Après la 215 (estimé) | Seuil |
|---|---:|---:|---:|
| 10, haut | 596 832 | **368 264** | 150 Ko : tenu |
| 11, bas | 447 808 | **305 252** | 150 Ko : tenu |

Non mesuré : la pointe pendant le chargement des modèles (le banc ne l'a pas). Lecture du module : bloc temporaire de
37 056 octets en plus pendant la copie, rendu avant le chargement des modèles. À mesurer dans Flycast.

## Sons

`SE_TOWER.MLT`, celle que charge l'init des Fonds marins (phase 199). Partage validé par la coordination : banque 3,
0x60..0x65 Dolmolm (phase 230), 0x66..0x6F Morfos (Lieux, à venir) ; restent pour nous 0x50..0x57 et 0x75.

| Entrées | Famille | `SE_BASE` |
|---|---|---|
| banque 3, 0x50..0x56 | Sinow Zoa / Zele (7) | 0x30050 |
| banque 4, 0x24..0x27 (à la suite) | Deldepth (4) | 0x40024 |

- `SE_BASE` est défini en tête d'une copie de `zoa.cpp` et de `deldepth.cpp` (dossier de travail) ; les sources du dépôt
  gardent leurs valeurs par défaut (essais qemu).
- Banque 3 : seules des entrées muettes sont remplacées (méthode de `zone230.sounds`). Banque 4 : à la suite, comme le
  Mericarol de la phase 167 (`sdShotPlay` refuse un numéro au-delà de 0x7F : 0x27 convient).
- Jeu GC des Fonds marins (zones 28 et 29, vérifiées égales), modèle 11 025 Hz de la banque.
- Tour et Dolmolm relus identiques (réglages sans l'adresse AICA, qui bouge pour la banque 4, et octets des échantillons).
- RAM son : fin AICA 0x1CC420 → 0x1D8E80 (limite 0x1EBEC0, marge 77 888).
- Restent libres en banque 3 : 0x57 et 0x75.

## Place (image complète, `zone215.py build`)

| | Valeur |
|---|---|
| Extension | 306 624 chargés + bss 29 024 = 335 648 sur 523 264 ; **marge 187 616** (après la 230 et la 215) |
| Coût résident de la phase | `zone215.cpp` (environ 300 octets), six relais et leurs pointeurs |
| `/PSO/EP2` | 264 entrées sur 384 (+3 pour la 215 : deux BML, le module) |
| Fichiers ajoutés | `ZONE213_ZOA.BML` 136 320, `ZONE214_DELD.BML` 83 392, `ZONE215_CODE.BIN` 37 056 |
| Piste 3 | sha1 `4c5ea7e7668f2c0a1c5486a80a2dbe3c6888d85f` |
| Table de création | ligne 0xE0 → `ext215_e0_create` (8CFBC524), 0xDB → relais `ext214_deldepth_create` (8CFBED34) ; enfants par défaut relus (0xE0 4, 0xDB 0) |

Construction (`../scratch/p215/build.sh`) : `python3 -I tools/dc/zone215.py build --cdi CDI --gc-files disc/extract/files --gdi DIR/disc.gdi --work DIR`
(environ 25 minutes sur quatre cœurs). Journal : `../scratch/p215/build.log`.

## Où les voir (placements GC)

Salle (section) et vague de chaque fiche, position relative à la salle. « Z » : Sinow Zele (param6 > 0).

- Haut, `map_seabed01_00` : Deldepth 4 (s70 v2 ×2, s71 v2 ×2) ; Sinow Zoa 11 (s60, s62, s71 v1..v4, s81, s90 v2, s213).
- Haut, `map_seabed01_01` : Deldepth 6 (s70 v1 ×2, s71 v3 ×2, s71 v4 ×2) ; Sinow Zoa 17 (s60, s62, s70 v2, s71, s80, s81,
  s90, s213).
- Bas, `map_seabed02_00` : Sinow Zoa 9, Zele 2 (s95 v1, s211 v2).
- Bas, `map_seabed02_01` : Sinow Zoa 10, Zele 3 (s51 v1, s71 v2, s95 v1).

## Supposé, à voir dans le jeu

- Le comportement des deux classes (essais qemu seulement : 43/43 et 40/40).
- La variante courante est valide au moment de la création des ennemis (comme pour la Poison Lily de la Tour).
- Le module est libéré après la destruction des objets (ordre de `game_mode_offline_change_floor`, doc 312).
- Pointe de tas au chargement : non mesurée.

## Tests

`tests/test_zone215.py` (12) : passage dans `LIVE`, fiches à 0 enfant, places des sons (partage de SE_TOWER.MLT), copies de `zoa.cpp` et `deldepth.cpp`, sources du
module, table de création (aiguillage, 4 enfants gardés pour la Tour) ; sous qemu-sh4, `zone215.cpp` avec des doublures :
choix Zoa / Epsilon par variante, ordre init / libération, Deldepth seulement en haut ; avec le disque GC : les onze sons dans
le jeu des Fonds marins. Suite complète : 649 tests, 0 échec, 17 sautés.

## Essais dans Flycast (2026-12-21)

Image `zone215.py` (sur master 53c3100, avec la 230), « contrôle : OK ». Les vagues apparaissent quand le joueur passe sur les
déclencheurs (objets de type 8, coordonnées absolues) ; un simple téléport dans une salle ne crée rien.

| Où | Vu |
|---|---|
| Haut, variante 19, salle 60 (image d'avant la 230) | Sinow Zoa créé à sa place GC : attente au plafond, chute, approche, coup d'épée ; modèle et nom « Sinow Zoa, Machine » |
| Haut, variante 20, salle 70 | deux Deldepth : émersion, nage vers le joueur (60 unités), transformation, rotation, plongée ; nom « Deldepth, Dark » |
| Haut, variante 20 | tas libre 424 864 octets à l'arrivée (Dolmolm compris), 424 608 après la vague |
| Bas, variante 21 | tas libre 319 936 octets à l'arrivée |

- Premier essai : Deldepth restait sur place (masques de collision GC). Corrigé par la règle du Slime DC (doc 332).
- Les 150 Ko de marge sont tenus aux deux étages.

Pas vu : Barta, Megid et mines de Deldepth en jeu (vus sous qemu) ; Sinow Zele ; furtivité et téléportation de Zoa ;
les sons ; la console.

Tour (même image, quête 7 de la liste, étage 0x11, variante 17) : `TObjEneEpsilonBody` et ses quatre `TObjEneEpsilonGuard`
créés ; Epsilon tué (PV 2500 → 0, phase 9). L'aiguillage de 0xE0 rend bien l'Epsilon hors des Fonds marins.
