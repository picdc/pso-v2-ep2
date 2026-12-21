# Spec: Phase 209 — Mags du niveau 100

Doc : `docs/dc/327-mags-niveau-100.md`. Lot suivant des objets (doc 17).

## Critères
1. Neuf mags du GC (Deva, Rati, Savitri, Rukmin, Pushan, Diwari, Sato, Bhima, Nidra : types 0x39 à 0x41), ids 0x32B à 0x333,
   fiches et noms du GC ; « ???? » passe au type 0x42.
2. Modèles et textures du GC convertis, demandés par `TItemMag::activate` ; lignes d'`ItemMagEdit` (sous-objets, palettes,
   stades) prises au GC.
3. Bornes à 57 de TItemMag portées à 66.
4. Évolution du GC au niveau 100 (FUN_80111b5c), tentée avant celle du niveau 50 ; table de 18 types lue dans PsoV3.dol.
5. qemu : la règle pour 6 classes, 10 sections, 4 jeux de stats. Flycast : les neuf portés ; une évolution réelle.
