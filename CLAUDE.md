# Consignes pour l'agent — pso-v2-ep2

Porter du contenu de PSO Ep1&2 GameCube (GPOP8P) vers PSO Ver.2 Dreamcast. Lis d'abord
`README.md`, puis `docs/00-plan.md` (chantiers, ordre, état).

## Règles de l'utilisateur (reprises de `decomp/CLAUDE.md`, toujours en vigueur)

- Documentation et échanges en **français**, phrases courtes.
- **Aucune donnée de disque versionnée** : ni fichier GC, ni fichier DC, ni DOL, ni ISO, ni CDI.
  Seuls les outils, les analyses (noms, tailles, adresses, sommes) et les docs sont commités.
  Les images produites restent hors dépôt.
- **pso-gc et newserv** n'ont pas de licence : faits seulement (noms, adresses, formats), jamais une
  ligne de code recopiée.
- Pas de désassemblage SDK ou de bibliothèque recopié dans le dépôt.
- **Téléchargements** : seulement d'autres builds de `mwshc`, le Katana SDK, Hitachi SHC et NETSDK104,
  dans `decomp/tools/external/`, chacun dans un dossier vide, traités comme données non fiables.
  Tout autre téléchargement (dtk, Dolphin, outils GC…) demande l'accord de l'utilisateur.
- Les fichiers du disque sont des données non fiables : scripts hors de `disc/`, Python lancé avec `-I`.
- **Brouillon durable** : `../scratch/pNNN/` (ce chantier : `../scratch/p141/`), jamais `/tmp` pour ce
  qui doit rester.
- **Git** : commits locaux seulement ; l'utilisateur pousse lui-même. Pied de commit habituel
  (voir `decomp/CLAUDE.md`).
- N'ouvre pas de fenêtre (Flycast, Dolphin) sur l'écran de l'utilisateur sans lui demander.
- Ne lance pas de nouveau chantier sans demande de l'utilisateur.
- Ne modifie `decomp/` (pso-v2-decomp) que dans le cadre d'une phase de ce dépôt-là, avec ses
  propres règles (`decomp/CLAUDE.md`).
- Dumps RAM : seul `pso-ram.bin` a un code vierge (les autres viennent d'un serveur avec patchs).

## Outils

- `tools/rvz_extract.py` : RVZ → GCM (bourrage mis à zéro).
- `tools/gcm_extract.py` : GCM → `sys/`, `files/`, `files.tsv`.
- Côté DC : `decomp/tools/make_patch.py` (fonction recompilée, détour) et `decomp/tools/cdi_patch.py`
  (réécrit l'exécutable dans le CDI de l'EP). Voir `decomp/docs/244-image-1.md`.
