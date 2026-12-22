# Phase 269 — Caisses à contenu fixe de l'Ep2, butin tiré par newserv

Doc : `docs/dc/388-caisses-ep2-serveur.md`. Décision de l'utilisateur (2026-12-22) : donner au serveur les cartes de
l'épisode 2 de notre image, comme newserv le fait pour l'épisode 1. Décision 6 du doc 381.

## Critères

1. Étude : chargement des cartes Ep1 du DC v2 par newserv, fichiers Ep2 de l'image, variante en cours, nombre de
   caisses à contenu fixe.
2. `tools/dc/newserv_export.py --maps DOSSIER` : cartes d'objets Ep2 telles quelles, avec un manifeste. Test mis à jour.
3. newserv, `V25_EP2_SOLO`, mode serveur : la caisse de la demande est retrouvée dans les cartes ; contenu fixe donné ;
   sinon le chemin de la phase 266. Cartes absentes : hasard, noté au journal.
4. Flycast isolé + newserv local : une caisse fixe donne son contenu (arme, armure) ; une caisse ordinaire reste au
   hasard. Témoin sans cartes.
5. Suite `tests/run.py -j 3` ; ctest de newserv 17 sur 19.
