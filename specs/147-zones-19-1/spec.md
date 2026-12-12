# Phase 148 — Tables de zones et d'étages au-delà de 18 entrées (Z2)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md`. Étape Z2,
par le déplacement ciblé (L5) rendu possible par la table des pointeurs (phase 147, `tools/pointers.py`).

## Critères

- Inventaire de tout ce qui est indexé par la zone (0..0x11) ou par l'étage (0..0x11) : tables, tableaux
  `[18]`, boucles bornées, comparaisons, switch, fichiers par zone ; références de chacun
  (`tools/pointers.py refs`) ; ce qu'il faut agrandir pour une zone de plus et pour un étage de plus.
- Outil de déplacement (L5) : déplacer une table dans l'extension et réécrire toutes ses références ;
  bornes changées par l'extension.
- Démonstration : une zone 0x12 (copie d'une zone existante, par ex. Forêt 1 ou le Temple) atteinte par une
  quête hors ligne, sans casser les 18 zones d'origine. CDI hors dépôt ; contrôles ; procédure d'essai.
- Doc `docs/253-zones-19-1.md` ; README, journal, CLAUDE.md.
