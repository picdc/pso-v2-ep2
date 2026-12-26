# Phase 440 — Objets au sol et mag : l'étage, pas la zone

- Défaut trouvé en phase 438 : en épisode 2, les objets au sol ne réapparaissent pas quand on arrive ou revient sur un étage.
- Correction : `area_create_item_objects` passe `current_floor` à la fonction qui repose les objets.
- Même confusion pour le mag : il ne voyait aucun changement d'étage, donc aucun boss, en épisode 2.
- Inventaire, lu dans le code, des fonctions qui lisent la zone. Seuls les cas d'objets sont corrigés ici.
- Contrôles : tests qemu qui échouent avec l'ancien code ; hors ligne et à deux, épisodes 1 et 2 ; banc de charge 343 ; suite complète.
- Doc : `docs/dc/572-objets-au-sol-ep2.md`.
