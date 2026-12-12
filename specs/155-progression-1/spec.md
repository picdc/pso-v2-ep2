# Phase 155 — Progression partagée entre multijoueur et solo (I6)

Demande de l'utilisateur (2026-12-12) : « regarde comment faire en sorte que ce qui est débloqué en multijoueur
(quêtes et accès aux zones supérieures, donc les flags de quête je suppose) s'applique également au solo. »

## Critères

- Lecture du code DC (décompilation) : où sont rangés les drapeaux de quête et d'accès aux zones (fiche du
  personnage, champs par mode, par difficulté), comment le solo et le multijoueur (en ligne, et multijoueur hors
  ligne s'il existe) les lisent et les écrivent, ce que le serveur envoie et ce qui est sauvegardé.
- Cause exacte de la séparation (stockage distinct, test du mode, données serveur non sauvegardées…).
- Solutions comparées (fusion au chargement, lecture commune, recopie à la sauvegarde) ; risques (fiche
  refusée par un serveur, triche détectée, sauvegarde VMU) ; recommandation.
- Si la solution est sûre : extension qui l'applique, essai `qemu-sh4` du pur, GDI hors dépôt, procédure d'essai.
- Doc `docs/dc/257-progression-1.md` ; README, journal, plan (ligne I6).
