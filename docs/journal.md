# Journal — pso-v2-ep2

## 2026-12-12 — Mise en place, phases 141–149 (côté DC dans pso-v2-decomp)

- Dépôt créé, disque GC extrait, export Ghidra GC, appariement GC ↔ DC, convertisseurs F1 à F8 (voir
  `docs/00-plan.md` et `git log`).
- Côté DC, les phases 140 et 142 à 149 ont été faites dans pso-v2-decomp (son `docs/journal.md`).

## 2026-12-12 — Déplacement du côté DC dans ce dépôt (phase 150)

Demande de l'utilisateur : « J'aimerais que toute la partie import de l'épisode 2 soit dans un autre dépôt
[...] Decomp reste dédié à la décompilation du jeu. »
- Copiés de pso-v2-decomp (commit `d09f6d5f`) : `tools/dc/` (10 outils + `ext_stub.s`), `ext/`,
  `analysis/zone-floor-index.csv`, `docs/dc/` (244, 245, 247–251, 253, 254, et `252-place-cdr.md` tiré de
  la doc 252), `specs/` des phases 140 et 142–149. Restent dans decomp : relink A et table des pointeurs.
- Chemins : chaque outil distingue `ROOT` (pso-v2-decomp, par le lien `decomp/` : preuves, `symbols/`,
  `build/`) et `EP2`/`HERE` (ce dépôt : `ext/`, outils voisins, `analysis/`). Docs : chemins réécrits.
- Contrôle (`../scratch/p150/verify.sh`) : voir ci-dessous.
  Deux passes (avant et après la réécriture des textes d'aide des outils), même résultat :
  zone144 `61f58180…`, enemy145 `4eb2cd8f…`, weapon146 `5c62518f…`, space147 `8e46096c…`, zones148 `20496674…`,
  GDI de base `b7a56546…`, GDI de démonstration `0a84b6ea…` (piste 3), paquet demo142 `9737a99b…` : **identiques**.
  `relocate.py inventory --check` identique (seul l'en-tête du CSV a changé de chemin). Relink A `cf11fa9e…` identique.
