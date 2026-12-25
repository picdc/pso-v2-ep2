# Phase 437 — Ancienne table des gains lue sur le disque

- But : rendre environ 8,8 Ko d'extension (gain 3 du doc 550, choisi par l'utilisateur).
- La table des gains par niveau de la Ver.2 (9 000 octets) ne sert qu'à estimer les matériaux d'une ancienne sauvegarde, à sa conversion.
- Elle devient un fichier de `/PSO/EP2`, lu dans le tas à ce moment, puis rendu.
- Fichier absent ou tas plein : la table chargée par le jeu, sans erreur.
- Contrôles : tests qemu, conversion d'une vraie fiche `PSO______SYS` dans Flycast, banc de charge 343, suite complète.
- Ni option de compilation, ni inline. Doc : `docs/dc/557-gains-disque.md`.
