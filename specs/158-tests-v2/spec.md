# Phase 158 — Suite de tests de PSO Ver.2 et de ses patchs

Demande de l'utilisateur (2026-12-19) : « Lance la suite de tests sur la V2 et les patchs ».

Périmètre : jeu V2 d'origine, mécanisme d'extension (demo142), GDI, patchs 155, 156, 157.
Hors périmètre : le contenu importé d'Ep1&2 (phases 143 à 146, 152 à 154) et ses convertisseurs.

- Lanceur unique : `python3 tests/run.py [--slow]` ; socle `tests/common.py`.
- **Lot A, données** : `tests/test_donnees_*.py` (placements, création, portes, téléporteurs, quêtes, objets).
- **Lot B, code** : `tests/test_code_*.py` (patchs 155–157, recouvrements, vtables, pointeurs, qemu-sh4).
- **Lot C, images et mémoire** : `tests/test_image_*.py` (GDI, ISO, reconstruction, tas, VRAM, RAM son).
- Chaque test doit pouvoir échouer : contre-épreuve par mutation, notée dans la doc.
- Une anomalie du jeu d'origine est une exception nommée et justifiée, jamais un seuil relâché.
- Doc : `docs/dc/260-tests-v2.md`.
