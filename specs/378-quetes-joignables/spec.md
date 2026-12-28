# Phase 378 — Quêtes joignables (lot 7 du doc 590)

Demande de la coordination, 2026-12-27, accord de l'utilisateur pour le lot 7.
- But : rejoindre une quête en cours, comme au GC, pour le disque 0x2A seulement.
- Étude d'abord (doc 584) : ce que fait le GC, ce qui manque au DC et à newserv, coût dans l'extension, quêtes joignables au GC. Arrêt si plus de 4 Ko environ.
- Essais à deux puis à quatre : une quête du Labo, q201, une quête de l'épisode 1. Mémoire (doc 542) et TA.
- newserv : jamais poussé, `feature/dc-v25` intacte.

Doc : `docs/dc/584-quetes-joignables.md`. Bancs : `tests/jeu/joindre378.py`, `tests/jeu/quete453.py --arrivee`. Outil : `tools/dc/quest452.py`.
