# Phase 300 — Cadence d'attaque du Booma (étude)

Demande de la coordination (2026-12-22) : un Booma frappe toutes les 45 trames sur DC, 97 sur GC (doc 369 §3).
- Trouver la cause : période d'attaque de l'IA, recul ou étourdissement du joueur, lecture GC toutes les 0,25 s.
- Mesurer un autre monstre de l'épisode 1 (Savage Wolf ou Rag Rappy).
- Si la cause est une règle GC à porter : la proposer avant de coder (bloc des règles 5 à 15, ou `--equilibrage gc`).
- Doc : `docs/dc/420-cadence-booma.md`. Outil : `tests/jeu/cadence300.py`. Test : `tests/test_cadence300.py`.
