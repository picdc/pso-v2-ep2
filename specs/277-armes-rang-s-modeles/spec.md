# Phase 277 — Armes de rang S : modèles, photons, traînées

_2026-12-22. Doc : docs/dc/398-armes-rang-s-modeles.md. Étude : doc 394. Phases 275 et 276._

## Exigences

1. Toujours lié (ep et gc). SWORDS, LAUNCHER, CARDS, AXE : modèle, texture, photons, traînées et canon du GC, par
   la table de `ext176_find`.
2. Modèle GC déjà porté : même entrée d'archive. Sinon (AXE, modèle 31) : entrée ajoutée en fin d'archives, sans
   déplacer les autres (mags, boucliers, armes tardives).
3. KNUCKLE (pas de modèle au GC) : modèle du genre, comme avant.
4. `ext176_find` : variante ramenée à 0 pour 0x89 à 0x8D.
5. Formule NMDM explicite, à sortie identique (anciennes entrées des archives identiques à l'octet).
6. Test, ligne de TODO-essais, images `ep` et `gc` (contrôle OK), suite sans échec.
