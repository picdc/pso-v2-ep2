# Phase 301 — Règle 5 : recul du joueur touché

Validée par la coordination (2026-12-22) d'après le doc 420 : règle 5 du bloc, active par défaut, hors `--equilibrage`.
- Avant de coder : sortie de 8C052F94 ; raison réseau éventuelle de l'absence du recul (doc).
- Contrôles : banc Forêt 1 (cadence et déplacement égaux au GC) ; Savage Wolf ou Rag Rappy ; pas de traversée de mur ;
  en ligne si le banc le permet, sinon TODO-essais.
- Doc : `docs/dc/421-recul-joueur.md`. Module : `ext/regles301/`. Test : `tests/test_regles301.py`.
