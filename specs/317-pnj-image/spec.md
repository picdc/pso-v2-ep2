# Phase 317 — PNJ équipiers dans l'image commune

Demande : coordination. L'utilisateur garde les améliorations des PNJ de la phase 170 pour le jeu seul avec PNJ.
Constat de la phase 370 (doc 470) : Reverser ne vise pas un PNJ mort dans l'image de `zone249.py`.

- Les patchs de `tools/dc/npc170.py` (`equipiers`, `experience`, `armes`, `ranimer` ; `infini` éteint) dans la chaîne
  commune (zone249 → image260 → … → zone154), **par défaut**.
- Une option pour les couper, dans l'esprit des autres : `--pnj off`, `--pnj LISTE`, `--pnj-atomiseurs N`.
- Vérifier la place : CODE_AT, dictionnaire, extension 8CF80000, détours des autres phases, mots `expect`.
  Préférence : une unité de l'extension.
- Atomiseurs du PNJ et règle 29 : dire ce que ça donne ; corriger le doc 290 s'il le faut.
- Un test par patch dans la chaîne : présent par défaut, absent quand il est coupé.
- Image gc par défaut : « contrôle : OK », marge d'extension.
- Flycast : Reverser et Moon Atomizer sur un PNJ mort ; un PNJ qui ranime le joueur ; réserve refaite en ville ;
  arme gardée à la mort.

Doc : `docs/dc/437-pnj-image-commune.md`. Code : `tools/dc/pnj317.py`, `tools/dc/image260.py` (une ligne).
Test : `tests/test_pnj317.py`. Brouillon (hors dépôt) : `../scratch/p317/`.
