# 368 — Placements hors ligne de l'épisode 1 du GC (phase 283)

_2026-12-22. Décision de l'utilisateur (par la coordination) : avec `--equilibrage gc`, reprendre les placements hors
ligne d'origine de l'épisode 1 (doc 380 §5). Spec : `specs/283-placements-hors-ligne/`. Outil : `tools/dc/set283.py`,
branché dans `tools/dc/zone249.py`. Test : `tests/test_set283.py`. Brouillon : `../scratch/p283/`._

## En bref

| Question | Réponse |
|---|---|
| Fichiers changés par l'Enhancement Pack | 13 : 12 fichiers d'ennemis `*_OFFE.DAT` (Forêt 1 et 2, Grottes 1 et 2) et `MAP_FOREST02_03_OFF.EVT` |
| Source | GC (`gsl_set_enemy.gsl`, `gsl_set_event.gsl`) ; **identiques octet pour octet à la Ver.2 d'origine** |
| Par difficulté ? | non : un seul jeu de fichiers hors ligne pour les 4 difficultés ; branché sur `equilibrage.gc_any()` |
| En ep | rien ne change |
| Ennemis (entrées) | Forêt 1 192 → 101, Forêt 2 274 → 170, Grottes 1 479 → 227, Grottes 2 338 → 177 |
| Banc, Forêt 1, Ultimate, vague 1 de la salle 4 | **2 Booma**, comme sur GC (EP : 4) |

## 1. Comparaison des trois disques

Fichiers `/PSO/SET/*_OFF*` de l'Enhancement Pack (EP), de la Ver.2 d'origine (V2, `IVES_PSOV2_US_R2.cdi`) et du GC.

- Les deux disques DC diffèrent sur 13 fichiers de `SET/` sur 233, tous hors ligne.
- Sur ces 13 fichiers, V2 = GC (même sha1).
- Les 17 autres fichiers hors ligne : EP = V2 = GC. Grottes 3, Mines et Ruines ne changent pas.
- `MAP_BOSS04_OFFO.DAT` (objets de Dark Falz) : différent sur GC, identique sur EP et V2. Hors sujet (objets), gardé.

| Fichier | EP (octets) | GC = V2 | sha1 GC (12) |
|---|---:|---:|---|
| MAP_FOREST01_00_OFFE.DAT | 4 824 | 2 304 | 4f51488d0ff2 |
| MAP_FOREST01_02_OFFE.DAT | 4 248 | 2 592 | 865f3089c450 |
| MAP_FOREST01_04_OFFE.DAT | 4 752 | 2 376 | 4ea22283395d |
| MAP_FOREST02_00_OFFE.DAT | 6 768 | 4 464 | 2c8f647efe33 |
| MAP_FOREST02_03_OFFE.DAT | 6 192 | 3 816 | ec9681afc7c0 |
| MAP_FOREST02_04_OFFE.DAT | 6 768 | 3 960 | 5b211990d781 |
| MAP_FOREST02_03_OFF.EVT | 768 | 768 | 0bc892fcb0c2 |
| MAP_CAVE01_00_00_OFFE.DAT | 11 520 | 5 616 | 0c2637e737f9 |
| MAP_CAVE01_01_00_OFFE.DAT | 10 944 | 4 968 | d3bfb76e7282 |
| MAP_CAVE01_02_00_OFFE.DAT | 12 024 | 5 760 | b1c5c76323d4 |
| MAP_CAVE02_00_00_OFFE.DAT | 8 280 | 4 248 | 35beb01ee06a |
| MAP_CAVE02_01_00_OFFE.DAT | 7 704 | 4 248 | 3137c9198514 |
| MAP_CAVE02_02_00_OFFE.DAT | 8 352 | 4 248 | 6d3ac14b9b56 |

Avec les Grottes 3 (241 entrées, identiques), on retrouve les chiffres du doc 380 §5 : EP 1 524, GC 916.

Le fichier d'événements de la Forêt 2 `_03` est repris avec ses ennemis : ses vagues désignent les ennemis du
fichier `_OFFE` de même carte. Les objets (`_OFFO`) sont les mêmes sur les trois disques.

## 2. Construction

- `set283.configure(gc_dir, zone154)`, appelé dans `zone249.configure` sous `if gc:`, après la phase 281.
- En gc : ajoute les 13 fichiers à `zone154.PATCH_FILES` (fichiers remplacés sur le disque). Refus si la chaîne
  remplace déjà l'un d'eux, ou si le fichier du disque est déjà celui du GC.
- Le journal écrit les comptes : `phase 283 : placements hors ligne du GC, 13 fichiers ; ennemis CAVE01 479 -> 227, …`.
- **Extension : 0 octet. Mots du jeu : aucun.** Seuls des fichiers du disque changent.
- Image `zone249 --equilibrage gc` (`../scratch/p283/gdi/`) : contrôle OK.

## 3. Banc

`tests/jeu/banc_gc_dc.py foret1-u --episode 1 --etage 1 --variante 0,2 --position 530,14,-336 --difficulte 3`, côté DC
seul (écran :157), image gc ; référence GC de la phase 261 (2 monstres à chaque essai).

| Essai | set283 | set283b |
|---|---|---|
| 0 | 2 monstres | 2 monstres |
| 1 | 0 | 2 monstres |
| 2 | — | 0 |

- Chaque essai rempli : 2 Booma (Bartle), fiche GC (1 556 PV). Photo : `set283-combat-0.png`.
- Un essai vide de temps en temps : déjà vu à la phase 261 sur l'image gc sans la 283 (`foret1-u-dcgc.log`, essai 2).
  Raté du banc, pas des placements ; cause non cherchée.
- set283b, essai 1 : l'un des deux monstres a 1 700 PV (Gobooma probable) ; même cas à la phase 261 (dcgc). Cause non
  cherchée.

## 4. Pas vu

- Forêt 2 et Grottes au banc (comptes seulement, par fichier).
- En ligne : fichiers `_ON` non touchés (doc 380 : écart hors ligne seulement).
