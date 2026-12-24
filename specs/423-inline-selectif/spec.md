# Phase 423 — Code froid compilé sans recopie en ligne

Décision de l'utilisateur (2026-12-24) : « inline sélectif », pour rendre de la place à l'extension avant la phase 422.

- `-cw_inline noauto` seulement pour le code froid : menus, sauvegarde, quêtes, objets, PNJ hors combat, outils de chargement.
- Le code chaud garde la recopie : combat, IA, rendu, boucle de zone, tout ce qui tourne à chaque image. Dans le doute, une source
  reste chaude.
- Aucun code source ne change, seulement les options de compilation.

Accepté quand : un tableau classe chaque source avec son gain ; la cadence de deux ou trois combats chargés ne bouge pas ; tests
qemu, image et suite complète passent.
