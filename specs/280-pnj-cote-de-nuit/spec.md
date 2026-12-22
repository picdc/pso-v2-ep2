# Phase 280 — PNJ de q201 dans la Côte de nuit

Demande : coordination, après la phase 249 (doc 364 §4).

- `TObjNpcEnemy` 0x33 dans la table de création de la zone 0x12 : PNJ de la ville sans rendu, ressources dans la variante 27.
- Les PNJ équipiers (npc170) ne changent pas ; un test le vérifie.

Doc : `docs/dc/365-pnj-cote-de-nuit.md`. Code : `ext/npc280/`, `tools/dc/npc280.py`. Tests : `tests/test_npc280.py`.
