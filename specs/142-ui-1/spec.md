# Phase 143 — Interface GC portée par l'extension (I1, I2)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md`.
Étapes I1 et I2. Sources : `../pso-v2-ep2/docs/03-code-gc-dc.md` §5, `06-appariement-gc-dc.md`,
`analysis/gc-dc-match.tsv`, `gc-dc-fields.tsv`, export Ghidra GC (`tools/ghidra_gc/run.sh`).

## But

Porter vers le DC, par l'extension de la phase 142 (`tools/extension.py`), deux améliorations
d'interface de PSO Ep1&2 GC :
- I1 : statut d'équipe détaillé (`TWindowPartyStatus`, fille de `TWindowSimpleStatus`) ;
- I2 : messages défilants (`TWindowMessageScroll`), fenêtre oui/non (`TWindowMessageYesNo`),
  coût (`TWindowCost`).

## Critères

- Comportement GC établi par lecture du code GC (noms et champs par l'appariement) et décrit.
- Sources C++ mwshc dans `ext/ui143/` (ou un dossier par amélioration), branchées par détour, vtable
  ou table ; chaque amélioration activable séparément.
- Aucun code GC recopié : réécriture d'après la logique, avec les noms et champs DC.
- CDI hors dépôt ; contrôles sans émulateur ; procédure d'essai pour l'utilisateur.
- Doc `docs/248-interface-gc-1.md` ; README, journal, CLAUDE.md.
