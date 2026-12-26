# 313b — Olga Flow, seconde forme, sur le DC (phase 193, lot 193b)

_2026-12-21. Classe GC `TBoss6Type2` (création 802BDC98) et ses objets : mags, mines, rochers, vagues, DPB, âme. Code :
`ext/enemy193b/`. Outil : `tools/dc/enemy193b.py`. Test : `tests/test_enemy193b.py`. Brouillon : `pso/scratch/p193/b/`.
Le contrôleur est au lot 193 (`ext/enemy193`, docs/dc/313), la forme 1 au lot 193a, les démos au lot 193c._

## 1. En bref

- Réécriture C++ sur le parent DC `TObjEneDD_ST`, comme le Gol Dragon (docs/dc/288). Le comportement suit `PsoV3.dol`.
  Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 25/25 cas sous qemu-sh4 avec de fausses tables, 25/25 sans table (repli), 25/25 avec les données du
  disque. L'essai simule un combat par difficulté, jusqu'à la mort (phase 0x23). Aucun objet ne fuit. Liaison seule : OK.
- Pas essayé sur console. Aucun son écouté. Flycast : combat complet depuis la phase 367b (voir « Correction »).
- Réseau : à deux depuis la phase 368, en 6x19 au lieu de 6xA5 et 6xAD (doc [566](566-olga-flow-a-deux.md)).
- Rien de l'épisode 1 n'est touché : aucun branchement, aucun mot du jeu écrit.

## 2. Intégration

Le contrôleur crée la forme dans la salle 2 (centre -10000, 0, 0). Inclure `ext/enemy193b/core.json` et le
`gc_data193b.cpp` généré (il remplace `bp_dc.cpp`). Sans disque GC, ajouter `ext/enemy193b/bp_dc.cpp` (repli :
paramètres DC, particule 0x121). `zone193.module_sources` ne le fait pas encore pour ce lot. Les aides `ext193_*` viennent
de `ext/enemy193/olga_common.cpp` ; `common_stub.cpp` n'est qu'une doublure pour la liaison seule.

- **API** (olga193.h) : `ext193b_create`, `ext193b_finished` (1 en phase 0x23), `ext193b_position`, `ext193b_rewards`,
  `ext193b_load_assets`, `ext193b_release_assets`. `create` rend 0 sans BML commun.
- **Butin** (`ext193b_rewards`, GC 802BCB60) : écrit le dernier attaquant (`*a`), le tueur (`*b`) et les quatre joueurs
  qui ont touché la forme (`out`, 0xFFFF si vide). Sur DC, ces champs sont à +0x306 et +0x1B6 de l'ennemi.
- **BML commun** (`ext193_bml()`, ZONE193_OLGA2.BML, indices GC) : modèles M1 (mag), M2 (mine), M4 et M5 (corps normal et
  corps de furie). Motions de la forme : N1, N2, N6, N16, N24–N28, N39, N55, N57–N60. Mag : N3, N12, N49, N50, N54.
  Mine : N0.
- **BML des rochers** : `/PSO/ZONE193_ROCK.BML` (`convert_models`), chargé par `ext193b_load_assets` (fichier
  `zone193_rock.bml`, 7 entrées, textures jointes à la première). Sans lui, la forme vit, sans rochers dessinés.
- **Sons** : 25 entrées dans la banque 3 (`add_sounds(m, gc, say)`), ids 0x30058 à 0x30070. Pour changer le premier
  numéro, changer aussi `EXT193B_SE` dans `olga193b.h`.
- **Données** : `gc_data(gc, work, say)` écrit `work/gc_data193b.cpp` (BattleParamEntry_lab.dat, particleentrya31.dat,
  particleentry.dat).
- **Combat** : entrées 0x2C (forme), 0x2E (mag), 0x2D (mine) ; mouvement 0x2C, 0x2D, 0x2E, 0x2F. Stats GC des quatre
  difficultés.
- **Enfants** : mags et mines prennent leurs identifiants par `ext193_child_ids`. Leur fiche est celle de la forme,
  décalée.

## 3. Comportement

Toutes les phases GC de la forme 2 sont portées, 0 à 0x23. Chaque image : états d'attaque, collisions, mise à jour de
la phase, puis décision (sur GC, console maîtresse seulement), motions, sphères, caméra.

| Phases | Rôle |
|---|---|
| 0–3 | attente, info, recherche, regard |
| 4, 5 | marche vers la cible ; 5 en garde (coups comptés double) |
| 6–0xB | pas autour de la cible ; 9–0xB en garde |
| 0xC | garde avant l'iai (voix selon le côté) |
| 0xD | saut arrière ; chute de rochers |
| 0xE | DPB : colonnes qui frappent, sous la forme ou sous les mags ; chute de rochers |
| 0xF–0x17 | iai enchaînés ; 0x11, 0x14, 0x17 : vague en cercle entier ; chute de rochers |
| 0x18, 0x19 | passage en furie : âme vers le joueur possédé |
| 0x1A | retour au mode normal : l'âme revient |
| 0x1B, 0x1C | furie : attente ; 0x1C lance des rochers qui poursuivent |
| 0x1D–0x21 | furie : marches |
| 0x22 | attente de la phase suivante |
| 0x23 | fin ; le contrôleur détruit la forme |

- **Mags** (2) : à l'épaule, poursuite, tir de 3 mines (hors furie), mort grise, retour après un délai. Touchés
  seulement dans les phases 0, 2 et 3. Leurs PV perdus comptent aux dégâts de la forme.
- **Mines** : vol, montée à y = 10, armées 150 images ou jusqu'à un joueur à 22,5. Explosion : statut selon l'élément de
  la forme (confusion, choc, gel) si le tirage passe sous MINE f2, sinon coup de MINE f1.
- **Rochers** : 32 places sur 4 anneaux. Chute : (4 − difficulté) + 1 places (+ 4 en mode histoire), doublée sur
  demande. Un rocher posé a sa boîte de collision (`TObjMapCsn`).
- En Normal, la forme n'entre jamais en furie (comme sur GC).

## 4. Écarts au GC

- **Réseau** : 6x19 au lieu de 6xA5 et 6xAD, chutes de rochers et mines comprises (doc [566](566-olga-flow-a-deux.md)).
- **Furie** : les coups physiques ne sont pas filtrés par l'arme.
- **Corps** : les deux modèles (normal, furie) sont échangés à mi-fondu, pas mêlés.
- **Possédé** : son modèle n'est pas changé.
- **Sol** : y = 0, rayon 398.
- **Teinte** : pas de teinte de coup ni de gris dessinés sur la forme et les mags.
- **UV** : défilement du corps (GC 802AB96C) omis.
- **Rochers** : pas de transparence près des joueurs, pas d'aperçu d'ombre. Tableau statique, pas de `TObjColli`.
  Éclats : un objet pour 18 morceaux.
- **Mines** : montée simplifiée (+2,5 par image jusqu'à 10).
- **Mags** : vol simplifié (visée puis pas).
- **Sons** : 15 sons omis pour la RAM son (section 5). Fusions : 9C06 → 9C05, 9E09 → 9E08, 6B518 → 6B015, A604 → A601 ;
  69E27 retiré.

## 5. Sons

Jeu GC 17 (zone 0x1F), banque 3, ids DC 0x30058.., 11 025 Hz. Banques GC : 0x4006 et 0x0006 = banque 6, 4000AD13 =
banque 0, 4003BA1E = banque 3. Tous vont en banque 3 du DC. Mesuré : les 40 font **421 768 octets** ; les 25 gardés,
**171 816 octets** (part prévue : ~170 Ko).

| DC | GC | Rôle | Octets |
|---|---|---|---|
| 58 | 4006A300 | pas | 8 192 |
| 59 | 4006A602 | demi-tour | 5 740 |
| 5A | 4006A601 | saut | 3 180 |
| 5B–5D | 68521–68523 | garde (voix : face, gauche, droite) | 15 888 |
| 5E | 40069C05 | iai | 6 452 |
| 5F | 40069C07 | dernier coup | 8 932 |
| 60 | 40069E08 | vague | 11 528 |
| 61 | 40069410 | DPB allumé | 9 756 |
| 62 | 40069411 | DPB qui frappe | 10 920 |
| 63 | 4006AB1D | chute de rochers | 9 176 |
| 64 | 4006AB1F | rocher brisé | 3 672 |
| 65 | 4006B51E | atterrissage | 5 964 |
| 66 | 68A24 | coup en furie (voix) | 8 404 |
| 67 | 40069E13 | âme | 6 924 |
| 68 | 69126 | recherche | 7 940 |
| 69 | 4006A10A | regard | 7 560 |
| 6A | 4006C919 | boucle du mag | 4 560 |
| 6B | 6B015 | charge du mag | 10 072 |
| 6C | 69E17 | mag détruit | 6 468 |
| 6D | 6A816 | mag touché | 4 232 |
| 6E | 4006B014 | retour du mag | 3 860 |
| 6F | 4000AD13 | coup au possédé | 2 716 |
| 70 | 4003BA1E | mine qui explose | 9 680 |

Omis, du plus utile au moins utile (ligne `@se193b_omis`) : second saut 40069E03 (10 480), appel du DPB 69C0F (7 772),
DPB 4006970E (21 820), boucle de furie 4006B00C (22 984), passage en furie 4006A30B (32 868), début de furie 68A25
(30 008), info 4006A612 (22 928), voix des faiblesses 68528–6852B (52 916), voix des résistances 6852C–6852F (43 880).
`ext193b_se` ne joue pas les sons omis.

## 6. Particules

Table du lot, 33 genres (ligne `@part193b`). Genres < 0x200 : particleentry.dat ; ≥ 0x200 : particleentrya31.dat.

36 riverser_fukkatu, FB–FC eall_bakuhatu1–2, 134 pilla_beam, 137–13B pilla_syusoku2–3 / kira / upbeam / upbeam2,
146 df3_kira, 203–204 tutikemuri_01–02, 212–213 pf01_sord01–02, 219 pf01_grbkyu, 21C–21E pf01_bakuhatu / bakukira /
kirai, 220–222 pf2_sibuki1–3, 223 pf2_eyelight, 224 pf2_zhn, 225 pf2_tamasii, 226 pf2_hbou, 227 pf2_hmodori,
228 pf2_flowfire, 229 pf2_bousibuki, 22A pf2_modori, 22B pf2_magdead, 22C pf2_magtame, 22D pf2_legsibuki, 22F pf2_sibuki4.

## 7. Mémoire (mesuré)

- Code et données du cœur (`core.json`) : 45 112 octets ; bss 4 172 octets. Avec la doublure des aides (`ext.json`) :
  45 216 octets chargés.
- BML des rochers : 51 200 octets sur le disque ; 6 204 octets de modèles en mémoire, plus l'en-tête (0x440) ;
  35 072 octets de textures.
- Tas du jeu, pic dans l'essai (forme, mags, mines, éclats, particules, sphères) : 25 456 octets, 97 blocs.
- BML commun : compté par le contrôleur.

## 8. Essais

- `python3 tests/run.py test_enemy193b` : 13 essais, OK (qemu, mutations, liaison, données).
- `python3 -I tools/dc/enemy193b.py --selftest DIR` : deux variantes, 25 cas chacune.
- `python3 -I tools/dc/enemy193b.py convert --gc-files disc/extract/files --out DIR --sounds SE.MLT` : données, rochers,
  combat avec les vrais paramètres, MLT de mesure.
- Ce qui n'est pas essayé : le vrai contrôleur, les collisions et le dessin réels, le son.

## Correction (phase 367b, 2026-12-26) : la forme 2 ne prenait aucun dégât

- **Défaut.** Les drapeaux des sphères de la forme, de ses mags et de leurs mines étaient restés à la valeur GC. Sur DC, tout est décalé d'un
  rang au-dessus des bits 0 et 1 (doc [332](332-deldepth.md)). Rien ne touchait la forme 2 : **Olga Flow était imbattable, hors ligne aussi.**
- **Depuis** la phase 193 (2026-12-21). Pas vu : l'essai d'alors mettait les PV à 0 à la main (doc [313](313-olga-flow.md) §7), et l'essai hors
  jeu appelle la fonction de coup directement, sans passer par les sphères.

| Sphère | GC, laissé par erreur | DC |
|---|---:|---:|
| Forme 2 (3) | 0x801B | 0x10033 |
| Mag | 0x807B | 0x100F3 |
| Mine du mag | 0x803B | 0x10073 |

Hors ligne, `tests/jeu/olga368.py --cas seul`, Flycast, tir au pistolet du début à la fin :

| Image | Difficulté | Résultat |
|---|---|---|
| Avant (phase 367) | Normal | forme 2 à 6 500 / 6 500 PV pendant 35 tours de 300 images : jamais touchée |
| Après | Normal | vaincu, drapeau 0x57 posé |
| Après | Ultimate | vaincu, drapeau 0x57 posé |

- **Autres monstres et boss** : toutes les tables de sphères de `ext/` relues (forme 1 comprise), aucun autre oubli. `tests/test_spheres.py` le vérifie
  désormais. Il ne voit que le bit 0x8000 ; un 0x10003 GC non converti a la même écriture qu'une valeur DC juste.
- Les cas à deux du même banc demandent la phase 368.
