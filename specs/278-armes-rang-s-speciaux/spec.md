# Phase 278 — Armes de rang S : spéciaux 1 à 16

_2026-12-22. Doc : docs/dc/399-armes-rang-s-speciaux.md (§1). Étude : doc 394._

## Exigences

1. Lire d'abord le code GC (faits seulement) : où data1[2] devient un effet.
2. Toujours lié (ep et gc), pour les 30 types de rang S (base `TItemWpnOriginalName`).
3. data1[2] = 1 à 16 : comportement du GC (spécial ordinaire, effet propre de Jellen et Zalure, regain de HP- et
   TP-Revival). data1[2] = 0 : Ver.2 inchangé.
4. Copies prouvées de `TItemWpnOriginalName.cpp`, aucune adresse touchée par un autre manifeste.
5. Test (qemu), ligne de TODO-essais, images `ep` et `gc` (contrôle OK), suite sans échec.
