# Feature Specification: Phase 140 — image jouable

**Feature Branch**: `139-image-1`

**Created**: 2026-12-12

**Status**: Close (agent principal seul, sans sous-agents)

**Input**: question de l'utilisateur : « Est-ce qu'on serait capable de recompiler le binaire et en refaire un
CDI / GDI pour jouer sur une Dreamcast ou un émulateur ? » ; accord pour la phase « image jouable ».

## User Stories

1. **US1 (P1)** : réécrire l'exécutable dans le CDI de l'Enhancement Pack (XOR, secteurs Mode 2 de 2 336 octets,
   EDC/ECC recalculés) ; aller-retour à vide identique à l'octet.
2. **US2 (P1)** : patch de code recompilé depuis une preuve, lié hors de place, accroché par un détour d'entrée ;
   CDI d'essai.
3. **US3 (P2)** : essai dans Flycast puis sur console (par l'utilisateur).

## Success Criteria

- **SC-001** : `--check` : EDC/ECC recalculés identiques sur tous les secteurs du fichier ; `--identity` : CDI
  identique (sha1).
- **SC-002** : CDI d'essai produit ; seuls les secteurs touchés changent ; relecture du patch au désassembleur.
- **SC-003** : rien de propriétaire dans le dépôt (images dans `pso/scratch/p140/`).
