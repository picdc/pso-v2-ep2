# Phase 307 — Décors des cartes de l'épisode 2

Suite du doc 426 (§5), demande de la coordination.
- But : charger les `map_*d.dat` du GC (particules, lumières, sons, radar, objets de décor) dans la zone 0x12.
- Seulement les classes que le DC a déjà, avec leur modèle chargé. Les autres sont listées.
- Aucun étage de quête ou de jeu libre sous 150 Ko libres ; chaque carte sous 0,9 × 0x10F700 dans le TA ; quêtes identiques à l'octet.

Doc : `docs/dc/427-decors.md`. Test : `tests/test_decors307.py`.
