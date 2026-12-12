# Phase 144 — Temple et Vaisseau en aventure (Z1)

Demande de l'utilisateur (2026-12-12) : avancer sur le plan de `../pso-v2-ep2/docs/00-plan.md`.
Étape Z1 : les cartes de combat VERSUS1 (Vaisseau) et VERSUS2 (Temple, « Palace ») du DC, jouables en
aventure avec des ennemis de l'Episode I, comme les zones VR Temple et VR Spaceship de l'Ep1&2.

## Critères

- État des lieux : ce que le DC sait déjà faire sur ces cartes hors mode combat (quêtes de l'EP,
  `quest_floor_maps`, placements, boucles limitées aux zones 0..15, tables de création par zone).
- Ce que fait la GC pour ses zones VR (placements `e.dat`/`o.dat` du disque GC, identiques au format
  DC ; types d'ennemis utilisés), pour s'en inspirer.
- Une quête hors ligne (ou une entrée de menu) qui mène le joueur au Temple et au Vaisseau avec des
  ennemis de l'Episode I placés ; patchs du jeu par l'extension (`tools/extension.py`) si besoin.
- Aucune donnée de disque versionnée : les fichiers de quête produits sont générés par un outil et
  restent hors dépôt ; CDI hors dépôt ; procédure d'essai.
- Doc `docs/249-zones-vr-1.md` ; README, journal, CLAUDE.md.
