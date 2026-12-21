# 313a — Olga Flow, première forme, sur le DC (phase 193, lot 193a)

_2026-12-21. Classe GC `TBoss6Type1` (création 802B8E70) et ses objets. Code : `ext/enemy193a/`. Outil :
`tools/dc/enemy193a.py`. Test : `tests/test_enemy193a.py`. Brouillon : `pso/scratch/p193/a/`. Le contrôleur est au
lot 193 (`ext/enemy193`, docs/dc/313), la forme 2 au lot 193b, les démos au lot 193c._

## 1. En bref

- Réécriture C++ sur le parent DC `TObjEneDD_ST`, comme le Gol Dragon (docs/dc/288). Le comportement suit `PsoV3.dol`.
  Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 24/24 cas sous qemu-sh4 avec de fausses tables, 24/24 sans table (repli), 24/24 avec les données du
  disque. L'essai simule un combat par difficulté, jusqu'à la mort (phase 0x28). Liaison seule : OK.
- Pas essayé dans Flycast ni sur console. Aucun son écouté.
- Pas de réseau : chaque console joue sa forme. Les envois 6xA4 du GC deviennent des appels sur place.
- Rien de l'épisode 1 n'est touché : aucun branchement, aucun mot du jeu écrit.

## 2. Intégration

Le contrôleur crée la forme. Inclure `ext/enemy193a/core.json` et le `gc_data193a.cpp` généré (il remplace
`bp_dc.cpp`). Les aides `ext193_*` viennent de `ext/enemy193/olga_common.cpp`.

- **API** (olga193.h) : `ext193a_create`, `ext193a_finished` (1 en phase 0x28), `ext193a_position`,
  `ext193a_load_assets`, `ext193a_release_assets`. `create` rend 0 sans BML commun.
- **Traîne** : `zanzo193.cpp` fournit `ext193_zanzo_create` et `ext193_zanzo_set`. Il remplace
  `ext/enemy193/zanzo_stub.cpp` : ne lier qu'un des deux.
- **BML** : celui du contrôleur (`ext193_bml()`, indices GC). La forme emploie M0 (rayon), M2 (mine), M3 (jambes),
  M6 (corps) ; motions N0 (mine), N13–N15, N17–N23, N29, N30, N37, N38, N40–N48, N51–N53, N56.
- **Sons** : 30 entrées dans la banque 3 (`add_sounds(m, gc, say)`), ids 0x30038 à 0x30055. Pour changer le premier
  numéro, changer aussi `EXT193A_SE` dans `olga1.h`.
- **Données** : `gc_data(gc, work, say)` écrit `work/gc_data193a.cpp` (BattleParamEntry_lab.dat, particleentrya31.dat).
- **Combat** : entrée 0x2B (forme), 0x2D (mines), mouvement 0x2F ; stats GC des quatre difficultés.
- **Enfants** : les mines prennent leurs identifiants par `ext193_child_ids`. Leur fiche est celle de la forme, décalée.

## 3. Comportement

Phases GC toutes portées, 0 à 0x28. Chaque image : mise à jour de la phase, puis décision (sur GC, console maîtresse
seulement), motions, rotation, sphères, caméra.

| Phases | Rôle |
|---|---|
| 0 | arrivée : descente de (0, 300, 280) à (0, 100, 280) |
| 1, 0x27 | moyeu : choix de l'action selon le mode (haut / bas) et les dégâts reçus |
| 2 | déplacement |
| 3, 4 | tirs éparpillés (`TBoss6Kakusan`), 1 ou 3 salves de 5 |
| 5–0xA | coups de sabre au sol |
| 0xB–0x14 | ondes du sabre (`TBoss6SwordShot`), série en haut (0xB–0xF) ou en bas (0x10–0x14) |
| 0x15 | laser des jambes |
| 0x16 | cri et rayon, en spirale |
| 0x17 | passage en mode bas (charge) |
| 0x18, 0x19 | montée puis flottement ; trop de dégâts : retour |
| 0x1A–0x1C | vers le haut |
| 0x1D–0x20 | boule de gravité (`TBoss6GravBall`), atterrissage, boîte de collision, envol |
| 0x21–0x24, 0x26 | descentes et remontées |
| 0x25 | mines (`TBoss6Mine`, 18 ; 36 en mode histoire) |
| 0x28 | fin ; le contrôleur détruit la forme |

En Normal, 0x1D à 0x20 et 0x25 ne sont pas atteintes, comme sur GC. Rien n'est omis : la forme n'a ni pilotage ni code
mort repéré. Les démos d'entrée et de mort sont au lot 193c.

## 4. Écarts au GC

- **Réseau** : pas de 6xA4. L'octet tiré (`rnd`) et la cible viennent de la console locale.
- **Coups aux joueurs** : le GC ôte les PV par la fonction du joueur (genre 0 ou 1). Ici, sonde de coup DC posée sur le
  joueur (`attack_probe_strike_at_point_listed`, puissance = quantité GC), comme le Gol. Une liste par phase : un
  joueur touché une fois par attaque ; le rayon touche à chaque image.
- **Immobilisation** (drapeau joueur 0x20000 du GC) : pas d'équivalent DC. La boule de gravité tire et tient le joueur
  par sa position seulement.
- **Ombre** : pas d'ombre (slot 3 vide).
- **Particules** : pas d'échelle sur le DC (ondes : rayon / 15 sur GC).
- **Sol** : y = 0 partout (boule, mines). Le rayon pousse le joueur sans chercher le bord du sol.
- **Teinte** (`ext193_tint_red`) : posée autour du dessin de la forme seulement.
- **Traîne** : bandes additives (`njDrawPolygon3DEx`), alpha décroissant avec l'âge.
- **Butin** : la forme 1 ne donne rien (EXP et objet : forme 2).

## 5. Sons

Jeu GC 17 (zone 0x1F), banque 3, ids DC 0x30038.., 11 025 Hz. Mesuré avec SE_BOSS01.MLT : **223 280 octets**, au-delà de
la part prévue (~170 Ko).

| DC | GC | Rôle | Octets |
|---|---|---|---|
| 38 | 4003A811 | glissade | 5 000 |
| 39 | 39403 | choc | 12 044 |
| 3A | 40039C19 | envol (0x1F) | 10 516 |
| 3B | 40032614 | boucle du bombardement | 15 960 |
| 3C | 40039C13 | bombardement | 11 076 |
| 3D | 4003B012 | boucle d'atterrissage | 7 836 |
| 3E | 40038F0F | boucle de flottement | 8 416 |
| 3F | 4003B50C | boucle du cri | 8 832 |
| 40 | 4003AD0D | boucle du rayon | 9 952 |
| 41 | 4003A608 | cri | 3 620 |
| 42 | 38702 | charge (0x17) | 18 116 |
| 43 | 40039C21 | sabre levé (ondes) | 5 156 |
| 44 | 4003BF07 | sabre levé (coups) | 2 000 |
| 45 | 40039706 | demi-tour | 2 964 |
| 46 | 68A24 | voix | 8 404 |
| 47 | 4003B515 | remontée | 6 480 |
| 48 | 39E01 | touché | 5 684 |
| 49 | 40038A0E | laser | 5 308 |
| 4A | 4003B210 | onde | 5 600 |
| 4B | 40039209 | élan du sabre | 3 488 |
| 4C | 4003B00A | coup au sol | 6 640 |
| 4D | 4003B51B | mines lâchées | 12 428 |
| 4E | 4003A10B | tirs éparpillés | 4 140 |
| 4F | 4003C418 | boucle de la boule | 4 824 |
| 50 | 4003C417 | fin de la boule | 7 296 |
| 51 | 4003B51A | boule qui attire | 6 072 |
| 52 | 4003B516 | boule qui saisit | 6 296 |
| 53 | 4003BA1E | mine qui explose | 9 680 |
| 54 | 4003B51D | mine qui plonge | 5 688 |
| 55 | 4003B21C | mine qui monte | 3 764 |

Pour tenir dans 170 Ko, les moins utiles d'abord : charge (42), boucle du bombardement (3B), choc (39), mines lâchées
(4D). Sans ces quatre : 164 732 octets.

## 6. Mémoire (mesuré)

- Code et données : 39 776 octets avec la doublure des aides (`ext.json`), dont environ 90 octets de doublure ;
  bss 1 120 octets.
- Instances : forme 1 760 octets ; mine 1 076 octets ; traîne : 1 bloc par traîne.
- Tas du jeu, pic dans l'essai (forme, 18 mines, traînées, particules, sphères) : 27 044 octets.
- BML : commun, compté par le contrôleur.

## 7. Essais

- `python3 tests/run.py test_enemy193a` : 9 essais, OK (qemu, mutations, liaison, données).
- `python3 -I tools/dc/enemy193a.py --selftest DIR` : deux variantes, 24 cas chacune.
- `python3 -I tools/dc/enemy193a.py convert --gc-files disc/extract/files --out DIR --sounds SE_BOSS01.MLT` : données,
  combat avec les vrais paramètres, MLT de mesure.
- Ce qui n'est pas essayé : le vrai contrôleur, les collisions et le dessin réels, le son.
