# Phase 295 — Une sauvegarde propre à notre version (étude)

Demande de l'utilisateur (2026-12-22) : on peut changer la sauvegarde, quitte à ce qu'elle ne marche qu'avec notre
version. Cadre : fichier à part que le jeu d'origine ne voit pas ; ancien fichier intact ; conversion à sens unique.
Doc : `docs/dc/410-sauvegarde-etude.md`. Coordination. Pas de code de jeu, pas de code serveur.

## Questions

1. Format actuel : fichiers VMU, blocs, tailles, fiche, banque, somme, chiffrement, fonctions.
2. Ajouter un fichier à part : nom, taille, blocs, manque de place.
3. Ce qui part en ligne (DC v2, newserv V2.5) ; effet d'une banque de 200 places.
4. Pour chaque but (banque 200, matériaux, classes 9 à 11, armes à desceller) : changements, coût, risques.
5. Découpage en phases ; décisions de l'utilisateur.

## Cadre

- Worktree `pso-v2-ep2-295`, branche `phase295-sauvegarde`, sur master a1ded9a.
- newserv : `../scratch/p181/newserv`, branche locale `feature/dc-v25` (645f6510). Lecture seule. Faits seulement.
- GC : export Ghidra hors dépôt (`build/decomp/`). Faits seulement (adresses, constantes).
- Mesures : `decomp/dumps/pso-ram.bin` (tailles en blocs), `decomp/build/baserom.bin` (mots littéraux, chaînes).

## Fait

- Lecture : `TAdVmuSaveCheck.c`, `TCheckRoomSequence.c`, `TShopGetItemWindow.c`, symboles de decomp ; docs 263, 271,
  320 ; newserv `SaveFileFormats.hh`, `PlayerInventory.hh`, `CommandFormats.hh`, `ReceiveCommands.cc`,
  `ReceiveSubcommands.cc`, `Items.cc`, `ItemData.*`, `LevelTable.cc`.
- Proposition : nom `PSO_V25__SYS`, image de 0x16FC inchangée + bloc d'extension de 0xE84, 20 blocs ; conversion par
  la seule lecture de `PSO______SYS`.

## Non fait

- Aucun essai (ni Flycast, ni banc). Six décisions pour l'utilisateur (doc 410 §6).
