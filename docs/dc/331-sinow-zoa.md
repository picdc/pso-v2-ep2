# Sinow Zoa et Sinow Zele (phase 213)

Type GC 0xE0, TObjEneMe3SinowZoa / TObjEneMe3SinowZoaReal (GC 80315BF8..8031A59C). C'est un cousin de Sinow Beat,
dont la classe DC est prouvée (TObjEneMe3Shinowa, même parent TObjEneDD_ST). Elle a servi de modèle pour les appels du jeu.
Réécriture DC : `ext/enemy213/zoa.cpp`. Aucun code GC recopié. Étude de comportement : `../scratch/p213/etude-zoa.md`
(hors dépôt).

Mesuré : lecture du code GC (étude), octets des deux disques, compilation, liaison, essai qemu avec bouchons.
Pas essayé dans le jeu : l'intégration dans une zone n'est pas faite ici (session Lieux).

**Attention, 0xE0 n'est pas unique.** Au GC, 0xE0 est Sinow Zoa dans les Fonds marins, mais l'Epsilon dans la Tour
(phase 184). L'intégration devra distinguer les deux par la zone. Ce n'est pas fait dans cette phase.

## Branchement

- `{ 0xE0, ext213_zoa_create, 250000.0f, 0 }` et `{ ext213_zoa_load_assets, ext213_zoa_release_assets }`, dans les
  Fonds marins seulement.
- Aucun enfant ni mirage. Objet : 0x454 octets (TObjEneDD_ST 0x3DC + 0x78).
- `core.json` plus une source : `gc_none.cpp` (sans GC) ou `gc_data213.cpp` (`tools/dc/enemy213.py --data`).
- Fichier absent : le chargement libère le modèle, la fabrique rend 0.
- Vtable : copie de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots). Slots propres : 0..2, 13 (nom), 22 (toute attaque
  reçue, GC 21), 37, 69..71, 93 (phases), 94, 95, 109, 110, 111.

## Paramètres de la fiche

Constantes ajoutées par GC 80319D7C. Un tirage réussit si le hasard (0 à 1) est inférieur ou égal à la chance.

| Champ | Effet |
|---|---|
| param1 | 0 : au sol, furtif ; 1 : au plafond, furtif ; 2 : au sol, visible ; 3 et plus : au plafond, visible |
| param2 | chance de passer furtif après un saut arrière = p2 + 0,3 |
| param3 | chance de technique = p3 + 0,4 (après saut arrière ou téléportation) |
| param4 | chance de téléportation = p4 + 0,5 (écart de hauteur ≥ 20, ou après saut arrière) |
| param5 | chance de perdre la furtivité quand il est touché = p5 + 0,1 |
| param6 | plus de 0 : Sinow Zele (texlist 0..2 prises en 3..5, vol d'arme, soutien) |

## Phases (numéros GC)

| N° | Phase | Ce qu'elle fait |
|---|---|---|
| 0 | départ | hauteur de la fiche gardée, pose au sol ; après 6 images : 1 (sol) ou 3 (plafond) |
| 1 | apparition au sol | fondu entrant 10 images (de -6 à 2) ; furtif : particule 0x79 ; sinon effet d'arrivée ; puis 2 (furtif) ou 13 |
| 2 | guet furtif | se tourne vers la cible ; proche (≤ 40) : 13 ; loin : toutes les 60 images, 1 % de ruée ; seul 3600 images : 13 |
| 3 | apparition au plafond | fondu entrant, effet d'arrivée 10 sous le plafond ; puis 4 |
| 4 | attente au plafond | cible en vue : lueur (0xFF1C00, alpha +16 par image) ; 30 images : 5 |
| 5 | chute | vitesse -0,3 par image (au plus -5), cap vers la cible ; sol : son, poussière ou éclaboussure ; puis 13 |
| 6 | approche | marche (mouvement +0x00) ; écart de hauteur ≥ 20 et tirage : 12 ; puis coup (≤ 25, de face) : 8 ; sinon ruée : 7 |
| 7 | ruée | visée, bond invincible de l'image 14 à 23 vers la cible (distance - 20) ; coup à 25 ; abandon : sonde, pas de sol, autre salle |
| 8 | coup d'épée | avance (images 0 à 5), coups aux images 15 et 23 ; attente (mouvement +0x20) ; 2e coup ou tirage < 0,5 : 9, sinon 6 |
| 9 | saut arrière | dos à la cible, bond invincible 15 à 24 ; puis furtivité, technique (Zele : soutien ou Barta), téléportation ou 6 |
| 10 | disparition | fondu sortant 30 images, retour à 0 |
| 11 | soutien (Zele) | Zalure + Jellen vers la cible ; Difficulté 3 : Shifta + Deband, puis encore aux images +5 et +10 ; attente (mouvement +0x1C) |
| 12 | téléportation | fondu sortant, point à 20 de la cible (trois essais), furtif ; puis technique ou 1 |
| 13 | attente | cible : 6 ; 90 images sans cible : 10 |
| 14 | recul | glissade (vitesse × 0,8 par image) ; puis tirage de perte de furtivité, sinon phase de retour |
| 15 | mort | chutes aux images 18 et 28 ; particules ; 20 images ; éclatement (20 morceaux), explosion ; détruit |
| 16 | Barta | se tourne (0x600 par image) ; lance à l'image 10 si l'écart < attaque[+0x0C] / 2 ; attente 40 images |
| 17 | passer furtif | fondu sortant 30 images, son ; puis 6 |
| 18 | furtivité perdue | fondu entrant 30 images ; puis 6 |

Furtivité : la sphère porte le bit DC 0x10000000 (GC 0x8000000). Pour une attaque, un furtif se montre jusqu'au niveau 0,2
(4 images), puis repasse à 0 et redevient furtif. Un état subi (bits 0x24) révèle. En phase 17, il mène alors à 18.

## Combat (BattleParamEntry_lab.dat, entrées 0x43 et 0x44)

Mesuré dans le disque GC. Tables générées hors dépôt dans `gc_data213.cpp`, rangées [difficulté][variante][41 mots].

| Difficulté | Zoa PV / EXP | Zele PV / EXP | Zoa marche, épée | Zele marche, soutien (niv., images) | Barta niv. Zoa / Zele |
|---|---|---|---|---|---|
| Normal | 580 / 32 | 665 / 35 | 0,85 ; 0,65 | 1,3 ; 0,5 (12, 60) | 1 / 3 |
| Difficile | 1161 / 88 | 1274 / 93 | 0,95 ; 0,72 | 1,4 ; 0,5 (15, 60) | 5 / 7 |
| Très difficile | 1562 / 149 | 1681 / 155 | 1,1 ; 0,9 | 1,5 ; 0,5 (20, 10) | 9 / 11 |
| Ultime | 2950 / 410 | 3163 / 425 | 0,85 ; 0,65 | 1,6 ; 0,5 (10, 10) | 7 / 9 |

Cône de Barta : 0x1A00 partout, soit ±0xD00. Sans table GC, le repli prend les entrées DC de Sinow Beat (6) et de
Sinow Gold (stats 0x13, attaque 0x47, résistance 0x13, mouvement 0x10). Indices lus dans `pso-ram.bin`.
Butin : indices 0x45 (Zoa) et 0x46 (Zele), comme au GC (+0x370). Ils concordent avec newserv et le doc 320.

## Modèle

- BML GC : `bm_ene_me3_shinowa_zoa.bml` de `gsl_seabed01.gsl` (243 264 octets). Toujours le modèle complet (pas la
  version « low » des `*_multi.gsl`).
- Un modèle `me3_y_me3.nj` (34 192 octets) et 11 motions. L'ordre du BML est mesuré et repris dans `zoa.cpp`.
- DC : `ZONE213_ZOA.BML`. Il est produit par `--data` avec les clés de motion réduites (0x80, 0,05), comme 184a.
- 63 nœuds, 6 textures. La texlist de Zele est une copie (72 octets) où les textures 0 à 2 prennent l'adresse de 3 à 5.
- Table de nœuds pour l'éclatement : motion de mort, dernière image.

## Place mesurée

| Poste | Octets | Où |
|---|---|---|
| Fichier `ZONE213_ZOA.BML` (clés réduites) | 136 320 | disque |
| Modèle + motions, clés réduites (0x80 ; 0,05) | **90 212** (34 192 + 56 020) | tas |
| Modèle + motions, clés complètes (`--keys 0,0`) | 125 572 (34 192 + 91 380) | tas |
| Textures | 110 688 | VRAM |
| TBinModel, texlist de Zele, table de nœuds | 1 088 + 72 + 12 | tas |
| Un ennemi (objet) | 1 108 | tas des objets |
| Code + données, sans tables GC | 21 120 + bss 576 | extension |
| Code + données, avec tables GC | 22 432 + bss 576 | extension |
| Sept sons (11 025 Hz) | 34 152 | RAM son |

Budget de coordination : Sinow Zoa/Zele et Deldepth partagent au plus 230 Ko de tas dans les Fonds marins, environ
115 Ko chacun. Avec les clés complètes, le modèle dépasse ce budget (125 572). Avec les clés réduites (réglage par défaut
de l'outil), il le respecte : environ 91,4 Ko en tout (BML, TBinModel, texlist, table), plus 1 108 octets par ennemi.
Non mesuré : la pointe pendant le chargement, et les allocations internes de la table de nœuds.

## Sons

Ligne `@se213` de `zoa.cpp`. Jeu GC 16 (zones 28 et 29, vérifiées égales). Sept entrées de la banque 3, à partir de
`SE_BASE` = 0x30044 (`include/zoa.h`, une seule ligne à changer). C'est juste après les 68 entrées de banque 3 des MLT de
zone DC (SE_DUEL0x). L'intégration appelle `add_sounds(m, gc)` sur la MLT de la zone.

| DC | GC | Usage |
|---|---|---|
| +0 | 0x4003A829 | saut arrière |
| +1 | 0x4003A82A | atterrissage, chutes de la mort |
| +2 | 0x4003A82C | départ de la ruée |
| +3 | 0x4003A82D | recul |
| +4 | 0x4003AA2B | coup d'épée |
| +5 | 0x4003AD2E | éclatement |
| +6 | 0x4003AD2F | passer furtif, téléportation |

Particules (numéros DC, tous < 0x200, pas de table GC) : 0xF3 poussière, 0x49 + 0xA4 éclaboussure, 0x79 apparition
furtive, 0x1D0 vol d'arme.

## Choix faits (points incertains de l'étude, §9)

Règle : toujours le choix le plus proche du DC.

1. Modèle complet toujours.
2. Vol d'arme (Zele) : emplacement 6 de l'équipement DC (+0xBCC), id +0xE8. Seulement le joueur de cette console
   (entity_id < 0x1000 et player_type 1), seulement si le coup fait des dégâts.
3. 802D6974 n'est pas porté.
4. Ordre des motions : mesuré dans le BML.
5. Couleurs : celles de Sinow Beat DC (0xFFFF1C00 ; lueur 0xFF1C00 avec alpha dans l'octet haut).
6. Plusieurs demandes de phase dans la même image : la dernière l'emporte (set_phase DC immédiat).
7. Fin de ruée : posé (land vrai) → 6, sinon 10, comme Sinow Beat DC.
8. Téléportation : le doublon possible des candidats GC est reproduit.
9. Bits d'état 0x24 = paralysie et gel [S].
10. Bits 0x26 non portés.
11. Barta (Ra au lieu de Gi) et soutien (Shifta + Deband) : `difficulty == 3`, sans test du mode, comme le GC.
    La seconde vague du soutien utilise `is_ultimate_difficulty`.
12. Butin : 0x45 / 0x46.
13. Combat : entrées GC 0x43 / 0x44 de `_lab.dat` ; repli DC sur Sinow Beat / Sinow Gold.
14. Sons GC importés via `SE_BASE` et la MLT, comme 184a. Les sons de Sinow DC dépendent de la zone.
15. Slot DC 22 : enveloppe le test du parent [S].

Autres choix :

- Fondu dessiné à chaque image (pas une image sur deux). Chemin de reflet et global 805D282A non portés.
- Montée et descente de la révélation gérées dans la mise à jour commune. Fin de révélation forcée en sortie des phases 7, 8, 11, 16.
- Chute (phase 5) : pas de demi-tour de 0x8000 ; virage 0x800 comme Sinow Beat.
- Point de lancement de Barta : nœud 3, relevé au dessin par un rappel de nœud [S].
- Vue : 250 hors ligne, globales DC en ligne. Pas d'ombre.
- Téléportation : la salle est comparée à celle de la position courante [S]. Sonde : segment de 40 vers la cible [S].
- Moitié du cône calculée par décalage (même arrondi que la division). Cela évite l'aide de division d'exécution.

## Ce qui reste supposé ou ouvert

- **Lueur des nœuds 9, 13, 38.** Dans ce modèle, ces nœuds n'ont pas de modèle (mesuré dans les BML GC et DC). Le GC y
  écrit pourtant la couleur. La classe DC vérifie le premier morceau et, à défaut, écrit dans un puits. La lueur du plafond
  et le rouge de la chute ne se voient donc pas. À voir sur le GC si l'effet existe vraiment.
- Les points marqués [S] ci-dessus.
- Furtivité : bit de collision 0x10000000 [S]. Il ne doit pas rendre l'ennemi intouchable aux techniques ; à essayer en jeu.
- Pointe de tas pendant le chargement, et allocations internes de la table de nœuds : non mesurées.
- Place des sons : 0x30044 suppose une MLT de zone à 68 entrées en banque 3. À revoir avec la MLT des Fonds marins et
  les autres ennemis (Deldepth).

## Essais

- `python3 -I tools/dc/enemy213.py --selftest DIR` : 43 cas sous qemu-sh4, tous OK. Ils couvrent :
  - chargement, fichier absent, repli DC ;
  - création de Zoa et de Zele, paramètres ;
  - les 19 phases, ruée et abandons, coup d'épée (renversement, vol), Barta (Gi, Ra, cône, furtif), soutien (normal, Ultime) ;
  - furtivité, états subis, téléportation, recul, mort ;
  - rendu, libération.
- `python3 tests/run.py test_enemy213` : essai qemu, taille de lien, cohérence des sources, données GC (PV, ordre,
  textures, nœuds), sons.
- Commandes :
  - `python3 -I tools/dc/enemy213.py --data DIR --gc-files disc/extract/files [--keys 0x80,0.05] [--sounds MLT]` ;
  - `python3 -I tools/dc/enemy213.py --link DIR [--data DIR --gc-files …]`.
