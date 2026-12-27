# Phase 454 — Épisode des quêtes servies et zones GC du serveur (lot 4 du doc 590)

- Demande : à la V2.5 (disque 0x2A) seulement, les quêtes de l'épisode 2 au menu d'une partie épisode 2 seulement, celles de l'épisode 1
  dans une partie épisode 1 seulement, comme au GC. Carte du serveur avec les zones GC des étages, tirées de la variante DC.
- newserv (branche locale `phase454-episode`, sur `phase451-reunion` + `phase376-mericarand`) : clés JSON `V25Episode` et `V25FloorAreas`,
  lues seulement pour une quête `ClientCustomizationOnly`. Filtre du menu avec `V25Episode` ; partie `V25_EP2` filtrée comme épisode 2.
  Carte de la quête et `area_for_floor` avec `V25FloorAreas`. Rien ne change pour un autre disque ni une autre quête.
- quest452 écrit ces clés : épisode 2 si un étage est désigné (F80D) en zone 0x12 ; zones GC par l'inverse de `quest216.GC_AREAS`.
- Banc : `tests/jeu/menu454.py`, une partie épisode 1 et une partie épisode 2, chaque catégorie ouverte. Contrôle : trois quêtes au banc 453.
- Interdits : pas de push, `feature/dc-v25` intacte, pas de fichier de quête dans le dépôt, Flycast sous Xvfb dans un espace réseau vide.
- Doc : `docs/dc/594-episode-quetes-servies.md`.
