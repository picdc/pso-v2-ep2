# 286 — Barba Ray sur le DC (phase 173, lot A)

_2026-12-20. Classe GC `TBoss7DeRolLeC` (type 0xCB, création 802ED900) et ses objets. Code : `ext/enemy173/`. Outil :
`tools/dc/enemy173.py`. Test : `tests/test_enemy173.py`. Brouillon : `pso/scratch/p173/a/`. L'arène est dans
`287-arene-barba-ray.md`._

## 1. En bref

- Réécriture C++. La base suit la source DC de De Rol Le (`TBoss2DeRolLe`, prouvée). Les phases neuves suivent le
  comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 40/40 cas sous qemu-sh4 avec de fausses tables, 40/40 sans table (repli), 40/40 avec les données du
  disque. Le dernier essai simule quatre combats avec les vrais scripts, jusqu'à la mort. Liaison seule : OK.
- **Essayé dans Flycast** (§ 9). Pas sur console ; sons jamais écoutés.
- De Rol Le reste intact : aucune de ses fonctions n'est appelée, aucune de ses données n'est écrite.

## 2. Intégration

Inclure `ext/enemy173/core.json` et le `gc_data173.cpp` généré (il remplace `bp_dc.cpp`). Les quatre fonctions
`ext173_tunnel_*` viennent de `ext/arena173`.

| Table | Ligne à ajouter |
|---|---|
| création | type 0xCB → `ext173_barba_create` |
| ressources | `ext173_barba_load_assets`, `ext173_barba_release_assets` |

- Fichiers disque : `/PSO/ZONE173_BARBA.BML` et `/PSO/ZONE173_CRAWFISH.BML`.
- Sons : 21 entrées de plus dans la banque 3 de `SE_BOSS02.MLT` (`add_sounds(m, gc, say, first)`). Premier numéro : 0x20.
  Pour le changer, changer aussi `EXT173_SE` dans `enemy173.h`.
- Particules : genres GC 0x200 à 0x215, dans une table propre au lot. Aucun numéro n'est pris dans la table du jeu.
- Sans le BML du boss, la création rend 0 (cas 1). Sans celui des écrevisses, le combat continue sans elles (cas 37).
- `load_assets` cache le HUD et le radar, comme De Rol Le. La fin de la démo d'entrée les rend.

```
python3 -I tools/dc/enemy173.py --selftest DIR
python3 -I tools/dc/enemy173.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x20]]
python3 tests/run.py test_enemy173
```

## 3. Comportement

Parent DC : `TObjEneDD_ST` (vtable 8C26DB1C, 110 slots). Le boss suit un script par difficulté : 68, 87, 88 et 97
entrées. Une entrée donne une phase et un paramètre. Après la dernière, il reprend à l'entrée 1.

| Phase | Rôle |
|---|---|
| 1 | démo d'entrée |
| 3, 5, 6, 8, 9, 0xB, 0xC, 0xE | nages en surface entre quatre couloirs |
| 4, 0xA, 0xD | sauts par-dessus le radeau |
| 0xF, 0x10 | balles |
| 0x11, 0x12 | charge : il s'accroche, une onde part, le tunnel tourne |
| 0x13, 0x14 | quatre frappes de tentacule, une par une |
| 0x15, 0x16 | il lâche le radeau |
| 0x17 à 0x1A | rayon |
| 0x1B, 0x1C, 0x1D | il coule, démo de mort, fin |
| **0x28, 0x29** | plongée ou remontée sur place |
| **0x2A à 0x39** | nages en profondeur |
| **0x3A à 0x3D** | écrevisses, d'un des quatre côtés |
| **0x3E, 0x3F** | attente de leur départ, attente |
| **0x40, 0x41** | les quatre tentacules frappent ensemble, au même point |
| **0x42, 0x43** | tentacules rentrées, ressorties |
| **0x44** | douze pointes sous les joueurs, avec poison |

En gras : neuf par rapport à De Rol Le.

| Objet GC | Ici |
|---|---|
| Joint | `BrJoint` : dix articulations ; brisée, elle perd ses plaques et transmet la moitié des dégâts au corps |
| Tentacle, TentacleNeedle | `BrTentacle`, `BrNeedle` |
| LaserLight, LaserPtcl | `BrLight`, `BrLaser`, et `BrTrail` pour les traces au sol |
| PhotonPad, PhotonBullet | `BrPad`, `BrBullet` |
| morceaux de coque et de carapace | `BrParts` |
| Crawfish | `Craw` (crawfish.cpp), parent `TObjEnemy` |

Le boss n'a pas de PV propres : la carapace (d'abord), puis le corps, ont des points. La mort vient quand le corps est à 0.

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Corps | 2000 | 3200 | 5500 | 7700 |
| Carapace | 1600 | 2400 | 3600 | 5000 |
| Articulation | 950 | 1800 | 2700 | 3200 |
| ATP | 150 | 630 | 970 | 1500 |
| Expérience | 400 | 2200 | 6900 | 13600 |
| Rayon | 250 | 720 | 1300 | 2400 |
| Balle | 120 | 500 | 810 | 1270 |

Les écrevisses ne donnent ni expérience ni objet : la classe GC n'appelle rien à leur mort.

## 4. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| réseau | phases envoyées en 6xA9 et 6xAA | envoyées en 6x19 par le chef depuis la phase 366 (doc [564](564-barba-ray-a-deux.md)) |
| rayon | un point de particules toutes les 8 unités | toutes les 20, comme De Rol Le DC |
| carapace d'une articulation | toujours les morceaux du groupe 0 | les morceaux de la bonne articulation |
| sphères pendant les démos | rallumées à chaque image | éteintes tant que le boss est caché |
| contact des écrevisses | liste de collision du jeu | distance au joueur (rayon 10 + celui du joueur) |
| direction des écrevisses | normalisée en 3D | à plat |
| objet rare | ligne 0x49 | ligne 45 (De Rol Le) : 0x49 est hors de la table DC |
| gouttes libres | conteneur de l'arène | objet du lot : celui du DC appartient à l'arène de De Rol Le |
| pointes sans joueur vivant | identifiant quelconque | pas de pointe |
| morceau de radeau (`ikada_h_hahen`) | particule à modèle | omis : le contrôle DC n'a pas de modèle |

## 5. Sons

Jeu de sons GC 18. Les 21 sons se convertissent : **175 956 octets** de RAM son à 11 025 Hz (mesuré). Fin AICA :
0x166C20 avant, 0x191F00 après.

| Id DC | Id GC | Rôle | Id DC | Id GC | Rôle |
|---|---|---|---|---|---|
| 0x30020 | 3B213 | étincelle | 0x3002B | 39E0F | charge du rayon |
| 0x30021 | 3A312 | carapace brisée | 0x3002C | 3A310 | rayon |
| 0x30022 | 3A809 | tentacule, pointe | 0x3002D | 3A107 | choc de la charge |
| 0x30023 | 3A303 | nage | 0x3002E | 39F08 | tunnel qui tourne, entretenu |
| 0x30024 | 39704 | nage en profondeur | 0x3002F | 39614 | mort |
| 0x30025 | 39905 | sortie de l'eau | 0x30030 | 39E0D | plongeon d'écrevisse |
| 0x30026 | 39906 | retour dans l'eau | 0x30031 | 3990E | écrevisse touchée |
| 0x30027 | 39902 | remontée | 0x30032 | 3A80A | petite écrevisse |
| 0x30028 | 39E01 | plongée | 0x30033 | 3A80B | grande écrevisse |
| 0x30029 | 39E00 | entrée | 0x30034 | 3A80C | course d'écrevisse, entretenu |
| 0x3002A | 39D11 | balle | | | |

Les rôles viennent des appels lus dans le code. Les sons n'ont pas été écoutés.

## 6. Mémoire (mesuré ; tas et VRAM des BML selon le modèle de docs/11)

| | Octets |
|---|---:|
| Code et données chargés, avec les données GC | 56 448 |
| Code chargé sans données GC (`ext.json`) | 49 152 |
| bss | 3 296 |
| Tas des deux BML | 854 268 |
| VRAM des deux BML | 112 752 |
| RAM son | 175 956 |
| Boss à la création, avec articulations et tentacules | 14 456 |
| Pic du tas pendant les combats simulés | 37 336 (195 objets vivants) |

Le pic compte les contrôles de particules, pas les particules elles-mêmes. Dans l'essai, un contrôle « une fois » ne vit
qu'une image : le pic réel peut être plus haut pendant le rayon (jusqu'à 50 contrôles par image).

## 7. Ce que la classe attend de l'arène

- **Radeau** autour de (0, 0), x et z de −75 à 76. Écrevisses créées à y = 12, balles à y = 18,7 ; les morceaux
  rebondissent à y = 1,15. L'eau est vers y = −10.
- **Couloirs** : surface à y = 7, x = ±175, z de −250 à 500 ; profondeur à y = −100, x = ±205, z de −280 à 530. Le saut
  d'arrière en avant va jusqu'à z = 700 environ dans l'essai. Rien ne doit arrêter ces mouvements.
- **Collision** : le rayon cherche le pont avec `csnVector` et le masque 0x16EF. Sans pont, il frappe à y = −10, sans trace.
  L'écrevisse plonge quand `snap_point_to_floor` échoue, ou à x > 75 : il lui faut un bord.
- **Identifiants** : l'entrée du boss doit garder 46 identifiants et 46 entrées de set après elle (dix articulations,
  puis les écrevisses jusqu'à + 46).
- **Caméras de démo** : jeu 1 pour l'entrée (150 images), jeu 2 pour la mort (200). La phase avance quand la caméra
  signale sa fin (bit 0 des drapeaux). **Sans ces caméras, le combat ne commence pas.**
- **Tunnel** : `stop_spin` au lâcher et à la mort, `spin_negative` ou `spin_positive` à la charge, `stop_scroll` à la fin.
- **Fin de combat** : drapeau de quête 0x4C, entité 0x12008, récompense en (0, 12, −90). Le téléporteur est à l'arène.

## 8. Supposé, à voir en jeu

- Les nœuds capturés (gueule, articulations, attaches des tentacules) sont ceux du code GC ; leur place à l'écran n'est pas vue.
- La taille et l'orientation des particules. Leurs 22 effets existent bien dans `EFFECT_NT.PVM` du DC (vérifié).
- Les drapeaux de sphères : GC 0x8003 → 0x10003, d'après De Rol Le.
- Le dégât réel : les puissances passent par les sondes DC de De Rol Le.
- L'effet du poison, de la confusion et de la paralysie sur le joueur DC.
- La fluidité pendant le rayon et avec neuf écrevisses.

À regarder d'abord : entrée, nage, charge, frappes, balles, rayon, écrevisses, bris de la coque, mort, puis une
deuxième partie dans la même session.

## 9. Essais Flycast (2026-12-20)

Vu : démo d'entrée, nages, écrevisses, balles, charge, pointes et poison, rayon, tentacules, nom « Barba Ray » au ciblage,
bris de la coque et d'une articulation, moitié des dégâts transmise au corps, mort par de vrais coups, démo de mort,
quai et téléporteur. Quand le boss est déjà vaincu, le quai est là d'emblée.

Deux défauts trouvés et corrigés :

- **Liens de `TObject`** : +8 est le précédent (celui du premier enfant est le dernier), +0xC le suivant (8C0330E4).
- **Plaques** : le GC coupe la peau des os 0x62.. et 0x19/0x1C. Ici, ces os fournissent des sommets à d'autres surfaces :
  les cacher donne des polygones géants. On cache les surfaces 1 + 2i et 2 + 2i, sans sommets. L'essai vérifie qu'aucun os
  n'est caché.

Reste à voir : sons, fluidité, console, Ultimate, dégâts par difficulté.
