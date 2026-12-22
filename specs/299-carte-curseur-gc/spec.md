# Phase 299 — Carte en grand et curseur de verrouillage au style GC

Décision de la coordination (2026-12-22, d'après les docs 360 et 361) : quatre retouches d'interface.
1. Carte en grand : aide sur quatre lignes, comme le GC (« L Button / Zoom in / R Button / Zoom out »).
2. Carte en grand : boussole GC (base et aiguille du radar) au lieu de l'hexagone DC.
3. Carte en grand : titre du GC (« Mountain Area »), toutes les zones, cinq langues.
4. Curseur de verrouillage : modèles GC de `bm_ply_lock_on_cursor.bml`. Couleurs du DC (doc 284 §3).

Hors champ : cadre des fenêtres (`TWindowBase_draw_frame`), menu Start, bordure intérieure de la carte.

- Code : `ext/carte299/` (core.json, carte299.cpp ; essais.cpp pour les tests).
- Outil : `tools/dc/carte299.py`, appelé par `tools/dc/zone249.py` (avec `--gc-files`).
- Textes et modèle lus sur le disque GC à la construction, dans le dossier de travail. Rien du disque dans le dépôt.
- Tests : `tests/test_carte299.py` (qemu). Essai : photos Flycast, jungle Ep2, étage 8, variante 1,1.
- Doc : `docs/dc/414-carte-curseur-gc.md`.
