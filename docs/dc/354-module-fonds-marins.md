# 354 — Phase 234 : Dolmolm et Morfos dans le module des Fonds marins

_2026-12-21. Demande de la coordination (place dans l'extension). Spec : `specs/234-module-fonds-marins/`._

## 1. Talon : plus de 256 mots posés (commit 31e615e)

`stub_selftest` (`tools/dc/extension.py`) réservait 0x100 mots de branchement. L'image en pose 256 depuis la phase 216 :
le mot suivant aurait fait échouer la construction. La réserve suit maintenant le nombre de mots, avec au moins un témoin.
Test : `test_code_selftests.test_talon_beaucoup_de_mots` (257, 300, 600 mots ; échoue avec l'ancien code).

## 2. Module

Le chargeur de la phase 192 (doc 312) ne tient **qu'un module à la fois**. Aux Fonds marins, c'est `ZONE215_CODE` (Objets) :
chargé par `ext215_area_init` avant `ext230_area_init`, libéré après `ext230_area_release`. Le Morfos (`ext231`) s'enroule
autour de la 215 : chargé après, libéré avant. Les deux familles vont donc dans ce module.

La clé `modules` d'un manifeste inclus s'ajoute au module du même nom (`load_manifest`). `tools/dc/zone234.py` écrit
`module234.json` dans le dossier de travail :

| Source | Rôle |
|---|---|
| `ext/zone230/bp230.cpp` | fiches de combat GC (nouveau : sorti de zone230.cpp) |
| `ext/enemy145/dolmolm.cpp`, `move_dc.cpp` | classe du Dolmolm et du Dolmdarl |
| `ext/enemy231/morfos.cpp` | classe du Morfos |
| `gc_data231.cpp` (ou `gc_none.cpp`) | particules du Morfos |

Restent résidents : `ext230_dolm_create` (nom, sons ; appelle la classe par un relais), `ext230_area_init/release`,
`ext231_area_init/release`. Le résident ne lit aucune donnée du module : les tables `ext145_bp_*` sont écrites par
`ext230_dolm_bp()`, dans le module. La table de création pointe des relais.

Chaîne des outils : zone233 → zone216 (Objets) → **zone234**.

## 3. Place

Mesuré sur la base de la 233 (sans la 216), puis sur l'image finale (avec la 216 d'Objets) :

| | 233 | 234 sur la 233 | 234 finale (avec 216) |
|---|---:|---:|---:|
| Paquet résident | 323 168 | 300 192 (−22 976) | 300 800 |
| bss | 29 664 | 28 576 (−1 088) | 28 608 |
| `ZONE215_CODE.BIN` | 37 056 | 61 344 (+24 288) | 61 344 |

Image finale : marge de l'extension 193 856 octets (sur 523 264) ; 256 mots posés, aucun de plus.

## 4. Essai (Flycast, Normal, niveau 200)

| Étage | Tas libre (233) | Tas libre (234) |
|---|---:|---:|
| Fonds marins haut | 405 824 | 381 632 |
| Fonds marins bas | 240 480 | 216 288 |

Le code passe du résident au tas : −24 Ko par étage, au-dessus du minimum de 150 Ko.
Salle du Morfos (bas) : les Morfos mobiles marchent ; la deuxième vague (trois Dolmolms, un Morfos) arrive ; les Dolmolms
viennent au contact et frappent. Même scénario, même personnage : 1 378 → 538 PV en 1 200 images, avec la 233 comme avec
la 234 (coups de 42).

Suite : 698 tests, 0 échec, 17 sautés.
