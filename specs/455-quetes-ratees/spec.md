# Phase 455 — Les trois quêtes ratées au banc 453 (doc 590, lot 4)

- Demande : q222 rejouée avec une fiche qui a le drapeau 0x52, posé comme le jeu le pose ; q216 (écran noir au guichet final) ;
  q239 (retour au Labo, un objet et un ennemi aux étages 5 à 8). Pour chacune, comparer au GC dans Dolphin (doc 581 §6).
- Faute de nos outils ou du serveur : corriger. Défaut de la quête GC d'origine : documenter.
- Banc 453 étendu : `--avant drapeau52` (fonction du jeu `quest_flag_set_or_send`), étages de scène (q239), quêtes sans fin au guichet.
- Dolphin seulement sous Xvfb, dans un espace réseau vide, identité inventée (carte de la phase 376), contre le newserv d'essai.
- Doc : `docs/dc/595-quetes-ratees.md`.
