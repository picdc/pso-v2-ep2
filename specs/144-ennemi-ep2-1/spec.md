# Phase 145 — Premier ennemi de l'Episode II sur une carte DC (Z3)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md`. Étape Z3.

## But

Valider toute la chaîne de portage sur un ennemi : classe GC réécrite en C++ mwshc d'après la logique
(noms et champs DC par l'appariement), modèle, mouvements et textures convertis (`tools/convert` de
pso-v2-ep2), entrée de création, placement par une quête hors ligne (outillage de la phase 144).

## Critères

- Choix argumenté de l'ennemi (taille de code, parent DC prouvé, ressources en `.nj`, dépendances).
- Classe portée dans `ext/` et liée par l'extension ; création branchée sans casser les ennemis existants.
- Ressources converties à la construction depuis le disque GC (rien de versionné), chargées par le jeu.
- Quête hors ligne de démonstration ; CDI hors dépôt ; contrôles sans émulateur ; procédure d'essai.
- Doc `docs/250-ennemi-ep2-1.md` ; README, journal, CLAUDE.md.
