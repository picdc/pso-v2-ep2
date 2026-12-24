# Phase 392 — Deuxième test global de l'image commune, Dreamcast contre GameCube

Demande de l'utilisateur (2026-12-24, doc 21 « Fin des défauts du test global ») : nouveau test global DC/GC sur l'image
finale, avec photos et vidéo (VirtualGL), après la phase 340 de Lieux. Coordination.

- Image : `zone249.py build --equilibrage gc` sur master a100582 (phases 340 et 419 fusionnées), quatre cœurs (4-7).
  Brouillon : `../scratch/p392/`.
- Flycast et Dolphin sur des écrans Xvfb à nous, rendu sur la carte graphique par `vglrun -d egl` (phase 391), réseau coupé,
  identités inventées (console de la 390 copiée). Un émulateur de chaque sorte au plus.
- Couvrir :
  1. les 23 arrêts de la 390, même méthode (GC d'abord, variante, position et angle recopiés côté DC), photo, vidéo de 16 s
     de jeu par côté, côte à côte, planche contact ;
  2. les classes GC (HUcaseal, FOmar, RAmarl) des deux côtés ; TSUMIKIRI J-SWORD, Heart Key, pile de 99 ; les défauts de la
     390 corrigés depuis (330 à 339, 377) ; les pires vues de la phase 340 (doc 520) ;
  3. en ligne, newserv local `feature/dc-v25` 312b02db : q204 (9204), q223 (9223), q224 (9224) ;
  4. relevés DC : ennemis, objets, tas libre, TA à un joueur (sonde 316) et à quatre (`ta340.py`), fin de l'extension.
- Aucun code de jeu changé. Outils ajoutés : `tests/jeu/tour392.py`, `tests/jeu/lancer392.py`.

Doc : `docs/dc/482-test-global-2.md`. Photos et vidéos : hors dépôt, copiées pour l'utilisateur dans
`photos/test-global-392/`.
