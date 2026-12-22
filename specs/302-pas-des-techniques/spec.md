# Phase 302 — Pas de puissance des techniques

Demande de la coordination (2026-12-22) : vérifier la règle 4 (Rabarta 16 plus faible que 15), puis corriger les pas de la phase 281.
- Les pas du GC doivent arriver dans la fonction réellement appelée (copie recompilée). Test pour chaque valeur.
- Relever les autres phases qui écrivent dans une fonction détournée ; arrêter la construction dans ce cas.
- Doc : `docs/dc/422-pas-des-techniques.md`. Outil d'essai : `tests/jeu/puissance302.py`.
