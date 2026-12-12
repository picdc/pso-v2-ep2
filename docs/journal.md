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

## 2026-12-12 — Première zone de l'épisode II sur le DC (phase 152, Z4 lot 1)

- Carte : `map_jungle04_00` du GC (seule des trois cartes libres avec des placements hors ligne), convertie par F7.
  Zone **0x12** (remplace la copie du Temple de la phase 148), tampon `d.rel` 0xE0000 (estimé 819 040).
- `relocate.py` : entrées `words` avec `"&symbole"` (option ; sans elle, mêmes octets). `ext/zone152/` : init de
  zone (lumière GC 0x1A/0x4A), tables de création (Temple + 0x0002, 0x000E, Dolmolm), musique `jungle.adx`
  (mot `8C336874`), sons du Dolmolm joués directement (ids 0x30044..0x30049 de `SE_JUNGLE.MLT`).
- Placements GC : 112 objets sur 254 (boîtes, téléporteurs remplacés ; herbe, rochers, pièges, porte retirés),
  69 ennemis (Gibbon → Evil Shark/Hildebear, Merillia → Dolmolm, Gee → Grass Assassin, Stelth → Sinow Beat,
  Gibbles → Chaos Bringer), 29 événements GC gardés.
- `tools/dc/zone152.py build` : GDI `pso/scratch/p152/gdi/`, piste 3 `ab55a6e1…` ; deux constructions, mêmes sha1.
  Budget (mesuré) : tas 3,11 Mo, VRAM 2,03 Mo, RAM son 0x1F08A0 (au-dessus de toute MLT du disque : à surveiller).
- Contrôle `../scratch/p150/verify.sh` : zone144, enemy145, weapon146, space147, zones148, GDI de base et de
  démonstration **identiques**. Essai Flycast et console : l'utilisateur. Doc : `docs/dc/255-zone-ep2-1.md`.
