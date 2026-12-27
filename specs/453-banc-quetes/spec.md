# Phase 453 — Banc en ligne par quête servie (lot 3 du doc 590)

- Demande de l'utilisateur : pour chaque quête servie par la phase 452, un banc automatique en ligne : visible au menu du guichet, prise,
  chaque étage chargé, règle mémoire, serveur sans erreur, fin (registre 255 comme au doc 540) et récompense.
- Banc `tests/jeu/quete453.py`, sur les bancs existants (`quete373`, `quatre370`, `sonde370`, `tour416`, `quetes_v25`).
- Menu lu dans le journal du serveur (listes A2 envoyées après les appuis au guichet) : catégorie et quête choisies à leur rang.
- Règle mémoire (doc 542) : creux du tas >= 65 536, plus grand bloc >= 32 768, 0 refus de syMalloc (exception à quatre sur la carte 21,
  sans objet ici : une ou deux consoles). 0 « Ignored error » au journal du serveur.
- Flycast seulement sous Xvfb dans un espace réseau vide (`pilote`), identités inventées (`base-essai*`), contre le newserv d'essai local
  de la phase 451 (`scratch/p451/ns`). Image : la plus récente de master (phase 372).
- Couverture : toutes les quêtes à un joueur ; trois quêtes représentatives à deux.
- Échec dû au jeu ou au serveur : documenté, rien corrigé sans l'accord de l'utilisateur.
- Doc : `docs/dc/593-banc-quetes-servies.md` (tableau par quête).
