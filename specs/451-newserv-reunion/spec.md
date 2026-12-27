# Phase 451 — Réunion des branches newserv (lot 1 du doc 590)

- Demande de l'utilisateur (lots 1 à 3 du doc 590 acceptés) : une branche locale de newserv qui réunit les branches terminées et déjà
  employées par des phases fusionnées. Rien n'est poussé ; `feature/dc-v25` n'avance pas : l'utilisateur décide.
- Branche `phase451-reunion`, depuis `feature/dc-v25` (312b02db9), dans son propre arbre de travail git (brouillon `scratch/p451/newserv`).
- À réunir : `phase347-ep2-multi` (phase 347), `phase359-ep2-maps` (phase 359) ; vérifier `phase376-ep2-maps` et `phase419-unseal`.
  Exclues : `phase376-mericarand`, `phase445-*` (travaux en cours de Lieux et Objets).
- Conflits : garder le comportement des deux côtés ; chacun documenté.
- Contrôles : construction ; tests de newserv (ctest) comparés à la base ; `newserv_export.py --verifier` (cartes du serveur = image).
- Doc : `docs/dc/591-newserv-reunion.md`.
