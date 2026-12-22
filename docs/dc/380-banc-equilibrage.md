# 380 — Banc GC/DC corrigé ; l'image `--equilibrage gc` en combat (phase 261)

_2026-12-22. Coordination, doc 21 §5. Spec : `specs/261-banc-equilibrage/`. Banc : `tests/jeu/banc_gc_dc.py`.
Relevés, photos, scripts d'essai hors dépôt : `../scratch/p261/` (`banc/`, `campagne.sh`, `campagne2.sh`, `analyse261.py`,
`outils/`)._

## En bref

| Question | Réponse |
|---|---|
| Corrections du doc 343 §4 (points 1 à 4) | faites (§1) |
| Monstres de l'épisode 1 en Ultimate, image gc | **mêmes fiches que le GC**, à la valeur près (Booma, Gobooma) |
| Dégâts reçus et donnés, image gc | **mêmes que le GC** : Booma 203 (305 critique), coups du joueur 364 à 368 (552 critique) |
| Épisode 2 (Montagne) | fiches et coups du joueur : ep = gc = GC ; Foie de l'Ul Gibbon : 96 sur GC, 104 sur DC (§4) |
| Écart restant | **placements hors ligne** de l'épisode 1 : l'Enhancement Pack double les monstres ; le GC et la Ver.2 non (§5) |

## 1. Banc corrigé (doc 343 §4)

1. **ATP à périmètre égal.** Le banc relève la table d'attaque (GC `*(joueur+0x318)`, DC `*(joueur+0x33C)` : min, max,
   ATA × 10) et compare `atp_base` = stats.atp + min (GC : champ +0x2C8 + min ; DC : champ +0x1AA) et `atp_affiche` =
   stats.atp + max. Le faux écart « 20 contre 41 » disparaît ; le vrai (table du RAcaseal) reste signalé.
2. **Liste GC sans doublons** (`sans_doublons`), lue en une seule requête au relais (plus rapide).
3. **Phase de l'attaquant** à chaque coup reçu : phase au moment du coup et phase d'avant (GC +0x326, DC +0x30A,
   tout `TObjEnemy`). **Essais** : `--essais N` (défaut 4), l'étage est rechargé à chaque essai.
4. **Doc 342 §4.1** : note corrigée (unité vérifiée, écart non confirmé, 26 = Foie).

Ajouts pour cette phase :
- `--episode 1|2`, `--difficulte 0..3` (GC : écrite en 805D1790 ; vérifié, les fiches Ultimate sont chargées).
- `--position X,Y,Z` : le joueur y est posé pour déclencher une vague. Côté GC, le jeu le replace au point d'arrivée juste
  après le chargement : le banc le repose à chaque tour jusqu'aux monstres.
- `--frappe TRAMES` : coups donnés. Le joueur est posé à `--ecart` de la cible, tourné vers elle (angle_y : GC +0x60,
  DC +0x64 ; avant = (sin a, 0, cos a)), le bouton **X** est pressé (premier emplacement de la palette ; A ne tire pas
  ici). Chaque perte de PV d'un monstre est notée, puis les PV sont rendus.
  - **Salle du joueur** : après une téléportation, les coups du joueur ne touchent rien tant que sa salle n'est pas celle
    de la cible. Le banc la recopie : DC u16 joueur+0x32 ← monstre+0x2C ; GC u16 joueur+0x2E ← monstre+0x28 (lu en mémoire).
- `--joueur ATP,ATA` : stats forcées (stats.atp, stats.ata, puis champs de combat par la règle de chaque côté). Tali au
  niveau 1 ne toucherait rien en Ultimate. Ici 1500 et 2000 des deux côtés.
- `--pv`, `--etiquette` (plusieurs images DC dans un même `resultats.json` : `ep`, `dcgc`), `--sortie`, `--dolphin`
  (dossier `-u` propre), `--coeurs`.
- `resume` : synthèse par côté dans `resultats.json`. Tests : `tests/test_banc261.py` (6).

## 2. Protocole

- **Unité de temps** : le banc compte en pas du jeu (« trames »). Notre disque GC est européen (PAL, 50 Hz) : 25 pas par seconde,
  contre 30 sur DC. Les comparaisons en pas sont justes ; en secondes, il faut convertir.
  Le disque a un mode 60 Hz (B tenu au démarrage), pas encore utilisé par le banc (doc 421 §3).
- Images `image260` : **ep** (piste 3 `d19a9e4d…`, master ad80a5a ; 271 à 273 n'agissent pas en ep) et **gc** (piste 3
  `9fea1e79…`, master 7ea0828 avec les phases 271 à 273). Construites sur 4 cœurs.
- Personnage : Tali (RAcaseal niveau 1, Handgun), fiche GC recopiée. Stats forcées ATP 1500, ATA 2000. PV 9 999.
- Ultimate. 4 essais par côté. Coups reçus : 1 800 trames, joueur à 25 de la cible. Coups donnés : 900 trames.
- **Forêt 1** (épisode 1) : variante 0,2 (fichier `_04_off`), joueur posé en (530, 14, −336), déclencheur de
  l'événement 41 (salle 4, vague 1, Booma).
- **Montagne** (épisode 2) : étage 8, variante 1,1, monstres de la salle de départ (Ul Gibbon, Merillia).

## 3. Forêt 1, Ultimate

### Monstres en mémoire (PV, ATP, EVP, DFP, ATA ; EXP)

| Monstre | GC | DC ep | DC gc |
|---|---|---|---|
| Booma | 1556, 1050, 424, 451, 202 ; 260 | 2723, 2750, 776, 2476, 270 ; 280 | **1556, 1050, 424, 451, 202 ; 260** |
| Gobooma | 1700, 1150, 446, 463, 206 ; 264 (essai de mise au point) | — | **1700, 1150, 446, 463, 206 ; 264** |

### Joueur (avant les stats forcées)

| | GC | DC ep | DC gc |
|---|---|---|---|
| Table (min, max, ATA × 10) | 21, 35, 990 | 21, 33, 940 | **21, 35, 990** |
| ATP base / affiché | 41 / 55 | 41 / 53 | **41 / 55** |
| ATA | 103 | 98 | **103** |

### Combat

| | GC | DC ep | DC gc |
|---|---|---|---|
| Dégâts reçus d'un Booma | 203 (71), 305 (10) | 543 (124), 815 (24) ; 563 / 845 : Gobooma | **203 (79), 305 (7)** ; 223 / 335 : Gobooma |
| Phase de l'attaquant | 5 | 5 | 5 |
| Coups reçus par essai | 21, 16, 21, 23 (2 Booma) | 42, 40, 40, 40 (3 à 4 monstres) | 41, 40, —, 40 (3 attaquants) |
| Coups reçus par attaquant et par essai | 10,1 | 12,5 | 13,4 |
| Coups donnés au Booma | 364 à 368, critique 547 et 552 (83) | **0** : ATP trop faible | **363 à 368, critique 546 et 552** (50) |
| Coups pour tuer un Booma | 5 | aucun avec ATP 1500 | **5** |

- 203 = (1050 − 33) / 5 ; 543 = (2750 − 33) / 5. Critique : × 1,5.
- Coup du joueur (doc arch/34 §4.1) : atk = (écart × aléa + ATP) × 0,2 ≈ 305 ; DFP × 0,2 = 90 ; × facteur du coup.
  Contre le Booma de l'EP, DFP × 0,2 = 495 > 305 : 0. Il faudrait un ATP d'environ 2 500 pour le toucher.
- DC gc, essai 3 : la vague n'est pas venue (0 monstre, essai écarté). Pas vu ailleurs.

**Verdict Forêt 1** : l'image gc se comporte comme le GC pour les fiches, la table du joueur et les dégâts, dans les deux
sens.

## 4. Montagne, Ultimate

Les fiches Ep2 sont déjà celles du GC (`_lab`, doc 357 §3) : ep et gc doivent être égales entre elles et au GC.

### Monstres en mémoire (PV, ATP, EVP, DFP, ATA ; EXP)

| Monstre | GC | DC ep | DC gc |
|---|---|---|---|
| Ul Gibbon | 2063, 1576, 740, 566, 720 ; 310 (MST 560) | idem | idem |
| Merillia | non relevé (absente de la salle d'arrivée GC) | 1925, 1579, 485, 585, 273 ; 305 | idem |

### Combat (cible : Ul Gibbon)

| | GC | DC ep | DC gc |
|---|---|---|---|
| Coups donnés à l'Ul Gibbon | 324 à 329 (36), aucun critique | 324 à 328, critique 487 à 492 (36) | 319 à 329, critique 490 et 492 (36) |
| Coups pour tuer (2063 PV) | 7 | 7 (6 avec les critiques) | 7 |
| Foie de l'Ul Gibbon (phase 20) | **96** (9) | **104** (18) | **104** (11) |
| Saut d'attaque (phase 12) | jamais touché | 308 (13), critique 462 | 308 (6), critique 462 |
| Coups reçus par essai | 3, 2, 1, 3 | 11, 7, 8, 6 | 5, 1, 5, 7 |

- 308 = (1576 − 33) / 5. Merillia : 309 (premier passage DC, même salle).
- **Lieu différent** : en Ultimate, le GC (étage 8, variante 1,1) pose Tali près de (1106, 44, 1245), avec deux Ul Gibbon ;
  le DC la pose au départ de la Montagne (−385, −170, 55 en Normal, doc 342), avec deux Ul Gibbon et une Merillia. En
  Normal (phase 220), les deux côtés étaient au même endroit. Le terrain diffère : les nombres de coups reçus ne se
  comparent pas. Le banc vise alors le monstre de même fiche (PV max) côté DC.

**Verdict Montagne** : fiches et coups du joueur identiques (ep = gc = GC). Un écart à expliquer : le Foie de l'Ul Gibbon
fait 96 sur GC, 104 sur DC (§5).

## 5. Écarts restants et causes

| Écart | Où | Cause probable | Suite |
|---|---|---|---|
| **Vague de 2 Booma sur GC, 4 sur DC** (salle 4, vague 1) | Forêt 1, hors ligne | Placements hors ligne de l'**Enhancement Pack** : `SET/*_OFFE.DAT` deux fois plus gros (Forêt 1 `_04` : 4 752 octets ; Ver.2 d'origine et GC : 2 376). Sur 15 fichiers comparés (Forêt 1 et 2, Grottes 1 à 3) : GC 916 ennemis, EP 1 524. Grottes 3 : identiques. | **Décision** : faut-il que `--equilibrage gc` reprenne aussi les placements hors ligne de la Ver.2 (ou du GC) ? Non fait ici. |
| Coups reçus par attaquant : GC 10,1, DC 12,5 à 13,4 | Forêt 1 | Plus de monstres sur DC (ils se gênent moins, la vague diffère) ; 4 essais seulement | à revoir si les placements changent |
| **Foie de l'Ul Gibbon : 96 (GC) contre 104 (DC)**, ep et gc | Montagne, Ultimate | non trouvée. Pistes : résistance au feu du joueur (champs de résistance non alignés entre les deux vidages de la phase 221 : DC EFR 5, GC un 36 ailleurs), formule des techniques d'ennemi (MST 560), facteur de Foie de l'IA portée (`ext/enemy154a/gibbon.cpp`) | session Lieux : comparer le calcul du Foie de l'Ul Gibbon GC/DC |
| Lieu d'arrivée de la Montagne en Ultimate | GC | le GC arrive ailleurs (carte ou point d'arrivée de l'Ultimate) ; non élucidé | banc : imposer la position du joueur des deux côtés |
| Critiques du joueur : GC 2 sur 119, DC 8 sur 122 | les deux zones | tirage (petits nombres) ; ou règle du critique en Ultimate (doc arch/34 §4.1) | à revoir avec plus d'essais |
| MST des armes, techniques | — | Phases 271 à 273 dans l'image gc, pas mesurées : Tali (RAcaseal, Handgun) n'a ni MST ni technique | TODO-essais (phases 271 à 273) |

## 6. Pas vu

- Une arme GC autre que le Handgun (même fiche des deux côtés) ; un personnage de haut niveau réel.
- Butin, EXP gagnée à la mort (fiches identiques ; aucun monstre tué), PNJ équipiers.
- En ligne (BattleParam `_on`), Normal à Very Hard.
- Le choix entre placements EP et Ver.2 (§5).

## 7. Tests

`python3 tests/run.py -j 3` (sur 4 cœurs partagés avec Dolphin) : **797 tests, 0 échec, 1 erreur, 17 sautés**. L'erreur :
`test_enemy174.test_mutations`, qemu-sh4 au-delà de 120 s pendant que Dolphin tournait. Relancé seul : 10 tests, 0 erreur.
