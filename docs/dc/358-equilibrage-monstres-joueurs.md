# 358 — Phases 242 à 244 : équilibrage GC des monstres et des joueurs

_2026-12-21. Étude : doc 357. Option : phase 257 d'Objets (`--equilibrage ep|gc|gc:LISTE`, `tools/dc/equilibrage.py`).
Spec : `specs/242-equilibrage-monstres-joueurs/`._

Décisions de l'utilisateur (doc 357 §5) : les quatre difficultés (`--equilibrage gc`) ; la courbe d'EXP du GC vient avec les gains.

## Ce qui change en gc

| Phase | Quoi | Où | Selon |
|---|---|---|---|
| 242 | Fiches des monstres de l'épisode 1 (stats, attaque, résistances, mouvement) | `PSO/BATTLEPARAMENTRY.DAT` et `_ON.DAT`, remplacés à leur place (0xF600 octets) : 1 707 et 1 988 octets changés | `equilibrage.gc(d)`, tranche par tranche |
| 243 | Gains par niveau, 9 classes | exécutable du disque, 8C32A148..8C32F5A8 | `equilibrage.gc_any()` |
| 243 | Table d'attaque par classe | exécutable du disque, 8C2937F0..8C2939A0 (9 octets changés) | `gc_any()` |
| 244 | Courbe d'EXP | même table que les gains (EXP cumulée de chaque entrée) : 8 156 octets changés en tout | `gc_any()` |

**Épisode II** : rien ne change. Il lit déjà les fiches GC hors ligne (`_lab`, doc 357 §3). En ep, il les garde aussi,
faute de fiche EP de l'épisode II (accord de la coordination).

## Outils

- `tools/dc/bp242.py` : tranches de BattleParam ; contrôle tranche par tranche.
- `tools/dc/ply243.py` : lit `PlyLevelTbl.cpt` (chiffre PSO v2 en mots gros-boutistes, puis PRS ; pied : racine en −0x10)
  et `PsoV3.dol` (80447408) ; rend les tables au format DC.
- `tools/dc/equi242.py` : branche les deux sur l'option. Appelé par `tools/dc/image260.py` après la chaîne de la 219
  (donc après `equilibrage.configure`). En ep, il n'ajoute rien.
- `tools/dc/extension.py`, clé de manifeste `exe_data` (petit ajout) : données écrites dans l'exécutable du disque à la
  construction. Aucune mémoire, aucun mot posé par le talon ; refus si les octets en place n'ont pas la somme attendue
  ou si un branchement tombe dedans. Le contrôle de l'exécutable admet ces plages.

Paquet de l'extension : inchangé. Mots posés : inchangés.

## Images (2026-12-21)

`image260.py build … --equilibrage ep|gc` (brouillon `../scratch/p242/`).
- **ep** : piste 3 `d19a9e4d…`, identique à l'image 260 d'avant, à l'octet près.
- **gc** : piste 3 `9d456226…` ; contrôle OK ; exécutable = relink A + 8 363 octets, tous dans les plages admises.

## Essai dans Flycast (2026-12-21, `../scratch/p242/essai.py`)

Même sauvegarde (HUmar de niveau 200), Forêt 1 en Ultimate, hors ligne.

| | ep | gc |
|---|---|---|
| Fiche 0x49 chargée (`battle_params`) : PV, ATP, DFP, EVP | 4550, 3100, 2520, 750 | **1900, 1450, 525, 321** |
| Fiche 0x13 : PV, DFP | 3500, 2700 | 1900, 574 |
| Personnage « existant » : EXP 23 112 215 (seuil DC du niveau 150), puis niveau 150 | reste niveau 150 | **niveau 161**, stats +44 ATP, +22 MST, +37 EVP, +22 PV, +23 DFP, +44 ATA |

Les stats gagnées sont exactement les gains GC du HUmar des niveaux 151 à 161. C'est l'effet annoncé au doc 357 §4 : un
personnage du DC au-delà de 110 environ gagne une fois des niveaux.

Pas encore vu : un combat en Ultimate avec les armes GC (banc de la coordination, doc 380).

## Tests

- `tests/test_bp242.py` (3), `tests/test_ply243.py` (4) : préparation.
- `tests/test_equi242.py` (3) : ep n'ajoute rien ; gc ajoute les fichiers et le manifeste `exe_data` ; gc:U.
