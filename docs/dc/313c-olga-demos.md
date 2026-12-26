# 313c — Olga Flow : les cinq démos du combat (phase 193, lot 193c)

_2026-12-21. Classes GC `TBoss6Demo10_TYPE1_APPEAR`, `TBoss6Demo11_TYPE1_DEAD`, `TBoss6Demo15_TYPE2_WAIT`,
`TBoss6Demo20_TYPE2_APPEAR`, `TBoss6Demo21_TYPE2_DEAD` (8033BBF8..8033DCF0, 8033F1E0..8033F7E0). Code : `ext/enemy193c/`.
Outil : `tools/dc/enemy193c.py`. Test : `tests/test_enemy193c.py`. Brouillon : `pso/scratch/p193/c/`._

## 1. En bref

- Réécriture C++. La forme suit `TObjDFDemo4` du DC (prouvée) ; le comportement suit `PsoV3.dol`. Aucun code GC ni
  donnée de disque dans git.
- **Mesuré** : 29/29 cas sous qemu-sh4, avec une fausse table de particules et sans table (repli). 19 mutations, toutes
  vues. Liaison seule : OK, 12 736 octets chargés et 160 de bss (avec le repli et la doublure des aides).
- **Pas essayé** dans Flycast : le contrôleur et les formes ne sont pas encore liés. Aucun son écouté.
- Une démo est un **enfant du contrôleur** (comme sur GC). Elle se détruit seule à la fin de son temps, ou dès que
  l'état du combat n'est plus le sien. La 15 n'a pas de durée : le contrôleur la détruit à l'état 5.

## 2. Intégration

Inclure `ext/enemy193c/core.json`, et une table de particules : `gc_data193c.cpp` (généré) ou `ptcl_dc.cpp` (repli).
`include/olga193.h` est un lien vers `ext/enemy193/include/olga193.h`.

Attendu du contrôleur, hors `olga193.h` (déclaré dans `include/demo193c.h`, doublure dans `common_stub.cpp`) :

| Aide | GC | Rôle |
|---|---|---|
| `ext193_mag_reequip()` | 802ABC6C | rééquipe le mag des joueurs à l'état 0x1F ; appelée par la fin des démos 10, 20, 21 |
| `ext193_zanzo_create(parent, 3, 15)` | 8031FE3C | traîne `TBoss6Zanzo` (aussi employée par les deux formes) |
| `ext193_zanzo_set(z, pts, couleurs)` | 8031F814 | trois points de la traîne pour l'image |

Aides de `olga193.h` employées : `ext193_state`, `ext193_bml`, `ext193_player_here`, `ext193_player_targetable`,
`ext193_darken`, `ext193_darken_off`, `ext193_uv_build`, `ext193_uv_scroll`, `ext193_uv_free`.
Aucun champ des formes n'est lu : la position de la forme morte arrive en argument.

```
python3 -I tools/dc/enemy193c.py --selftest DIR
python3 -I tools/dc/enemy193c.py convert --gc-files disc/extract/files --out DIR --dc-cam BOSSOP_CAM_INT1.BML [--sounds SE.MLT]
python3 tests/run.py test_enemy193c
```

### Caméra de démo

- Sur GC : jeu de caméras 1 de la zone 0x1F, `Bo06OpCam.rel`, drapeaux **0x48** (relatif à l'origine). Quatre motions.
- `convert` écrit **`/PSO/ZONE193_OPCAM.BML`** : les quatre motions dans l'ordre GC (`bo06opcam_0..3.njm`). À mettre
  sur le disque et dans la table des caméras de la zone (8C30F2B4), au **jeu 1**, drapeaux 0x48.
- Mode DC 2 (GC : mode 5), angle de vue 0x416C, vitesse 0,7, angles d'origine nuls.

| Motion | Images | Démo | Origine |
|---:|---:|---|---|
| 0 | 180 | 11, mort de la forme 1 | (0, 0, 70) |
| 1 | 500 | 21, mort de la forme 2 | forme morte, à 60 au plus du centre de la salle 2 |
| 2 | 350 | 10, apparition de la forme 1 | (0, 25, 75) |
| 3 | 285 | 20, apparition de la forme 2 | (−10000, 0, 0) |

### Modèles du BML commun (indices GC de 804DF150)

| Démo | État | Modèles | Motions |
|---|---:|---|---|
| 10 | 1 | 3, 6 | 35, 36 (`op3_*`) |
| 11 | 3 | 3, 6 | 4, 5 (`dead_*`) |
| 15 | 4 | 3, 6 (image 0) | 31, 33 (`op_*`) |
| 20 | 5 | 3, 6 ; 4 ; 1 ; 12 | 31, 33 ; 32 ; 54 ; 34 |
| 21 | 7 | 4, 5, 8, 13 | 7, 7, 8, 61 |

**Attention** : aux états 4 et 5, `ext193_bml()` rend le BML de la forme 2. Les démos 15 et 20 y dessinent pourtant les
modèles 3 et 6 de la forme 1, avec les motions 31 et 33. Le fichier de la forme 2 doit les garder (pas de doublure vide).
Sans entrée (objet ou motion nuls), la démo ne dessine rien : pas de plantage.

## 3. Les démos

Le temps compte les images de jeu. L'image de motion avance de 0,7 par image (0,8 pour le mag de la démo 20).
« Fondu » : `ext193_darken(a)` autour du dessin, quand 0 < a < 1. Vibration : `vibration_play_pattern(2)` (GC
802426BC (0xC0, 0xF), le même que les démos de Dark Falz).

**Demo10, apparition de la forme 1** — 500 images, état 1.
- Patte et corps de la forme 1 en (0, 25, 75), textures qui défilent (modèles 3 et 6, nœud 1, texture 0, pas 8).
- Lueur au nœud 0 du corps : 0x210 dès l'image 1, 0x211 à 142, 0x210 à 285, 0x211 à 428.
- Sons : 120, 340, 250 et 440. Vibrations : 20, 198, 250, 319, 440.

**Demo11, mort de la forme 1** — 257 images, état 3. Origine (0, 0, 70) ; la position reçue n'est pas lue (comme sur GC).
- Patte et corps, motions de mort. Fondu de sortie de 192 à 203 ; plus rien ensuite.
- Nœuds suivis : 0, 4, 6, 25, 49. Émetteur 0x21F par fenêtres (7–41 nœud 49, 71–127 nœud 25, 128–136 nœud 4,
  142–184 nœud 6). Éclats 0x21C/0x21D à 14 et 78 ; 0x13C/0x13D toutes les 4 images après 184.
- Sons : 10, 20, 60, 90, 30, 152, 249 ; un son entretenu après 136. Huit vibrations.

**Demo15, attente dans la salle 2** — pas de durée, état 4.
- Forme 1 immobile (image 0) au centre de la salle 2.
- Une âme (0x225) tourne autour : un tour en 1 200 images, rayon 230 ± 40 (75 images), à 20 de haut. Son entretenu.
- `ext193c_demo15_done` rend 1 quand un joueur visé est à 25 ou moins de l'âme, à l'horizontale.
- Dix boîtes de collision `TObjMapCsn` (paramètre 2) autour du centre, tant qu'elle vit.
- Figée pendant une chaîne de photons (`boss_any_player_in_photon_chain`).

**Demo20, apparition de la forme 2** — 407 images, état 5, salle 2.
- Marque (modèle 12) tout le temps. Forme 1 effacée de 115 à 141. Corps de la forme 2 (modèle 4) apparaît de 115 à 141.
- Deux mags aux nœuds 72 et 75 du corps, dès 386 (fondu jusqu'à 399).
- Huit nœuds suivis. Neuf émetteurs par fenêtres, dont 0x179 au centre de la salle 1 de 100 à 156. Bouffées à 185 et 237.
- Sons à 14, 114, 238, 285 ; un son entretenu tout du long. Sept vibrations.

**Demo21, mort de la forme 2** — 714 images, état 7.
- Quatre modèles enchaînés : corps (jusqu'à 270), corps bis (258–299), corps sombre (286–427), arme (dès 428).
- Traîne de l'arme (nœuds 2 et 3, plus le milieu) dès 430, par `ext193_zanzo_set`.
- À 570 : le joueur local posé au point (0, −2, 6,4) de l'origine (0,25 près) est renversé (drapeaux 0x600).
- Sons à 0, 174, 207, 571 ; deux sons entretenus (300–428, 471–570). Sept vibrations.

## 4. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| fondu d'entrée des mags (démo 20) | (n − 385) / −15 : opacité négative de 386 à 399 | (n − 385) / 15 |
| interpolation des motions | drapeau 805D3A38 posé pendant le dessin | rien : pas d'équivalent DC |
| joueur renversé (démo 21) | joueur dont le mot +0x324 vaut 1 | le joueur local (`local_slot`) |
| vibration | requête 0x1D (0xC0, 0xF) | motif DC 2 |
| particules du lot | fichier de la zone | table propre (`@part193c`) ; sans disque, entrée DC 0x121 |
| réseau | — | les démos suivent l'état reçu ; âme de la démo 15 placée d'après le minuteur du chef (doc 566) |

## 5. Sons

Jeu GC 17 (zone 0x1F). Ligne `@se193c`, ids DC **0x30023..0x30034** : la plage du lot commence à 0x30023 (intégration,
phase 193), car 18 sons ne tenaient pas dans 0x30028..0x30037. Mesuré : **290 368 octets** de RAM son (11 025 Hz), fin AICA
de `SE_BOSS01.MLT` 0x1A43E0 → 0x1EB7C0. Le 0x4003A811 sert aussi à la forme 1.

| DC | GC | Démo |
|---|---|---|
| 0x30023 | 4003A105 | 10 |
| 0x30024 | 40031222 | 10 |
| 0x30025 | 4003A811 | 10, 11 |
| 0x30026 | 40032E23 | 11 |
| 0x30027 | 40032104 | 11 |
| 0x30028 | 40032B25 | 11 |
| 0x30029 | 4003A424 | 11, entretenu |
| 0x3002A | 4003A126 | 15, entretenu |
| 0x3002B | 40039E28 | 20 |
| 0x3002C | 4003A129 | 20 |
| 0x3002D | 4003972A | 20 |
| 0x3002E | 40031C2B | 20 |
| 0x3002F | 4003C627 | 20, entretenu |
| 0x30030 | 4003232C | 21 |
| 0x30031 | 4003942D | 21 |
| 0x30032 | 40032830 | 21 |
| 0x30033 | 4003352E | 21, entretenu |
| 0x30034 | 00032D2F | 21, entretenu |

## 6. Mémoire

| | Octets |
|---|---:|
| Code et données chargés (avec repli et doublure) | 12 736 |
| bss | 160 |
| Table de particules générée | 16 × 152 = 2 432 |
| Caméra `ZONE193_OPCAM.BML` (disque) | 39 488 |
| Démos dans le tas : 10 / 11 / 15 / 20 / 21 | ≈ 108 / 148 / 140 / 244 / 184 |
| Boîtes de la démo 15 | 10 × 804 |

Une particule prend 0x68 octets dans le tas.

**Textures** : 14 des 16 genres du lot visent des textures de `EFFECT_NT.PVM` du DC (vérifié). Deux non :
0x21F (`pf01_blad`, 0xBFCC1) et 0x225 (`pf2_tamasii`, 0xBFE4D). Il faut les fournir avec la zone.

## 7. Essais

- `tests/test_enemy193c.py` : essai qemu (deux variantes), 19 mutations, liaison, interface, sons, genres, particules,
  caméra GC et DC, jeu de sons.
- Résultat : 10 tests, 0 échec, 0 sauté.
- L'essai joue chaque démo image par image (run_task puis render) avec un tas sale. Il vérifie durées, sons, vibrations,
  caméra, fondus, nœuds, particules, boîtes, joueurs, libération.

**Non vérifié** : vrai dessin, vraie caméra, sons écoutés, Flycast, console.
