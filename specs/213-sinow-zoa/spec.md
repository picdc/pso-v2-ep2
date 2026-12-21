# Spec: Phase 213 — Sinow Zoa / Sinow Zele

Doc : `docs/dc/331-sinow-zoa.md`. Étude : faite hors dépôt (faits seulement).

## Critères
1. Sinow Zoa et Sinow Zele (type GC 0xE0, param6 > 0 : Zele) réécrits pour le DC dans `ext/enemy213/`, sur le modèle de Sinow Beat DC prouvé.
2. Selftest qemu : tous les cas OK ; `tests/test_enemy213.py` vert.
3. Coût en tas mesuré et noté (part commune Sinow Zoa/Zele + Deldepth : 230 Ko au plus).
4. Activation dans les Fonds marins (0xE0 distingué de l'Epsilon de la Tour par la zone) et essai Flycast.
