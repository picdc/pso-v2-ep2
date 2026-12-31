# Phase 497 — Connexion rapide : le premier réglage FAI complet

Demande de l'utilisateur, relayée par la coordination : sur sa console, le réglage 1 est vide et il utilise le 2. La connexion rapide demandait le 1 et
retombait sur l'écran du FAI.

Critères :

1. Par défaut : réglage 1 s'il est complet, sinon 2, sinon l'écran d'origine. Même test qu'avant : identifiant non vide et un numéro.
2. `--connexion-fai auto | 1 | 2` ; 1 et 2 forcent un réglage, comme avant.
3. Essais `qemu-sh4` et Flycast strict : les deux complets, 1 vide, les deux vides. Suite complète verte.
