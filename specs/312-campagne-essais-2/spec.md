# Phase 312 — Campagne d'essais automatiques, suite

Demande de la coordination (2026-12-22) : reprendre les cas « pas conclus » de la phase 310 (doc 430). Observer et noter ;
ne pas changer le jeu. Doc : `docs/dc/432-campagne-essais-2.md`.

## Ordre

1. Tempest (spécial 0x1E) sur une autre cible, autre difficulté, image ep ; code de l'effet ; GC si possible.
2. MADAM'S PARASOL et la phase 272 par le menu.
3. Règles 1, 2, 3 de Lieux par le vrai chemin : 1 au salon, 2 par l'infirmerie, 3 avec un vrai équipier PNJ.
4. Règle 16 : un vrai rare tombé en quête.
5. Écrans : tekker, « Use » et boutique avec des objets portés.
6. Quête 6-2 : l'échec de l'épreuve (r253).
7. Le reste de `TODO-essais` faisable sans console, sans son et sans réseau.

## Cadre

- Worktree `pso-v2-ep2-312`, branche `phase312`, sur master 7cea5d0.
- Images : `zone249.py build` (gc ; `--equilibrage ep`), dans `../scratch/p312/gdi` et `../scratch/p312/ep/gdi`.
- Flycast sur les écrans :141 à :146, Dolphin sur :147 à :149 ; `unshare -rn`, identité inventée ; au plus 4 cœurs.
- Un défaut trouvé est noté avec sa preuve et son domaine (Lieux ou Objets), jamais corrigé ici.
- Outils de brouillon repris de la 310 (`../scratch/p312/s/`, `q/`). Rien de nouveau dans le dépôt, sauf les docs.
