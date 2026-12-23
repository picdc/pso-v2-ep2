# Phase 358 — Distance de vue réglée pour quatre joueurs

- But : aucune carte de l'épisode 2 au-dessus de 0,9 de la zone du TA (0x10F700), joueur et trois équipiers devant la caméra.
- Moyen : distance de vue par carte (`zone152.VIEW_MAX`), brouillard plein à cette distance (`ext/zone354`), refus à la construction
  au-delà de la limite de chaque carte (`cull.check_view`).
- Doc : `docs/dc/468-vue-quatre.md`.
