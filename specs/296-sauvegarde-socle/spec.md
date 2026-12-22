# Phase 296 — Socle du nouveau fichier de sauvegarde

Suite de l'étude 295 (`docs/dc/410-sauvegarde-etude.md`). Coordination. Doc : `docs/dc/411-sauvegarde-socle.md`.

## Décisions de l'utilisateur (2026-12-22)

- Fichier à part `PSO_V25__SYS`, 20 blocs : l'image actuelle telle quelle, puis un bloc d'extension de 0xE84 octets
  (marque `P25S`, version, CRC). CRC seul, sans chiffrement. `PSO______2GC` reste commun.
- Conversion une seule fois : au premier chargement sans nouveau fichier, lecture de `PSO______SYS`, écriture du
  nouveau. L'ancien n'est jamais réécrit.
- Compteurs de matériaux d'un personnage converti : estimés d'après ses stats, bornés à la limite GC (250 humains,
  150 sinon ; somme de 5 compteurs). Ici : les 6 compteurs et l'estimation ; la limite elle-même en 298.
- Matériau n° 6 : codes du DC gardés.

## Travail

1. Nom, 20 blocs, bloc d'extension vide (banque 61 à 200 et compteurs à zéro, sauf l'estimation).
2. Conversion à sens unique, VMU pleine (`TAdVmuSpace`).
3. Option de construction pour garder l'ancien comportement.
4. Invariants FICHE et SAUVE paramétriques (nom, blocs).
5. Tests : construction, lecture et CRC du bloc, conversion, ancien fichier intact.
6. Essai Flycast sur une VMU de test.

## Cadre

- Worktree `pso-v2-ep2-295`, branche `phase296-sauvegarde`, sur master 2527dc3.
- Brouillon : `../scratch/p296/`. Écrans Xvfb :151 à :159, `unshare -rn`, console d'essai (identité inventée).
- Pas de code GC ni newserv recopié ; pas de désassemblage SDK. Code par l'extension (preuves recompilées, détours,
  mots posés).

## Fait

Voir le doc 411 et `docs/journal.md`.
