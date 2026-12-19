# Phase 160 — Tâches

## Lot 0 — Socle (fait, 2026-12-19)
- [x] Interpréteur SH-4, contrôlé contre qemu-sh4 (`tests/moteur/sh4.c`, `tests/banc.py`, `tests/test_moteur.py`)
- [x] Comparaison avec manifeste, `run.py --image / --extension / --changements` (`tests/comparer.py`)
- [x] Manifestes de demo142, 155, 156, 157 : 0 faute ; un écart non déclaré est refusé (`tests/test_comparer.py`)
- [x] Registre de 16 invariants, chacun avec une mutation témoin (`tests/invariants.csv`, `tests/invariants.py`)
- [ ] Carte des symboles pour un jeu relié à d'autres adresses (refusé clairement pour l'instant)

## Lot 1 — Comparaison automatique (fait, 2026-12-19)
- [x] Générateur d'entrées (`tests/essais.py`)
- [x] Les 15 119 fonctions classées, avec couverture et mutations (`tests/recensement.csv`)
- [ ] 718 fonctions « à préparer », 7 054 « partielles » : reprises par domaine dans les lots 2 à 8
- [ ] 8C09C93C perd r8 : cause à établir

## Lot 4 — Sauvegarde et progression (fait, 2026-12-19)
- [x] Fausse carte mémoire, cinq chemins de sauvegarde en jeu et sauvegarde hors ligne (`tests/invariants_sauvegarde.py`)
- [x] Fiche, version 1, Guild Cards, banque, drapeaux, zones, difficultés, quêtes : 16 règles (docs/dc/263)
- [ ] Menus d'erreur de la sauvegarde (avec le lot 8)

## Lots 2, 3 et 5 à 10
Pas commencés. Voir `plan.md` §7. Lot 9 accepté, en attente de la réparation de Flycast.
