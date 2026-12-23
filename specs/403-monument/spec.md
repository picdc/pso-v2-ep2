# Phase 403 — Monuments actifs d'emblée (règle GC 31)

Demande de l'utilisateur, transmise par la coordination le 2026-12-23 (doc 20 §7).
- Forêt 2, Grottes 2, Mines 2 : le monument s'active sans attendre Vol Opt, comme au GC (80172EF8 ; Ver.2 8C0F213C).
- Octet de règle 31, actif par défaut, coupé par `--regle-off 31`. Hors ligne seulement.
- Ni la progression ni un drapeau de quête ne doivent casser.

Doc : `docs/dc/503-monuments.md`. Tests : `tests/test_regles403.py`, `tests/jeu/monuments403.py`.
