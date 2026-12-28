# Phase 379 — Terminaux complets des quêtes du Labo

Demande de la coordination, 2026-12-27, réponse de l'utilisateur sur les capsules : la version complète, après la 378.
- But : copier dans les quêtes le code des terminaux que le GC lit dans ses scripts de zone, pour qu'ils répondent comme au GC.
- Étiquettes et registres renumérotés sans collision ; drapeaux vérifiés libres au DC ; « Disconnect VR link » essayé en pleine quête.
- Mémoire de chaque quête servie, à deux joueurs.
- Toute autre quête reste identique à l'octet, avec un test.

Doc : `docs/dc/585-terminaux-complets.md`. Outil : `tools/dc/terminaux379.py`. Tests : `tests/test_terminaux379.py`. Banc : `tests/jeu/terminaux379.py`.
