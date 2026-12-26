# Phase 441 — Objets tombés sur les planchers hauts

- Défaut trouvé en phase 438 : au Vaisseau, le butin des planchers à plus de 100 de haut tombe sous le sol. Personne ne peut le ramasser.
- Correction : `item_object_drop_to_floor` cherche le sol de 300 plus haut, comme au GC, au lieu de 100. Un seul mot de l'exécutable.
- Condition : aucun objet ne change de place là où le sol est bas.
- Contrôles : calcul sur toutes les cartes ; test qemu qui échoue avec l'ancienne valeur ; jeu hors ligne et à deux, épisodes 1 et 2 ;
  Dolphin pour la règle des monstres tués en haut ; suite complète.
- Doc : `docs/dc/573-planchers-hauts.md`.
