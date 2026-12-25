# Phase 436 — Table de /PSO/EP2 réduite en mémoire

- But : rendre environ 14 Ko d'extension (gain 1 du doc 550, choisi par l'utilisateur). Le tas ne perd rien en zone.
- Avant : 448 places de 44 octets. Après : 12 octets par fichier (condensé du nom, position, taille).
- Le dossier complet est lu dans un bloc du tas au démarrage, réduit, puis le bloc est rendu.
- Le jeu ouvre un fichier avec une entrée complète : elle est refaite sur la pile, pour ce fichier seul.
- La construction refuse deux noms de même condensé, entre nos fichiers ou avec un fichier du jeu.
- Contrôles : tests qemu (dont la vraie `gdFsOpenG`), place mesurée sur l'image, banc de charge 343, suite complète.
- Ni option de compilation, ni inline.
- Doc : `docs/dc/556-table-fichiers.md`.
