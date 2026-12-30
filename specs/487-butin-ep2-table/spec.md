# Phase 487 — Zone de butin de l'épisode 2 : bonne table de fonctions

- `ext190_drop_area` lit la table de fonctions d'ItemDLL au mot +4 de `item_dll_file`, comme le jeu, et non au mot +0.
- Aucun changement voulu des tirages : zones 1 à 10 inchangées.
- Contrôles : test qui échoue avant ; monstres tués et caisses cassées en strict, hors ligne et en ligne ; revue des autres appels par table dans `ext/` ; suite complète.
- Doc : `docs/dc/633-butin-ep2-table.md`.
