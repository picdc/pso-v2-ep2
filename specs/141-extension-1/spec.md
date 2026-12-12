# Phase 142 — Chargeur, disque et extension de code (L2, L3)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md` après le
relink (phase 141). Étapes L2 et L3 de ce plan ; étude : `../pso-v2-ep2/docs/04-edition-des-liens.md` §4–6.

## But

Pouvoir ajouter du code (et des données) au jeu au-delà de la zone libre de 10 Ko, sans déplacer le
binaire d'origine : une **extension** liée à une adresse fixe, chargée au démarrage, branchée par
détours, vtables ou tables de pointeurs.

## Critères

- L2 : le décodage de `DP_ADDRESS.JPN` par `1ST_READ.BIN` de l'EP est lu et documenté (longueur, somme,
  adresse de copie). On sait produire un CDI avec un `DP_ADDRESS.JPN` plus long ou un fichier de plus.
- L3 : `tools/extension.py` (ou équivalent) lie une extension (sources C/C++ mwshc) contre les symboles
  du jeu, la place dans l'image ou dans un fichier, pose le chargement et les branchements, et produit
  un CDI par `tools/cdi_patch.py` (étendu si besoin).
- Démonstration : une fonction d'extension visible en jeu (par ex. un texte ou un compteur), plus le
  patch d'expérience ×10 de la phase 140 refait par l'extension.
- Contrôles sans émulateur : relecture du CDI, désassemblage des branchements, mémoire réservée hors du
  tas. Essai Flycast et console : l'utilisateur.
- Doc `docs/247-extension-1.md` ; README, journal, CLAUDE.md.
