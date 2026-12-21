# 343 — Deux écarts du banc GC ↔ DC, vérifiés

_2026-12-21. Banc de la phase 220 (doc 342), master 290bee2. Scripts et résultats hors dépôt : `../scratch/p221/`._

## En bref

| Écart | Verdict |
|---|---|
| 1. Ul Gibbon plus agressif sur DC | **Non confirmé.** Mêmes unités de temps. Même nombre de coups en moyenne (GC 19,0 ; DC 18,2). Le 13 contre 23 de la phase 220 était du bruit. Petite tendance non significative : un peu plus de Foie sur DC. |
| 2. ATP 20 contre 41, ATA 103 contre 98 | **Le 20 contre 41 n'est pas un écart** : le champ GC +0x2C8 n'inclut pas l'arme. **Mais il y a un vrai écart, petit** : la table d'attaque « à mains nues » du RAcaseal diffère. ATP max +2 et ATA +5 sur GC. |

## 1. Unité de temps (point 1)

- GC : compteur de trames 805D15E4, incrémenté une fois par tour de la boucle du mode. Compteur de retraces VI : 805D33D0 (gestionnaire VI 80379DCC).
- DC : compteur 8C428D44 ; images = vblanks de Flycast (rappel Lua).
- **Mesuré** :
  - GC en ville : 467 trames pour 935 retraces. En Montagne : 645 pour 1 291, puis 586 pour 1 171.
  - DC en ville : 300 trames pour 600 vblanks. En Montagne : 900 pour 1 800.
  - Donc **2 retraces ou vblanks par trame de jeu des deux côtés**. L'unité est la même.
- Le GC ne multiplie aucun délai par un pas de temps global. Ni les fonctions du Gibbon, ni l'avance des motions (80143788) n'en lisent. Une trame GC vaut donc une trame DC pour l'IA.
- Disque GC européen : le mode TV au démarrage (800000CC) vaut 1 (PAL). En temps réel, le GC tourne sans doute à 25 trames/s (50 Hz), le DC à 30. Ça ne change rien à une comparaison trame à trame.
- Le banc compte déjà en trames de jeu des deux côtés (`essai3` côté DC). **Aucune correction d'unité n'est nécessaire.**
- `essai2` côté DC comptait en vblanks : 5 400 images = 2 700 trames. Ses 10 coups ne sont pas comparables.

## 2. Écart 1 refait (point 2)

Même protocole que le banc :
- Montagne, étage 8, variante 1,1, Normal, Tali.
- Joueur à 25 unités du premier Ul Gibbon, PV mis à 999.
- 5 400 trames par essai. Chaque essai recharge l'étage.

Scripts :
- `mesure_gc.py` : 3 essais dans un seul Dolphin, phases lues environ toutes les 7 trames.
- `mesure_dc.py` : 4 essais dans un seul Flycast, phases lues à chaque image.

| Essai | Coups GC | dont 31 / 26 | Coups DC | dont 31 / 26 |
|---|---:|---|---:|---|
| 1 | 19 | 14 / 4 (+1 de 47) | 19 | 7 / 12 |
| 2 | 22 | 14 / 8 | 16 | 7 / 9 |
| 3 | 16 | 4 / 12 | 25 | 5 / 20 |
| 4 | — | — | 13 | 9 / 4 |
| **Moyenne ± écart-type** | **19,0 ± 3,0** | 10,7 ± 5,8 / 8,0 ± 4,0 | **18,2 ± 5,1** | 7,0 ± 1,6 / 11,2 ± 6,7 |
| Phase 220 (un essai) | 13 | 12 / 1 | 23 | 9 / 14 |

Avec la phase 220 : GC 17,5 ± 3,9 (4 essais), DC 19,2 ± 4,9 (5 essais). **Pas d'écart de fréquence.**

**Quelle attaque fait quels dégâts** (attaquant identifié, puis sa dernière phase d'attaque avant le coup) :
- **31 = saut d'attaque (phase 12)**, dans tous les cas, des deux côtés. 47 (une seule fois, GC) : aussi la phase 12, sans doute un coup critique.
- **26 = Foie (phase 20)**, dans tous les cas, des deux côtés. 26 = (0,85 × 192 − 33) / 5.
- La réception du saut arrière (phase 19) n'a **jamais** touché, ni sur GC ni sur DC.

**Entrées en phase, en moyenne par essai** :

| Phase | GC | DC |
|---|---:|---:|
| 12 (saut d'attaque) | 20,0 | 15,8 |
| 19 (saut arrière) | 13,0 | 13,0 |
| 20 (sort) | 9,0 | 12,2 |

- Taux de réussite : saut d'attaque GC 33/60, DC 28/63 ; Foie GC 24/27, DC 45/49.
- Part du Foie dans les coups : GC 42 % (24/57), DC 62 % (45/73). Par essai, on a GC 21, 36 et 75 %, DC 63, 56, 80 et 31 %. Les deux plages se recouvrent : **pas significatif** avec 3 et 4 essais.

**Cause probable** : pas d'écart de comportement démontré. Le 13 contre 23 de la phase 220 vient de la grande variance d'un essai à l'autre (13 à 25 coups du même côté). Il ne venait pas d'une trame plus longue.

La comparaison du code va dans le même sens. `ext/enemy154a/gibbon.cpp` a été comparé au GC `TObjEneBm5GibonU` (800CC918..800D1C00). Mêmes valeurs des deux côtés :
- délais : attente 10 + aléa × 60 ; errance ; tour de la cible avec décision après 45 trames et une chance sur deux à 451 ;
- seuils de distance (150, 100, 30, 90) ;
- tirages : saut arrière si aléa < param3 + 0,4 ; sort en course si aléa < param4 + 0,3 ; sort après le saut si aléa < param5 + 0,3 ;
- vitesses de motion et paramètres de variante.

Seule différence de code trouvée : la réception du saut arrière (phase 19, gibbon.cpp l. 1590-1600).
- Le DC teste le bit 0x100000 de la sphère d'attaque, sans filtre.
- Le GC teste 0x80000 et appelle en plus 800195E8 pour chaque cible.
- Effet nul dans ces essais : la phase 19 n'a touché sur aucun des deux. À vérifier à part (session Lieux), par exemple joueur collé au Gibbon.

Si on veut trancher la petite tendance (plus de Foie, moins de sauts d'attaque sur DC), il faut environ 10 essais de chaque côté. Côté GC, un essai prend 15 minutes.

## 3. Écart 2 : ATP et ATA du joueur (point 3)

**Ce que contient chaque champ** :
- DC 8C043D18 `entity_compute_derived_stats` : `cur_atp` (+0x1AA) = stats.atp + table.min ; écart (+0x1AC) = max − min ; `cur_ata` = (stats.ata + table.ata) × 0,1.
- GC 80018A08 : +0x2C8 = **stats.atp seul** ; +0x2CA = max − min ; +0x2D0 = (stats.ata + table.ata) × 0,1.
- Le GC ajoute le min de la table au moment des dégâts (8001xxxx.c vers la l. 2570) : (écart × aléa + cur_atp) × 0,2 + min × 0,2 × bonus d'espèce.
- Table d'attaque : pointeur GC +0x318 (dans le joueur, à +0xD5C) ; DC +0x33C (dans le joueur, à +0xC24).

**Mesuré** (dumps `res/e2/joueur-gc.bin` et `joueur-dc.bin`) :

| | stats.atp | table min / max / ata | champ ATP | ATA |
|---|---:|---|---:|---:|
| GC | 20 | 21 / 35 / 990 | 20 (sans le min) | 103 |
| DC | 20 | 21 / 33 / 940 | 41 (avec le min) | 98 |

- Le 20 contre 41 du banc est donc **un écart de champ, pas de jeu** : la puissance de base vaut 20 + 21 = 41 des deux côtés.
- **ATP affiché** (écran d'état) : il n'est rangé nulle part dans l'objet. Il est recalculé (DC 8C03BEC4 `player_build_display_stats` ; GC 801C6324) : stats.atp + **max** de la table.
  - Avec Handgun : GC 55, DC 53.
  - Sans arme : GC 25, DC 23 (déduit des tables de classe).

**D'où vient la table** : table de la classe, plus le bonus de l'arme.
- Bonus d'arme : min et max += atp de l'arme (+ 2 × grind) ; ata += ata de l'arme × 10.
- ItemPMT Handgun **identique** GC/DC : atp 20–30, ata 26 (`pmt_handgun.py`).
- Table de classe (min, max, ata × 10) :
  - DC 8C2937F0, relue dans pso-ram.bin : RAcaseal (1, 3, 680).
  - GC 80447408 + classe × 0x30, **lue en mémoire** (`table_classe_gc.py`, `table-gc.log`) : RAcaseal (1, 5, 730).
- DC : (1 + 20, 3 + 30, 680 + 260) = (21, 33, 940). GC : (1 + 20, 5 + 30, 730 + 260) = (21, 35, 990). Les deux collent à la mesure.

**Vrai écart** : la table d'attaque par classe a été rééquilibrée dans l'Ep1&2. Pour le RAcaseal : ATP max à mains nues 5 contre 3, ATA 73 contre 68. Effets :
- ATP affiché +2 ;
- écart aléatoire des coups 14 contre 12 ;
- ATA +5.

Autres classes GC (min, max, ata) :
- 0 (5, 10, 650) ; 1 et 2 (5, 10, 610) ;
- 3 (1, 5, 760) ; 4 (1, 5, 710) ;
- 6 (1, 3, 620) ; 7 et 8 (1, 3, 600) ;
- 9 (5, 10, 680) ; 10 (1, 3, 620) ; 11 (1, 5, 680).

Pour le DC, d'après pso-ram.bin : HU 5/10, RAmar 1/1, les autres 1/3. La comparaison de l'ATA classe par classe reste à faire.

## 4. Corrections à faire

- **Coordination (banc)** :
  1. Comparer l'ATP du joueur à périmètre égal : GC +0x2C8 + table.min contre DC +0x1AA. Ou relever les tables (GC *(joueur+0x318), DC *(joueur+0x33C)) et l'ATP affiché (stats.atp + max).
  2. Dédoublonner la liste d'objets GC : un même Gibbon y apparaît deux fois au 3ᵉ rechargement.
  3. Ajouter au relevé des coups la phase de l'attaquant, et faire plusieurs essais par côté (au moins 4). Les scripts `mesure_gc.py`, `mesure_dc.py` et `analyse.py` servent de modèle.
  4. Corriger la note du doc 342 §4.1 : unité vérifiée (2 retraces ou vblanks par trame), écart non confirmé, 26 = Foie.
- **Session Lieux (classe d'ennemi)** : aucun correctif prouvé par la mesure. À vérifier : le test de touche à la réception du saut arrière (gibbon.cpp l. 1590-1600). Le DC teste le bit 0x100000 sans filtre, le GC teste 0x80000 avec 800195E8.
- **Décision (utilisateur ou coordination)** : faut-il porter sur DC la table d'attaque par classe de l'Ep1&2 (8C2937F0, 9 × 0x30), voire toute PlyLevelTbl ? Le GC a 12 classes, le DC 9.

## 5. Fichiers (scratch/p221)

- `mesure_gc.py`, `mesure_dc.py` : rythme des trames et coups avec phases.
- `analyse.py` : synthèse.
- `pmt_handgun.py` : fiche Handgun dans les deux ItemPMT.
- `table_classe_gc.py` : table d'attaque par classe du GC.
- `debug_gc.py` : liste des objets GC.
- `dol_lire.py` : lecteur d'adresses du DOL (étude statique).
- Résultats : `res/e2/gc.json`, `dc.json`, dumps du joueur, photos ; `table-gc.log`, `e2-*.log`.
- `res/e1` : premier essai GC sans Gibbon trouvé, cause non élucidée. Ne pas utiliser.
