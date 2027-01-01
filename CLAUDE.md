# Consignes pour l'agent — pso-v2-ep2

Porter du contenu de PSO Ep1&2 GameCube (GPOP8P) vers PSO Ver.2 Dreamcast. Lis d'abord
`README.md` (présentation, en anglais), `docs/README-technique.md` (commandes, fichiers à fournir), puis `docs/00-plan.md` (chantiers, ordre, état).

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
- Ne modifie `decomp/` (pso-v2-decomp) que pour de la décompilation, avec ses propres règles (`decomp/CLAUDE.md`).
- Dumps RAM : seul `pso-ram.bin` a un code vierge (les autres viennent d'un serveur avec patchs).

## Outils

- `tools/rvz_extract.py` : RVZ → GCM (bourrage mis à zéro).
- `tools/gcm_extract.py` : GCM → `sys/`, `files/`, `files.tsv`.
- `tools/convert/` : convertisseurs GC → DC (docs 07 à 10).
- **Côté DC, `tools/dc/`** (déplacés de pso-v2-decomp le 2026-12-12 ; docs dans `docs/dc/`, numéros d'origine) :
  `make_patch.py` et `cdi_patch.py` (phase 140, docs/dc/244), `extension.py` + `ext_stub.s` et `cdi_iso.py`
  (phase 142, docs/dc/247 ; place sur le CD-R : docs/dc/252-place-cdr.md), `zone144.py` (144), `enemy145.py` (145),
  `weapon146.py` (146), `relocate.py` et `zone148.py` (148), `gdi_build.py` (149, sortie GDI de référence).
  Manifestes d'extension : `ext/`. Les outils lisent pso-v2-decomp par le lien `decomp/` (preuves, `symbols/`,
  `build/disc/`, `build/relink/` : lancer `decomp/tools/relink.sh` d'abord). Commandes depuis la racine de ce dépôt.

## Périmètre (décision de l'utilisateur, 2026-12-12)

- pso-v2-decomp est dédié à la décompilation. Toute modification du jeu (extension, patchs, contenu importé,
  images CDI/GDI) se fait ici. Une phase de ce chantier se numérote à la suite (150, 151…) ; sa spec va dans
  `specs/`, son doc dans `docs/dc/`, son journal dans `docs/journal.md`.
- Ce qu'on apprend sur le jeu d'origine (adresses, structures) peut être reversé à decomp (`docs/arch/`,
  `symbols/`) dans le cadre de ses règles.
