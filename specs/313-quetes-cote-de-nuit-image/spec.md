# Phase 313 — q216, q239 et q494 dans l'image

Demande : coordination, après les phases 320 à 322 (Objets : traduction seule, docs 440 à 442).

- Lever les blocages des placements, un par un, par la solution la plus petite.
- Brancher `tools/dc/quest320.py` dans `tools/dc/zone249.py` (chaîne commune). Le Labo (18 quêtes) et q201 restent identiques
  à l'octet près.
- Essai Flycast de chaque quête entrée : menu, étage chargé, première scène, PNJ, pas de plantage. Tas pour q494.
- Une quête qui demande trop : le dire, proposer, passer à la suivante.

Sources : quêtes de newserv (accord du 2026-12-21), copie locale, jamais commitées.

Doc : `docs/dc/433-quetes-cote-de-nuit-image.md`. Code : `ext/npc313/`, `tools/dc/npc313.py`, `tools/dc/quest320.py`,
`ext/npc280/npc280.cpp`, `tools/dc/npc280.py`, `tools/dc/zone249.py`. Tests : `tests/test_npc313.py`.
