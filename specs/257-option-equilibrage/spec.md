# Phase 257 — Option « équilibrage GC »

_2026-12-21. Doc : docs/dc/377-option-equilibrage.md. Étude : doc 376._

## Exigences

1. `tools/dc/equilibrage.py` : `--equilibrage ep|gc|gc:LISTE` (N, H, V, U) ; défaut `ep`.
2. Retirée de la ligne avant les argparse ; appelée par `zone216.configure` ; reçue par `image260.py`.
3. `gc(difficulte)` et `gc_any()`.
4. Choix écrit dans le journal et dans `equilibrage.json` du dossier de travail.
5. Tests : analyse, refus, `gc()` et `gc_any()`.
6. Images `image260` en `ep` et en `gc` : contrôle OK, identiques ; suite sans échec.
