# Phase 486 — Vidage du cache d'instructions

- Remplacer l'appel à `syCacheICI_P2_` par une fonction à nous, qui reste huit instructions en P2 après l'écriture de CCR.
- Ne pas modifier le code du SDK. Phase séparée du diagnostic (485) et de l'alignement (484).
- Contrôles : test du code machine ; un module chargé et exécuté dans une arène de boss ; suite complète.
- Doc : `docs/dc/632-cache-instructions.md`.
