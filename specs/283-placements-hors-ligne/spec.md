# Phase 283 — Placements hors ligne de l'épisode 1 du GC

Décision de l'utilisateur (2026-12-22, par la coordination) : avec `--equilibrage gc`, reprendre aussi les placements
hors ligne d'origine de l'épisode 1 (doc 380 §5 point 1).
- Fichiers du GC (ou de la Ver.2 d'origine s'ils sont identiques), pour chaque zone.
- Seulement si `equilibrage.gc_any()`, ou par difficulté si les fichiers diffèrent par difficulté. En ep, rien.
- Contrôle : nombre d'ennemis par zone égal à celui du GC.
- Banc : la vague de la Forêt 1 (salle 4, vague 1) a 2 Booma, comme sur GC.
- Outil : `tools/dc/set283.py`. Test : `tests/test_set283.py`. Doc : `docs/dc/368-placements-hors-ligne.md`.
