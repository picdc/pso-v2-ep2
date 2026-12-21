# Phase 275 — Armes de rang S : socle

_2026-12-21. Doc : docs/dc/395-armes-rang-s-socle.md. Étude : doc 394._

## Exigences

1. Toujours lié (ep et gc) : groupes d'arme 0x89 à 0x8D (GC A5 à A9), « ???? » en 0x8E.
2. Bornes 0x89 → 0x8E, test de rang S jusqu'à 0x8D, `srank_weapon_build` genre < 31 ; un seul point de changement
   par borne, pas de détour.
3. `weapon_create_funcs` copiée avec 0x8E entrées.
4. Aller-retour de l'encodage v2 exact sous qemu ; sinon arrêt et constat.
5. Autre client v2 et newserv : lus ; pas de plantage d'un autre joueur, sinon filtre en ligne.
6. Test, ligne de TODO-essais (guide Flycast), images `ep` et `gc` (contrôle OK), suite sans échec.
