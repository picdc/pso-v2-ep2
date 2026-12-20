# 273 — Gi Gue sur le DC (phase 167, lot A)

_2026-12-20. Classes GC `TObjEneMe1GiGue`, `TObjEneMe1GiGueMissile` et `TObjEneMe1GiGueBarrier` (type 0xDA).
Code : `ext/enemy167a/`. Outil : `tools/dc/enemy167a.py`. Test : `tests/test_enemy167a.py`.
Brouillon : `pso/scratch/p167/a/`. Le numéro 273 est aussi celui de `273-invariants-quetes.md`._

## 1. En bref

- Réécriture C++ d'après le comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 48/48 cas sous qemu-sh4 avec une table GC factice, 48/48 sans table (repli DC). Liaison seule : OK.
- **Pas essayé** : le jeu. Ni Flycast, ni console, ni image. Dans l'essai, les fonctions du jeu sont des bouchons :
  le rendu, les vraies collisions, les particules, les sons entendus et le réseau restent à voir.
- **À régler à l'intégration** : les sons 0x30070..0x30079 se croisent avec ceux des phases 163 et 165 (§5).

## 2. Intégration

Inclure `ext/enemy167a/core.json` et le `gc_data167a.cpp` généré (il remplace `bp_dc.cpp`).

| Table | Ligne à ajouter |
|---|---|
| création | `{ 0xDA, (unsigned long)ext167a_gigue_create, 250000.0f, 0 }` |
| ressources | `{ (unsigned long)ext167a_gigue_load_assets, (unsigned long)ext167a_gigue_release_assets }` |

- Fichier disque : `/PSO/ZONE167A_GIGUE.BML`, 91 296 octets. Fait de `bm_ene_gi_gue.bml` (`gsl_jungle05.gsl`).
- Sons : dix entrées de plus dans la banque 3 de la MLT de zone (`add_sounds(m, gc)`).
- Données générées : combat (`BattleParamEntry_lab.dat`, indice 0x1A) et particules (`particleentrya23.dat`).
- Fonctions utiles de l'outil : `convert_models`, `gc_data_source`, `add_sounds`, `selftest`.
- Si le BML manque, la création rend 0 : pas de Gi Gue, pas de plantage (essayé, cas 1).

```
python3 -I tools/dc/enemy167a.py --selftest DIR
python3 -I tools/dc/enemy167a.py convert --gc-files disc/extract/files --out DIR [--sounds SE_ZONE.MLT]
python3 tests/run.py test_enemy167a
```

## 3. Comportement

**Parent DC : `TObjEnemyCustom`** (constructeur 8C0C26B8, vtable 8C271B2C, 89 slots). Le Gi Gue GC est presque un
jumeau du Nano Dragon. Celui-ci est prouvé octet pour octet sur le DC et a ce parent. Il a servi de modèle.

| Phase | Rôle |
|---:|---|
| 7 | apparition en fondu |
| 14 | arrivée par le ciel, depuis la hauteur `param3` + 150 |
| 0 | repos : ronde, puis pause ; guette un joueur |
| 1 | recherche : se tourne vers la cible |
| 3 | attente, fonction du parent DC |
| 9 | série de trois essais de tir guidé, puis 45 images d'errance |
| 10 | missile, seulement en riposte à un coup reçu barrière levée |
| 11 | techniques Zalure et Jellen sur un joueur à portée |
| 12 | crée la barrière, puis 45 images d'errance |
| 13 | vol : envol, approche, descente avec sphère de choc |
| 4 | recul, au sol ou en vol |
| 5 | mort |

- **Enchaînement** : deux séries de tirs, puis un vol à la troisième vue de la cible. Un joueur à moins de 50
  déclenche les techniques puis un vol, ou directement un vol. Après une série : repos ou barrière.
- **Tir guidé** : suit sa cible et meurt sur un joueur, sur le décor ou après 90 images. Certains
  tirs ajoutent la confusion ; la chance vient de la table de combat.
- **Cadence** : avec la durée d'attaque du disque (0), le premier des trois essais ne tire pas. Le fondu de motion
  (5 images) le rend trop court. Il part donc **deux tirs par série** (mesuré sous qemu, avec l'avance de motion du DC).
- **Missile** : part à la 40e image, en ligne droite, portée 1000. Explose sur un joueur ou un mur, zone de rayon 40.
- **Barrière** : tant qu'elle est levée, chaque coup donne « MISS » et déclenche un missile de riposte.
- **Gros coup** (plus du quart des PV) : le recul finit par une série de tirs sur l'attaquant.
- **Mort** : modèle brisé, deux explosions, expérience, objet lâché, entrée du set marquée finie.

| Paramètre | Effet |
|---|---|
| `param1` > 0 | arrive par le ciel (dès la création, comme le GC) |
| `param2` | rayon de la ronde ; porté à 50 s'il est sous 1 **et** si `param1` > 0 |
| `param3` | hauteur de départ = `param3` + 150 |
| `param4`, `param5` | chance de barrière et de techniques = valeur + 0,5 |
| `param6` | **sans effet** : le GC le remet à 0. Il n'y a pas de variante |

Valeurs du disque GC (hors ligne), avant le bonus de niveau du jeu :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV | 880 | 1560 | 1982 | 3700 |
| ATP | 389 | 787 | 1136 | 2167 |
| Expérience | 51 | 119 | 187 | 505 |
| Missile : puissance / vitesse | 399 / 5 | 720 / 6 | 1120 / 7 | 3310 / 2,5 |
| Tir : puissance / vitesse | 180 / 7 | 333 / 7 | 500 / 7 | 1250 / 10 |
| Confusion | 0,25 | 0,3 | 0,3 | 0,5 |
| Vitesse de vol | 5 | 6 | 7 | 11 |
| Niveau des techniques (valeur passée) | 3 | 7 | 10 | 13 |
| Barrière | 3 s | 3 s | 3 s | 7 s |

## 4. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| objet lâché | ligne 0x37 | ligne 0x0F (Nano Dragon) : 0x37 est hors de la table DC |
| attribut | bits 0x11 | bit 1 (natif) |
| drapeaux des sphères | 0x8001, 0x0A000002 | 0x10001, 0x14000002, ceux du Nano Dragon DC |
| particules 0x201 à 0x206 | fichier de la zone | entrées données par notre code ; sans table, genres DC voisins |
| particule 0x205 | effet 0xBFE3D | effet 0xB71F7 : le premier n'existe pas sur le DC |
| missile et barrière | pointeur vers le Gi Gue | recherche par identifiant : pas de pointeur mort |
| impact du missile | parfois deux explosions dans l'image | une seule |
| matrice du missile | une pile non rendue | `njPopMatrixEx` ajouté |
| tir au sort de cible | peut dépasser si le tirage vaut 1 | première cible |
| zone 0x23 | sons et distance de vue propres | non portés |
| modèle bas `bm_ene_gi_gue_low.bml` | présent | non porté |
| enregistrement du modèle (802D6974), test de fondu (80229DFC) | présents | non portés |

Gardé comme le GC : la secousse de caméra ne concerne que le joueur local, et la capture des nœuds du modèle (96) est
refaite à chaque image de visée, ce qui coûte du temps.

## 5. Sons

| Id DC | Id GC | Rôle | Octets |
|---|---|---|---:|
| 0x30070 | 3A345 | se pose | 2 388 |
| 0x30071 | 3A819 | vol | 6 480 |
| 0x30072 | 3AF1C | mort | 11 476 |
| 0x30073 | 3A818 | envol | 4 004 |
| 0x30074 | 3A344 | techniques | 2 872 |
| 0x30075 | 3A820 | tir | 2 224 |
| 0x30076 | 3A81D | charge du missile | 4 300 |
| 0x30077 | 3A31E | départ du missile | 2 124 |
| 0x30078 | 3A81F | explosion | 8 200 |
| 0x30079 | 3A346 | barrière | 1 480 |

- Les dix sons existent dans le jeu GC et se convertissent : 45 548 octets de RAM son à 11 025 Hz (mesuré).
- Le missile en vol joue le son GC 0x4002A600. Le DC l'a déjà : banque commune 2, entrée 0 (id 0x20000). Comparé par
  enveloppe : 0,918, contre 0,436 pour le suivant ; durée 0,97 s des deux côtés.
- **Conflit** : 0x30070..0x30074 servent à `ext/zone163/objects163.cpp` et 0x30075 à `ext/zone165/rocks165.cpp`, dans
  la même banque. Dans une image qui les contient, changer `EXT167A_SE_GIGUE` (`include/enemy167a.h`) **et** passer
  le même départ à `add_sounds(..., first=...)`. 0x76 est le premier libre.

## 6. Mémoire (mesuré ; tas et VRAM selon le modèle de docs/11)

| | Octets |
|---|---:|
| Code et données chargés, avec les données GC | 21 984 |
| dont combat et particules GC | 1 576 |
| Code chargé sans données GC (`ext.json`) | 20 416 |
| bss | 640 |
| Famille au chargement : tas du BML | 108 028 |
| Famille au chargement : VRAM | 41 024 |
| Famille : descripteurs | 0x440 + 12, plus la table des nœuds |
| RAM son | 45 548 |
| Instance | 0x474, plus 0x20 (contrôle) et 0x58 (deux sphères) |
| Tir guidé | 0x128, plus ses émetteurs de particules |
| Missile | 0x124, plus une sphère 0x2C |
| Barrière | 0x140 |

## 7. Supposé, à voir en jeu

- Les particules GC données par notre code : le format est vérifié (351 entrées communes converties donnent la RAM DC
  à l'octet), le rendu ne l'est pas.
- L'aspect de l'explosion de remplacement 0x205.
- Les nœuds 0, 0x16 (tir) et 0x2A (missile) existent dans le modèle converti. Leur place à l'écran n'est pas vue.
- Les fonctions du jeu sans preuve mwshc sont appelées comme le fait le Nano Dragon DC.
- En ligne : non étudié au-delà de ce que font les classes DC voisines.

À regarder d'abord : apparition, sol après la descente, départ des tirs et du missile, barrière, mort, objet lâché.
