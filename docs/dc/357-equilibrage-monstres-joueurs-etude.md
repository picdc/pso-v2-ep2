# 357 — Équilibrage de l'Ultimate d'Ep1&2 : monstres et joueurs, étude (phase 241)

_2026-12-21. Étude seule : ni code ni patch. Domaine Lieux du doc 21 §5. Objets : doc 376._

Scripts d'étude (comptes seulement, hors dépôt) : `../scratch/p241/bp.py`, `trois.py`, `ex.py` (monstres), `ply_gc.py`
(lecture GC dans Dolphin), `ply_cmp.py`, `exp.py` (joueurs). Trois jeux, comme au doc 376 :
- **v2** : Ver.2 d'origine, image `IVES_PSOV2_US_R2` (fichiers du CD) ;
- **EP** : Enhancement Pack, image `IVES_PSOV2_US_R2_EP` (celle qu'on construit) ;
- **GC** : `disc/extract/files` (GPOP8P).

## 1. Les sources

| Table | GC | DC | Format |
|---|---|---|---|
| Monstres Ep1, hors ligne | `BattleParamEntry.dat` | `/PSO/BATTLEPARAMENTRY.DAT` | même disposition, petit-boutiste des deux côtés : 0xF600 octets, 4 tables × 4 difficultés × 0x60 lignes (stats 0x24 en 0, attaque 0x30 en 0x3600, résistances 0x20 en 0x7E00, mouvement 0x30 en 0xAE00) ; lu par `battle_param_load` 8C179A10 |
| Monstres Ep1, en ligne | `BattleParamEntry_on.dat` | `/PSO/BATTLEPARAMENTRY_ON.DAT` | idem ; `is_online_game` 8C05BE44 choisit |
| Monstres Ep2 | `BattleParamEntry_lab.dat`, `_lab_on.dat` | aucun : copié du GC (`ZONE175_BP.DAT`, tables `ext145_bp_*`, `gc_bp154*`, `gc_data19x`) | même disposition |
| Gains par niveau, EXP | `PlyLevelTbl.cpt` (chiffré, 0x7100 octets) ; en mémoire : pointeur 805D2050 (801D9784), 12 classes × 200 × 12 octets | exécutable, `player_level_deltas` 8C32A148, 9 classes × 200 × 12 (`<8B I`) | même entrée (7 gains, TP, EXP cumulée) ; GC gros-boutiste |
| Table d'attaque par classe | DOL, 80447408 + classe × 0x30 | 8C2937F0, 9 × 0x30 | même champ (min, max, ATA × 10) |
| Stats de base | à relever (ni dans PlyLevelTbl ni dans le DOL sous la forme DC) | 8C293650, 9 × 0xE | — |

## 2. Monstres de l'épisode 1 : trois jeux

Lignes différentes sur 0x60 (stats, attaque ou résistances), et rapport médian des lignes qui bougent (nombre de lignes :
rapport). Hors ligne d'abord.

| Hors ligne | EP / v2 | GC / v2 | GC / EP |
|---|---|---|---|
| Normal | 0 | 49 lignes ; PV 6 : 0,77 ; DFP 12 : 0,85 ; EVP 12 : 0,89 | comme GC / v2 |
| Hard | 0 | 51 ; PV 41 : 0,99 ; DFP 38 : 1,07 ; EVP 41 : 1,06 | comme GC / v2 |
| Very Hard | 0 | 54 ; ATP 37 : 0,95 ; DFP 42 : 1,05 ; EVP 41 : 1,18 ; PV 10 : 0,91 | comme GC / v2 |
| **Ultimate** | **58** ; PV 55 : **1,85** ; DFP 57 : 1,68 ; ATP 49 : 1,53 ; ATA 43 : 1,11 ; EXP 51 : 1,07 | 61 ; ATP 48 : 0,85 ; DFP 58 : **0,42** ; EVP 57 : 0,56 ; PV 14 : 0,87 | 61 ; PV 57 : **0,54** ; ATP 52 : 0,54 ; DFP 58 : **0,22** ; EVP 57 : 0,56 ; ATA 43 : 0,90 ; EXP 51 : 0,93 |

| En ligne | EP / v2 | GC / v2 | GC / EP |
|---|---|---|---|
| Normal à Very Hard | 0 | 54 à 55 ; PV 1,25 / 0,97 / 1,00 ; EVP 1,06 / 1,69 / 2,23 ; DFP 1,25 / 1,40 / 1,32 | comme GC / v2 |
| **Ultimate** | 58 ; PV 57 : 2,00 ; ATP 50 : 1,37 ; DFP 57 : 1,40 | 61 ; PV 55 : 1,37 ; DFP 58 : 0,47 ; EVP 56 : 0,72 | 61 ; PV 0,70 ; ATP 0,64 ; DFP 0,28 ; EVP 0,72 |

**Constat** : l'EP ne change que l'Ultimate, et le monte fort. Le GC part du v2 et le retouche partout, un peu en N à VH,
beaucoup en Ultimate (défense et esquive). Doc 20 §7 vérifié : ses rapports sont ceux de GC / EP.

Exemples, Ultimate hors ligne (PV, ATP, DFP, EVP, ATA ; EXP) :

| Ligne | v2 | EP | GC |
|---|---|---|---|
| 0x49 | 1900, 1700, 970, 750, 235 | 4550, 3100, 2520, 750, 305 ; 300 | 1900, 1450, 525, 321, 235 ; 280 |
| 0x13 | 1900, 2050, 1800, 1000, 275 | 3500, 3000, 2700, 1000, 295 ; 340 | 1900, 2000, 574, 562, 275 ; 320 |
| 0x12 (boss) | 11000, 1700, 800, 806, 266 | 20000, 3300, 2400, 806, 266 ; 14000 | 9500, 1500, 451, 262, 266 ; 12100 |

Autres tables :
- **Attaque** (min/max ATP et ATA des coups) : identique dans les quatre fichiers, toutes difficultés.
- **Résistances** : le GC les monte en Ultimate (EFR +24, EIC +28, ETH +24, ELT +36 en moyenne sur 40 à 50 lignes ;
  EDK −47 sur 34 lignes hors ligne). Petits écarts en N à VH.
- **Mouvement** : 2, 4, 9, 22 lignes différentes hors ligne (N à U) ; 4, 5, 4, 12 en ligne.
- LCK : identique (une ligne en ligne).

## 3. Monstres de l'épisode 2 déjà portés

Ils prennent déjà les fiches du GC, hors ligne (`BattleParamEntry_lab.dat`), les quatre difficultés :
- zones de l'épisode II (Temple, Vaisseau, Jungle, Montagne, Fonds marins, Tour) : `ZONE175_BP.DAT` à l'entrée, `battle_param_load`
  à la sortie (doc 291) ;
- classes portées : tables générées `gc_bp154a/b.cpp`, `gc_data193a/b.cpp`, `ext145_bp_*` (fonds marins, phase 234).

`_lab_on.dat` n'est jamais lu. En ligne, l'Ep2 garde les fiches hors ligne (GC : hors ligne / en ligne ≈ 0,74 PV, 0,85 ATP).

**Conséquence** : aujourd'hui, en Ultimate, l'Ep1 est celui de l'EP et l'Ep2 celui du GC. Exemple : Dolmdarl (0x4F)
2250 PV, DFP 720 ; un monstre Ep1 de rang voisin, 0x53 : 4025 PV, DFP 2750. Avec les armes de l'EP, l'Ep2 est donc déjà
plus facile que l'Ep1 en Ultimate. Ce n'est pas l'effet d'un bogue ; il n'y a pas de fiche EP de l'Ep2.

## 4. Tables des joueurs

Les gains et l'EXP du disque EP sont ceux du v2 (doc 20, `level-table-v1-v2.json`). GC lu en mémoire (Dolphin, au Labo).

**Gains par niveau** (somme des 199 gains : ATP, MST, EVP, PV, DFP, ATA) :

| Classe | Lignes de gains différentes | DC | GC |
|---|---|---|---|
| HUmar | 169 | 877, 565, 540, 491, 405, 799 | 898, 565, **637**, 491, 405, **1068** |
| HUnewearl | 198 | 877, 565, 540, 491, 405, 799 | 795, **845**, 606, 436, 516, 844 |
| HUcast | 103 | 1049, 0, 647, 660, 483, 945 | 1101, 0, 550, 660, 483, 942 |
| RAmar | 198 | 720, 485, 578, 607, 346, 1160 | 783, 485, 603, 607, 346, **1503** |
| RAcast | 105 | 778, 0, 595, 845, 487, 1239 | 829, 0, 595, 845, 487, 1239 |
| RAcaseal | 133 | 739, 0, 661, 806, 467, 1305 | 750, 0, 682, 806, 539, 1307 |
| FOmarl | 180 | 705, 759, 478, 622, 341, 791 | 705, 881, 478, 659, 341, 814 |
| FOnewm | 163 | 597, 874, 481, 597, 401, 668 | 597, 1038, 481, 632, 401, 668 |
| FOnewearl | 194 | 470, 1031, 520, 574, 321, 730 | 470, 1142, 682, 574, 321, 726 |

Sur DC, HUnewearl a les gains du HUmar ; le GC lui donne les siens. Les classes GC 9 à 11 (HUcaseal, FOmar, RAmarl)
n'existent pas sur DC : hors de cette tâche (doc 20 : grand chantier).

**EXP** (cumulée, même courbe pour toutes les classes des deux côtés) :

| Niveau | 21 | 51 | 101 | 151 | 200 |
|---|---|---|---|---|---|
| DC | 24 000 | 313 000 | 2 303 625 | 23 930 850 | 96 349 180 |
| GC | 23 644 | 338 779 | 2 411 903 | 16 291 604 | 83 227 800 |

GC / DC : de 1,08 (niveau 51) à 0,67 (niveau 179). Au-delà de 110 environ, le GC demande moins.

**Table d'attaque par classe** (min, max, ATA × 10) : 6 classes sur 9 diffèrent.

| | HUmar | HUnewearl | HUcast | RAmar | RAcast | RAcaseal | Forces |
|---|---|---|---|---|---|---|---|
| DC | 5, 10, 620 | 5, 10, 600 | 5, 10, 640 | 1, 1, 660 | 1, 3, 680 | 1, 3, 680 | identiques |
| GC | 5, 10, 650 | 5, 10, 610 | 5, 10, 610 | 1, 5, 760 | 1, 5, 710 | 1, 5, 730 | |

## 5. Ce qui se transpose tel quel, et ce qui ne passe pas

| Quoi | Tel quel ? | Remarque |
|---|---|---|
| BattleParam Ep1, hors ligne et en ligne | oui : même format, même taille, mêmes lignes | par difficulté : les quatre tranches d'une difficulté se recopient seules (option `gc:LISTE`) |
| BattleParam Ep2 | déjà GC | rien à faire ; avec `ep`, l'Ep2 reste GC (pas de fiche EP à inventer) |
| Gains par niveau, 9 classes | oui (même entrée) | les personnages existants gardent leurs stats ; seuls les niveaux suivants changent |
| Courbe d'EXP | oui, mais **pas sans effet sur les sauvegardes** | un personnage DC de niveau 150 (23,1 M) dépasse le seuil GC du niveau 161 : à la prochaine EXP, il gagne 11 niveaux d'un coup. Au niveau 200, rien (plafond). Sous 110, le GC demande un peu plus : rien ne bouge. |
| Table d'attaque | oui (9 × 0x30) | — |
| Stats de base | à relever | ne touchent que les nouveaux personnages |
| Classes GC 9 à 11 | non | hors tâche |

**Décisions de l'utilisateur (2026-12-21, relayées par la coordination)** :
1. L'équilibrage GC vaut pour les quatre difficultés : la forme visée est `--equilibrage gc`. `gc:LISTE` reste possible,
   mais ce n'est pas la cible.
2. La courbe d'EXP du GC est portée avec les gains (phase 244, juste après la 243). Un personnage existant gagne donc une
   fois des niveaux (§4).

## 6. Coût

| Partie | Disque | Mémoire | Outil | Tests |
|---|---|---|---|---|
| BattleParam Ep1 (2 fichiers) | aucun : deux fichiers de 0xF600 remplacés à leur place | aucun | recopie des tranches par difficulté (`gc(difficulte)`) : petit | tranche par tranche contre le GC ; tranches EP gardées pour les difficultés hors liste |
| Gains et EXP (21 600 octets) | — | voir colonne suivante | deux façons : (a) données de l'exécutable réécrites sur le disque (aucune mémoire ; l'outil de construction doit admettre un exécutable changé hors des branchements) ; (b) copie au démarrage depuis le paquet (+21,6 Ko de paquet résident, que la phase 234 vient de libérer) | ligne par ligne contre la lecture GC ; essai : un niveau gagné avec les gains GC |
| Table d'attaque (432 octets) | — | 108 mots posés par le talon, ou (a) | petit | les 9 entrées |
| Lecture GC de PlyLevelTbl | — | — | déchiffrer `PlyLevelTbl.cpt` à la construction (format PRC du GC, à écrire d'après les faits connus) ; sinon lecture en mémoire, non reproductible par l'outil | contre la lecture Dolphin de cette étude |

Taille : BattleParam P (pas de code) ; joueurs M, surtout à cause du déchiffrement et du choix (a)/(b).
Ordre retenu : BattleParam Ep1 (phase 242), table d'attaque et gains (243), courbe d'EXP (244).

Lecture de `PlyLevelTbl.cpt` vérifiée (brouillon `../scratch/p241/prc.py`) : en-tête gros-boutiste (taille 0x7100, graine),
flux chiffré par le chiffre PSO v2 (mots gros-boutistes, dernier mot partiel compris), puis PRS. Les 28 928 octets
contiennent les gains lus dans Dolphin.

## 7. Liens avec Objets et la coordination

- Une seule option (`--equilibrage`, phase 257 d'Objets) : BattleParam la lit par difficulté ; PlyLevelTbl et la table
  d'attaque avec `gc_any()`.
- L'Ultimate GC baisse les monstres de moitié (PV) et la défense au quart, et le butin rare de moitié (doc 376 §2) ;
  les armes GC baissent aussi. Les deux ensemble, ou aucun : sinon l'Ultimate devient trop facile (armes EP, monstres GC)
  ou trop dur (armes GC, monstres EP).
- Banc de la coordination (doc 380) : comparer en Ultimate un même personnage contre une même fiche, avec les deux options.

## 8. Préparation des phases 243 et 244 (mesures)

Outil `tools/dc/ply243.py` (sans option). Il lit `PlyLevelTbl.cpt` et `PsoV3.dol` du GC ; les tables lues sont égales à
la lecture Dolphin. Elles s'écrivent dans l'exécutable du disque par la clé de manifeste `exe_data` de
`tools/dc/extension.py` : aucune mémoire, aucun branchement, paquet inchangé.

| Table | Adresse | Octets | Changés |
|---|---|---|---|
| Gains et EXP (243 + 244) | 8C32A148..8C32F5A8 | 21 600 | 8 156 |
| Gains seuls (243) | idem | 21 600 | 3 161 |
| Table d'attaque (243) | 8C2937F0..8C2939A0 | 432 | 9 |

`exe_data` refuse d'écrire si les octets en place n'ont pas la somme attendue, ou si un mot de branchement tombe dedans.
Tests : `tests/test_ply243.py` (4).

