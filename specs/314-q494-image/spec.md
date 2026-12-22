# Phase 314 — q494 dans l'image

Demande : coordination, suite de la phase 313 (doc 433 §4).

- Lever les blocages de q494 : départs absents (étages 2, 3, 5 à 9), objets hors règles (0xDE, 0x20F, 0x225, 0x226),
  téléporteur vers la Tour (étage 0x11).
- Règles d'objets le temps d'une quête seulement (`quest320.patched`).
- Image, puis tas mesuré dans Flycast étage par étage. Si le tas ne suffit pas : s'arrêter et proposer, ne rien couper
  sans le dire.
- q201, q216, q239 et les 18 quêtes du Labo identiques à l'octet près.

Sources : quêtes de newserv (accord du 2026-12-21), copie locale, jamais commitées.

Doc : `docs/dc/434-q494-image.md`. Code : `tools/dc/quest320.py`, `ext/zone184/zone184.cpp`. Tests : `tests/test_quest314.py`.
