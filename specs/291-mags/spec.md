# Phase 291 — Règles 26 et 27 : invincibilité du mag, déclencheur « PV bas »

_2026-12-22. Doc : `docs/dc/403-mags.md`. Bloc des règles : phase 250 (doc 370). Demande : doc 21 §7._

## Exigences

1. Relire au GC 8011318C et 80112904 ; au Ver.2 8C07DD04 et 8C07E398 ; dire les écarts avec le doc 20.
2. Remplacer les fonctions Ver.2 (preuve recompilée). Les PV précédents (champ +0x1DC du mag GC) : sans toucher la
   taille du mag du Ver.2.
3. Octets 26 et 27, à 1 par défaut, désactivables. Tests (forme et qemu), lignes TODO-essais.
4. Images `defaut` et `ep` : « contrôle : OK » ; suite sans échec.
