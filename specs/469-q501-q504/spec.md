# 469 — q504 et q501 servies

Demande : q504 avec les 4 PNJ de la ville (`NPCS_457`) et le PNJ 0x33 aux Fonds marins (`zone199`), outil seul. q501 : vérifier
qu'Olga Flow est créé sur un étage de quête désigné, puis renuméroter l'étage ; si le jeu doit changer, s'arrêter et chiffrer.

- [x] q504 : 4 PNJ dans `NPCS_457`, `zone199.QUEST_LIVE` (vide pour l'image, 0x33 pour les quêtes servies).
- [x] q501 : l'étage 0xF du GC est le Gol Dragon, pas Olga Flow (doc 613 corrigé). Arènes allumées par la variante, pas l'étage :
  outil seul (`quest446.FLOOR15`, `BOSS_AFTER["q501"]`).
- [x] Les 44 quêtes déjà servies identiques à l'octet.
- [x] q501 et q504 réussies à un joueur ; mémoire et TA de la règle des quêtes.
- [x] Fichiers installés dans `scratch/p458/ns`, sauvegarde `scratch/p458/ns-bak-469`.

Résultat : `docs/dc/616-q501-q504.md`.
