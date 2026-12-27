# Phase 460 — Butin de l'épisode 2 par classe

- Demande de l'utilisateur : chaque Section ID dédiée à une classe en épisode 2, tous les rares restant accessibles.
- Choix de l'utilisateur : tables différentes dans une même classe ; échange strict (objets et taux du GC) ; baisse des objets neutres
  acceptée ; Whitill mixte ; option `--butin-sections classe|gc`, « classe » par défaut.
- Changement : `ITEMRT.AFS`, entrées 40 à 79, à taille égale. Aucun code du jeu, aucune place dans l'extension, aucun code du serveur.
- Contrôles :
  - par difficulté, mêmes ensembles de rares accessibles ; par monstre et par zone de caisses, mêmes objets et mêmes taux ;
  - chaque arme propre à une classe tombe dans une de ses trois sections ;
  - `gc` rend les tables d'avant ; l'épisode 1 et `ITEMPT.AFS` ne changent pas ;
  - tables du serveur identiques à celles de l'image (`newserv_export.py --verifier-tables`) ;
  - en jeu, en Ultimate, une section par classe : tirage du jeu et tirage du serveur ; suite complète.
- Doc : `docs/dc/600-butin-par-classe-etude.md`.
