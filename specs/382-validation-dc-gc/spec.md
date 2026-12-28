# Phase 382 — Validation globale de l'image, Dreamcast contre GameCube

Demande de l'utilisateur, relayée par la coordination (2026-12-28). Doc : `docs/dc/617-validation-dc-gc.md`.

- Image : `../scratch/p470/gdi` (master 77f6b28). Serveur : copie de `../scratch/p470/ns`. Brouillon : `../scratch/p382/`.
- Aucun code de jeu changé. Les défauts sont rapportés, pas corrigés.
- Pour chaque point : OK, écart attendu (choix déjà fait) ou défaut.
- Parcours :
  1. titre, menus, choix de l'épisode, création de personnage (`creation382.py`) ;
  2. les deux villes, toutes les zones et tous les boss des deux épisodes en jeu libre (`tour382.py`), même personnage, même variante, même
     position, même angle ;
  3. en ligne, DC seul : partie à deux dans chaque épisode, une quête de chaque épisode, un joueur avec trois PNJ ;
  4. sauvegarde et rechargement.
- Flycast et Dolphin sur des écrans virtuels, réseau coupé, identités inventées, horloge d'origine. Cœurs 6 à 11.
- Photos et vidéos : `photos/validation-382/`.
- Les points touchés par la phase 447 seront refaits après sa fusion.
