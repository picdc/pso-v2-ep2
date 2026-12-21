# Spec: Phase 214 — Deldepth

Doc : `docs/dc/332-deldepth.md`. Étude : faite hors dépôt (faits seulement).

## Critères
1. Deldepth (type GC 0xDB) et sa mine réécrits pour le DC dans `ext/enemy214/`, sur le modèle du Pofuilly Slime DC prouvé.
2. Selftest qemu : tous les cas OK ; `tests/test_enemy214.py` vert.
3. Coût en tas mesuré et noté (part commune Sinow Zoa/Zele + Deldepth : 230 Ko au plus).
4. Activation dans les Fonds marins (retrait de 0xDB de LATER) et essai Flycast après la phase 199 de Lieux.
