# Phase 263 — newserv tolérant aux objets portés

Plan du doc 381 §4. Décision de l'utilisateur (2026-12-22) : tout le plan, 263 d'abord. Doc : `docs/dc/382-newserv-tolerance.md`.

## But

Plus de déconnexion quand un V2.5 utilise un objet porté en ligne, même en partie Ep1 et en mode CLIENT.

## Cadre

- newserv local `../scratch/p181/newserv`, branche `feature/dc-v25`, un commit local. Jamais poussé.
- Ici : faits seulement (fichiers, fonctions). Aucune ligne de newserv recopiée.
- Build hors source : `../scratch/p263/build.sh` (4 cœurs).

## Critères

1. Grinder, outil « Use » inconnu, mag, disque 16 à 20, achat : ni exception non rattrapée, ni déconnexion.
2. Notifications `$itemnotifs` : objet porté sans exception.
3. Tests de newserv : mêmes résultats qu'avant (17 sur 19).
4. Rien ne change pour les autres versions.
