# Phase 390 — Test global de l'image commune, Dreamcast contre GameCube

Demande de l'utilisateur (2026-12-23) : « programmer une session de test de l'image finale, pour voir comment le jeu
fonctionne sur GC et DC et si tout est en ordre. Tester globalement que tout fonctionne correctement. Avec des
screenshots et vidéos pour me montrer la différence entre DC et GC si c'est faisable. » Coordination.

- Image : `zone249.py build` sur master 6828eee (équilibrage gc par défaut), quatre cœurs. Brouillon : `../scratch/p390/`.
- Flycast (DC) et Dolphin (GC, `GPOP8P.iso`, carte de « Tali » copiée) sur des écrans Xvfb à nous, réseau coupé,
  identités inventées (console `scratch/p220/flycast-base` copiée). Un émulateur de chaque sorte au plus.
- Couvrir : démarrage, menus, choix de l'épisode, ville ; chaque étage Ep2 du jeu libre et quatre zones Ep1 avec un boss ;
  combat (monstres GC, Ultimate) ; sauvegarde 296 et rechargement ; une quête Ep2 hors ligne ; l'épisode 2 en ligne contre
  le newserv local (scratch/p181, branche locale `feature/dc-v25`).
- Pour chaque arrêt : même étage, même variante, même endroit des deux côtés (le GC d'abord, sa position et son angle
  recopiés côté DC), une photo par côté, une vidéo de 16 s de jeu par côté, remise au temps du jeu, puis côte à côte.
  Planche contact de toutes les paires.
- Relevés DC : ennemis, objets, tas libre, volume rangé du TA (sonde de la phase 316), pas du jeu. GC : monstres, variante.
- Aucun code de jeu changé. Outils de test ajoutés : `tests/jeu/tour390.py`, `tests/jeu/quete390.py`,
  `tests/jeu/console390.py`.

Doc : `docs/dc/480-test-global-dc-gc.md`. Photos et vidéos : hors dépôt.
