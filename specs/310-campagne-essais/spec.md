# Phase 310 — Campagne d'essais automatiques dans Flycast

Demande de la coordination (2026-12-22) : faire sous Flycast les essais « pas vus » de `docs/TODO-essais.md` qu'on peut
faire sans console. Observer et noter ; ne pas changer le jeu. Doc : `docs/dc/430-campagne-essais.md`.

## Priorités

1. Règles GC du bloc 250 (doc 370) : 0 à 4 (Lieux, doc 356) et 16 à 27 (Objets, docs 371 à 375, 400 à 403). Effet avec
   l'octet à 1, puis l'octet `8C2B7D40 + N` écrit à 0 à chaud (Ver.2).
2. Quêtes du Labo 5-4, 6-2, 6-4 après la phase 285 (doc 396) : les registres posés à 1 ouvrent-ils leurs étapes ?
3. Équilibrage GC (docs 378, 379, 391 à 393) : MST d'une arme, niveaux de technique, bonus de technique, Tempest.
4. Le reste de `TODO-essais`, sans console ni réseau.

## Cadre

- Worktree `pso-v2-ep2-310`, branche `phase310`, sur master 230f33c.
- Images : `zone249.py build` (gc par défaut ; `--equilibrage ep`), dans `../scratch/p310/gdi` et `../scratch/p310/ep/gdi`.
- Flycast sur les écrans :141 à :146, `unshare -rn`, console d'essai inventée ; au plus 4 cœurs.
- Un défaut trouvé est noté avec sa preuve, jamais corrigé ici.

## Fait

- `tests/jeu/appel_local.py` : appel d'une fonction du jeu hors ligne (talon SH-4 sur le slot 1 de la vtable du joueur).
- `tests/jeu/campagne.py` : fiche du personnage en mémoire (classe, niveau, objets, techniques), étage, octet de règle.
- `tests/test_appel_local.py` : 7 tests sans émulateur.
- Essais : voir doc 430. Coches dans `docs/TODO-essais.md` (« vu dans Flycast, phase 310 »).
