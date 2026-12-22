# Phase 298 — Règle 28 : limite des matériaux

_2026-12-22. Doc : `docs/dc/413-limite-materiaux.md`. Bloc des règles : phase 250 (doc 370). Compteurs : phase 296._

## Exigences

1. Relire au GC 803368C4, 8033678C, 80336814, 80336860 et leurs appelants ; au Ver.2 8C258BB0. Dire comment le GC refuse.
2. Compter chaque matériau dans `ext296_ext()->materiaux` ; refuser au-delà de `ext296_limite(classe)`. Un matériau
   refusé n'est jamais consommé.
3. Écart décidé : la précision compte dans la somme (six compteurs). Codes du Ver.2 inchangés. PV et PT à part.
4. Joueur local seulement. Règle à 0 : dire si les compteurs suivent.
5. Octet 28 (8C2B7D5C), à 1 par défaut. Tests, guide Flycast, images `defaut` et `ep`, suite sans échec.
