# Phase 156 — Progression partagée en patch SH-4 (newserv et exécutable)

Demande de l'utilisateur (2026-12-13) : « Est-ce qu'on serait capables d'en faire un patch sh4 ? » puis « Oui »
aux deux formes proposées.

## Critères

- **Patch client newserv** : fichier `.s` à notre format (directives et faits de newserv, aucun code recopié),
  versions DC v2 couvertes (au moins celle de l'EP US ; les autres si les adresses se déduisent sûrement), même
  effet que `ext/progress155/` (docs/dc/257). Emplacement du code justifié (libre sur un disque non moddé, sans
  recouvrement avec les patchs DC de newserv). Assemblé et relu (octets identiques au code de la phase 155,
  relocalisé). Mode d'emploi pour le serveur de l'utilisateur.
- **Patch de l'exécutable** sans extension : code en zone libre, un mot de table changé ; GDI hors dépôt ;
  contrôle des octets changés (seuls ceux attendus).
- `qemu-sh4` du pur (cas de la phase 155) sur les deux formes ; procédure d'essai.
- Doc `docs/dc/258-patch-progression.md` ; README, journal, plan (I6).
