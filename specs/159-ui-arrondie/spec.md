# Phase 159 — Cadres de fenêtres arrondis (interface GC, lot A)

Demande de l'utilisateur (2026-12-19) : savoir « si on peut récupérer l'UI arrondie », puis « Oui » à la construction
d'une image GDI de test avec les cadres arrondis.

## Critères

- Cadres de `TWindowBase` et des boutiques : forme et couleurs GC. Le reste des planches inchangé au pixel près.
- Pas d'extension ; changement de code minimal et listé.
- GDI hors dépôt, relu ; tests ; doc `docs/dc/261-ui-arrondie.md`, README, journal, plan.
