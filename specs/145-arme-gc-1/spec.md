# Phase 146 — Première arme GC dans le jeu DC (O1)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md`. Étape O1.

## But

Ajouter au jeu DC une arme de PSO Ep1&2 GC dont le modèle est en `.nj` (7 cas sur 303) : entrée ItemPMT,
modèle et texture dans les ressources d'objets, nom et description, moyen de l'obtenir hors ligne.

## Critères

- Choix argumenté de l'arme ; ce qu'il faut changer côté DC (tampon `ItemPMT` 0x6800, borne de groupe
  0x88, tables de modèles, textes) et par quel moyen (données, extension).
- Fichiers générés à la construction depuis les deux disques (rien de versionné) ; patchs par l'extension.
- Moyen d'obtenir l'arme hors ligne (quête, boutique…) ; CDI hors dépôt ; contrôles ; procédure d'essai.
- Doc `docs/251-arme-gc-1.md` ; README, journal, CLAUDE.md.
