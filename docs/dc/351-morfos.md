# 351 — Phase 231 : le Morfos dans les Fonds marins bas

_2026-12-21. Après les phases 230 (Lieux, Dolmolm) et 215 (Objets, Sinow Zoa et Deldepth). Spec : `specs/231-morfos/`._

## Résultat dans le jeu (Flycast)

- Le Morfos (0xDE) est placé au bas (variantes 21 et 22), seul étage où le GC en a. Chargé là seulement.
- Vu : vague 1 de la salle 20 (2 Morfos), puis vague 2 (1 Morfos et 3 Dolmolm) une fois la première vidée, comme sur GC.
  Les Morfos mobiles marchent ; celui de la vague 2 a param6 = 1 dans le jeu hors ligne : il reste fixe, comme prévu.
  Un Dolmolm marche vers le joueur et attaque ; les autres attendent au repos, le joueur loin.

| Étage | Tas libre, toutes familles chargées | Plus grand bloc |
|---|---:|---:|
| 10, haut (variante 19) : Dolmolm, Sinow Zoa, Deldepth | 405 824 | 386 208 |
| 11, bas (variante 21) : Dolmolm, Sinow Zoa, Morfos | 240 480 | 220 864 |

Coût du Morfos au bas : 79 456 octets (modèle : tas 78 648, VRAM 76 384). Règle de la coordination : au moins 150 Ko libres
par étage, budget compté par étage. Rien à réduire.

## Montage

- **Classe** : `ext/enemy231` (réécriture d'après `PsoV3.dol`, parent DC `TObjEneDD_ST`), outil `tools/dc/enemy231.py`,
  essai `tests/test_enemy231.py` (32 cas sous qemu-sh4). Notes complètes de la réécriture ci-dessous (section « Classe »).
- **`ext/zone231`** : `ext231_area_init` appelle `ext215_area_init` (Objets, qui appelle la 230 puis la 199), puis charge
  le Morfos sur les variantes 21 et 22 ; la libération fait l'inverse. `area_table` vise `ext231_area_init` et
  `ext231_area_release`.
- **Table commune** : 0xDE → `ext231_morfos_create` ; `zone199.LATER` perd 0xDE.
- **Modèle** : `/PSO/ZONE231_MORF.BML` (113 888 octets) ; tables de particules GC `gc_data231.cpp`, générées au build.
- **Sons** : six sons GC (jeu 16) dans `SE_TOWER.MLT`, banque 3, 0x66..0x6B. Fin AICA 0x1DFAA0 (limite 0x1EBEC0).

### Partage des numéros muets de `SE_TOWER.MLT` (banque 3), accord de la coordination

| Numéros | Qui |
|---|---|
| 0x60..0x65 | Dolmolm (230) |
| 0x66..0x6F | Morfos (231 : 0x66..0x6B pris) |
| 0x50..0x56 | Objets (215) ; banque 4 : 0x40024..0x40027 |
| 0x57, 0x75 | libres |

## Place

Extension : paquet 322 368 octets (+ bss 29 632) avec les phases 215 et 231 ; classe du Morfos 15 616 octets (tables GC
comprises). Aucun mot de plus. Dossier `/PSO/EP2` : 265 entrées sur 384. Plus tard (pas urgent) : code du Dolmolm et du
Morfos en module, comme la 215.

## Tests

`tests/test_zone231.py` (sons, chaîne d'init, placements) ; suite : 657 tests, 0 échec, 17 sautés ; `tests/test_enemy231.py` (essai de la classe).

## Classe (notes de la réécriture)

### Comportement

**Parent DC : `TObjEneDD_ST`**, comme le Gibbon et le Recobox.

| Phase | Rôle |
|---:|---|
| 0, 1 | départ, apparition en fondu (corps et mur) |
| 2 | caché au point de départ ; réapparaît si une cible est à moins de 400 |
| 3 | charge : les textures défilent de plus en plus vite (24 images), intouchable |
| 4 | marche par pas vers la cible ; au 2e pas, cible dans un cône de 15° devant : tir. Près (≤ 30) : bras ou tir (30 %) |
| 5 | coup de bras (image 8), puis 50 images d'attente |
| 6 | se retourne (le tir part du dos), deux salves séparées de `shot_wait`, puis se remet face |
| 7 | seul 60 images : s'efface, puis phase 2 |
| 8 | tour sur place : aucune phase n'y mène, comme sur GC |
| 9 | toupie : `spin_frames` images à tourner, puis 4 tirs (5 en Very Hard et Ultimate) en tournant |
| 10 | recul (coup dans le dos) |
| 11 | mort : éclair rouge, éclat, fondu, tache sombre |

- Ultimate : en phase 4 il ne marche pas ; il suit la cible des yeux et tire dès qu'un joueur est devant.
- Coup de face : pas de recul. Sous la moitié des PV, il peut dresser le mur, ou partir en toupie.
- Mur dressé : les coups physiques de face sont arrêtés (étincelles). Un coup dans le dos le brise.
- Le tir traverse : il touche chaque image où un joueur est à moins de 1.5 × vitesse. Il s'éteint à 500 ou au mur.

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV / ATP / DFP / EXP | 320 / 411 / 210 / 25 | 816 / 813 / 364 / 76 | 1198 / 1164 / 546 / 135 | 4660 / 3028 / 990 / 450 |
| Tir : vitesse / puissance | 7 / 210 | 8 / 770 | 9 / 1090 | 10 / 1800 |
| Virage lent / rapide | 500 / 3000 | 600 / 3500 | 700 / 4000 | 800 / 5000 |
| Attente entre salves, toupie (images) | 120 | 90 | 60 | 60 |

Valeurs du disque GC (entrée 0x40), hors ligne.

### Sons

Jeu de sons 16 (Fonds marins). Les six ids s'y trouvent (mesuré). Pas d'ajout à l'octet bas.

| DC | GC | Rôle |
|---|---|---|
| `SE_BASE` + 0 | 0x4003A823 | marche (images 4 et 20) |
| + 1 | 0x4003A725 | coup de bras |
| + 2 | 0x4003A528 | se retourne pour tirer |
| + 3 | 0x4003AD24 | tir |
| + 4 | 0x4003A626 | mort |
| + 5 | 0x4003A830 | éclatement |

`SE_BASE` = 0x30066 dans `morfos.cpp`.

### Défilement des textures

- Texture 2 du premier fils du corps (U) et texture 0 du mur (V, moitié). Une fois par image pour tous les Morfos.
- Le GC enlève les bornes U/V de la texture, puis ajoute à chaque sommet de la bande qui suit.
- Vérifié par l'outil sur le modèle DC converti : TID 0x3408 puis bande 0x41 (UVN), sans drapeaux.

### Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| Tir | `TObjColli` (0xFC), bloc « suit le sol » jamais actif | `TObject` simple, sans ce bloc |
| Fondus de caméra | quatre, un par vue | un |
| Modèle allégé (écran partagé) | chargé | non |
| Reflet dans l'eau, deux passes de rendu annexes | présents | non repris |
| Lumière simple | posée autour du seul corps | autour du corps et du mur |
| Rendu du mode édition | présent | rien |
| Inscription au registre 802D6974 | présente | non reprise |
| Particules 0x212..0x21A | entrées a29 | table GC générée ; sans elle : 0xF7, 0xEE, 0x00, 0x01 du DC |

### Fidèle mais surprenant

- En toupie, le GC vise la cible courante pour chaque joueur de la salle, pas ce joueur. Gardé.
- Phase 8 jamais demandée. Gardée.
- Le tir touche à chaque image du contact (il traverse).

### Supposé, à vérifier en jeu

- Attribut « eau » du sol DC = 4 (GC 0x4000) : pas d'ombre sur l'eau.
- Liste de tâches du tir : `tl_06`.
- `set_fade_frames` du fondu additif prend un entier, comme celui du fondu couleur-alpha.
- Aspect des particules, du mur, de l'éclair de mort ; volume des sons.
- Jeu en ligne : rien n'a été essayé.
