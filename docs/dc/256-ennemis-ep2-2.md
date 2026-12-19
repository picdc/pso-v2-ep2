# 256 — Vrais ennemis de l'épisode II dans la Montagne (Z4, lot 2) (phase 154)

_2026-12-12. Spec : `specs/154-ennemis-ep2-2/`. Plan : `docs/00-plan.md` (Z4). Brouillon : `pso/scratch/p154/`
(`a/`, `b/` : lots ; `int/` : intégration). Outil : `tools/dc/zone154.py`. Extension : `ext/zone154/` +
`ext/enemy154a/` + `ext/enemy154b/`._

Légende : **mesuré** = lu sur les disques, dans l'image, dans le C décompilé, dans les 23 vidages RAM, ou exécuté
(qemu-sh4, relecture) ; **supposé** = déduit, non essayé en jeu. Ni Flycast ni Dolphin n'ont été lancés.

## Notes de détail

Cette note fusionne les deux notes de lot et décrit l'intégration. Les notes de lot restent, pour le détail des
classes (phases, slots, écarts ligne à ligne, essais qemu) :

- `docs/dc/256a-gibbon.md` : lot A, Ul / Zol Gibbon (0xD7), Gibbles (0xD8) ;
- `docs/dc/256b-merillia-gee-berill.md` : lot B, Merillia / Meriltas (0xD5), Gee (0xD9), Sinow Berill / Spigell (0xD4).

Raison : les sources (`ext/enemy154a/*.cpp`, `ext/enemy154b/*.cpp`) et les outils des lots y renvoient. Leurs
§ « RAM son » et « Démo » sont remplacés par les §5 à §7 ci-dessous (voir l'avertissement en tête de chaque note).

## En bref

- **Ennemis (mesuré sur le GDI relu).** Les 69 ennemis du jeu GC hors ligne `map_jungle04_00_00_off` sont à
  leur vrai type, paramètres GC gardés : 26 Ul Gibbon, 26 Zol Gibbon, 6 Merillia, 4 Meriltas, 4 Gee, 2 Sinow
  Berill, 1 Gibbles. Aucun ennemi de l'épisode I. Objets et événements de la phase 152 inchangés.
- **Extension (mesuré).** Une table de création commune (`ext/zone154/zone154.cpp`), les deux lots liés,
  BattleParam GC des deux lots. 98 560 octets chargés + 2 560 de bss sur 523 264 (marge 422 144).
- **Dolmolm** retiré de la zone 0x12 (code, sons, BML). Il reste à la zone 16 (`tools/dc/enemy145.py`).
- **RAM son (mesuré).** Le haut de la RAM son n'est **pas** libre : 5 anneaux de flux ADX de 0x4000 occupent
  0x1EBEC0..0x1FFFC0 (C décompilé du SDK + 23 vidages). Les démos des lots finissaient dessus (A 0x1FECA0,
  B 0x1F9D60). MLT commune : les sons des ennemis de l'épisode I du Temple sont remplacés par un muet partagé ;
  fin AICA **0x172040**, marge **499 328 octets** sous le premier anneau. Sons à 11 025 Hz, aucun coupé.
- **Budget (mesuré, modèle de docs/11).** Tas 3 577 082 (marge 149 748 avec la réserve de l'extension) ;
  VRAM 2 280 816 (marge 671 200) ; objets ≤ 106 720 dans `obj_heap` (pire cas).
- **GDI** : `pso/scratch/p154/gdi/disc.gdi`, piste 3 sha1 `6cbffc192fd60db0fdfe980e5cc47ba69564dd91`
  (deux constructions, mêmes sha1). Essai Flycast et console : l'utilisateur (§8).
- **Compatibilité (mesuré).** `../scratch/p150/verify.sh` : toutes les images d'avant identiques (§9).

## 1. Classes (résumé des lots)

| Type | Ennemi | Parent DC (vtable copiée) | Objet DC | Code (.text + données + .bss) |
|---|---|---|---|---|
| 0xD7 | Ul Gibbon (`param6` 0), Zol Gibbon (1) | `TObjEneDD_ST`, loup 8C26E120 | 0x520 | `gibbon.cpp` 21 600 + 735 + 508 |
| 0xD8 | Gibbles | `TObjEnemy` sous `TObjControl`, Delsaber 8C271854 | 0x410 | `gibbles.cpp` 17 764 + 590 + 408 |
| 0xD5 | Merillia (0), Meriltas (1) | `TObjEnePackBase` 8C272D20 | 0x400 | `merillia.cpp` 8 416 + 948 + 476 |
| 0xD9 | Gee | `TObjEneDD_ST`, Canadine 8C270A44 | 0x4AC | `gee.cpp` 19 756 + 696 + 596 |
| 0xD4 | Sinow Berill (0), Sinow Spigell (`param6` > 0) | `TObjEneDD_ST`, Sinow Beat 8C272A00 | 0x468 | `berill.cpp` 17 168 + 759 + 564 |

- Tailles : objets de la liaison de l'intégration (`-O4`). Toutes les phases GC portées (lots, §2 de chaque note).
- **Mesuré (qemu-sh4)** : lot A 35/35 cas ; lot B Merillia 40/40, Gee 30/30, Berill 36/36.
- Noms : slot 13 propre à chaque classe (« Ul Gibbon »… « Sinow Spigell »). Aucun id de texte.
- Butin : indices `rt` DC voisins (lot A : loup 7/8, Delsaber 30 ; lot B : 0x0D, 0x0E, 0x1C, 0x1A, 0x1B).

### Écarts au GC (principaux ; liste complète dans 256a §3 et 256b §2)

| Ennemi | Écart | Raison |
|---|---|---|
| tous | pas d'éclaboussures d'eau, pas de modèle « low » | pas d'eau ici ; pas d'écran partagé sur DC |
| Gibbon | un seul son de pas | quota de 16 sons par lot |
| Gibbles | aura d'étourdissement sans effet ; formule de garde du Delsaber DC | pas de particule DC ; **supposé** proche |
| Merillia | son GC 0x3B205 (début de fuite) remplacé par 0x3B201 | quota |
| Gee | sons en boucle 0x3A914, 0x3BC16 omis ; boîte de l'aiguille aux drapeaux DC du Garanz | quota ; drapeaux GC sans équivalent |
| Sinow Berill | pas de réfraction ni de traînée ; son 0x3A838 = 0x3AA37 ; techniques depuis un point fixe | rendu GC seul ; quota |

## 2. Intégration (T003)

### 2.1 Table commune

`ext/zone154/zone154.cpp` :

| Table | Contenu |
|---|---|
| `ext154_enemy_create` | 6 entrées du Temple (8C2FA298, relues : identiques) + 0xD4 (4 enfants, comme la table GC 804991A8), 0xD5, 0xD7, 0xD8, 0xD9 |
| `ext154_enemy_assets` | 9 paires du Temple (8C2FA8A4, relues : identiques) + Berill, Merillia, Gibbon, Gibbles, Gee |

- L'entrée 18 de `enemy_create_tables` et `area_enemy_asset_lists` vise ces tables (copie de
  `ext/zone152/zones.json` faite par l'outil : deux mots changés, le reste identique).
- Les chargeurs des ennemis du Temple restent. Les ressources communes et `attack_probe` sont nécessaires. Les
  autres sont gardés par prudence : le Gibbles copie la vtable du Delsaber, le Sinow Berill celle du Sinow Beat.
  Coût et levier : §4.

### 2.2 Code de zone

- `tools/dc/zone154.py` copie `ext/zone152/zone152.cpp` en retirant le Dolmolm (déclarations, sons,
  `ext152_dolm_create`) et ses deux tables d'ennemis. Init, objets, carte, lumière et musique sont inchangés.
  Contrôle : plus aucun mot « dolm » ni `ext145` dans le code, plus aucun symbole du Dolmolm dans `ext.map`.
- Manifeste généré : cette copie + lumière GC + `gc_bp154a.cpp` + `gc_bp154b.cpp` (générés du
  `BattleParamEntry_lab.dat` GC), le mot de la musique (`8C336874`, hook de `ext/zone152/core.json`) et
  `ext/zone154/core.json` (table commune + `ext/enemy154a/core.json` + `ext/enemy154b/core.json`).
- `ext/zone154/ext.json` : les deux lots et la table, fiches DC (`bp_dc.cpp`), sans branchement. Liaison seule :
  88 992 octets chargés (mesuré, `tools/dc/extension.py`).

### 2.3 Dolmolm

Le Dolmolm (0xDD, phase 145) ne remplace plus rien : les Merillia sont là. Il n'est pas dans le jeu GC de
`jungle04` (type absent du placement). Il reste utile à la **zone 16** (Vaisseau, `tools/dc/enemy145.py`,
`ext/enemy145/`), image indépendante. Retirés de la zone 0x12 : son code (`dolmolm.cpp`, `move_dc.cpp` ou la table
de mouvement), ses 6 sons (0x30044..0x30049), `/PSO/ZONE145_DOLM.BML` (absent du GDI : contrôlé).

### 2.4 Quête

- Quête hors ligne « Ep.II foes of zone 0x12 » (`zone154`, entrée de menu `quest15`, mécanique de la phase 152).
  Étage 0 = ville + téléporteur de zone ; étage 0x11 → zone 0x12 ; sortie au téléporteur GC de la salle 1.
- Ennemis : type, enfants (0 partout), salle, vague, position, rotation, `param1..7` du GC gardés. Remis à zéro :
  drapeaux, index, id, pointeur. **Mesuré** sur le `.dat` relu : les 69 entrées égales au jeu GC sur ces champs.
- Hauteur : posés au sol s'ils en sont à plus de 10 (aucun ne l'est), sauf les **Gee** : hauteur GC gardée (ils
  volent ; salle 3 : y 15,3 ; salle 5 : 124,9, 154,0, 120,4).
- Objets : 112, comme la phase 152 (une boîte sans sol DC retirée en salle 6). Événements : 29, identiques.

## 3. Contrôles (mesurés, sans émulateur)

| Contrôle | Résultat |
|---|---|
| `zone154.py selftest` (sans disque : fiches DC, lumière du Temple) | tables relues, qemu-sh4 : OK |
| tables relues contre l'image | objets 46 + 2 ; ennemis 6 + 5 ; ressources 9 + 5 ; paires de carte ; `jungle.adx` ; tables de combat GC |
| qemu-sh4 des fonctions de zone | zones 0..0x11 identiques au relink A ; zone 0x12 : tampon 0xE0000, paires, butin, `remap_enemy_effect_se` = 0x30043 |
| `enemy154a.py --selftest`, `enemy154b.py --selftest`, `zone152.py selftest` | 35/35 ; 40/40, 30/30, 36/36 ; OK |
| GDI relu | secteurs, ISO ; 1 713 fichiers identiques au CDI, 6 modifiés (DP_ADDRESS.JPN, 5 menus), 21 ajoutés, tous relus identiques ; paquet et 58 mots posés conformes |
| quête relue | script 47 instructions connues, 2 `map_designate_ex` ; `.dat` : 69 ennemis (D4×2, D5×10, D7×52, D8×1, D9×4) égaux au GC ; menus |
| `SE_JUNGLE.MLT` relue | 112 entrées en banque 3 ; banques 0, 1, 2, 4, 5 identiques à l'octet à `SE_DUEL02.MLT` ; fin AICA 0x172040 |
| reproductibilité | deux constructions : mêmes sha1, même rapport |

## 4. Budget de la zone complète (mesuré, modèle de `docs/11-etude-ram.md`)

| | Valeur | Budget (docs/11) | Marge |
|---|---:|---:|---:|
| tas : carte 715 808 + tampon `d.rel` 917 536 + GSL du Temple 1 244 842 + 5 familles 698 896 | 3 577 082 | 3 726 830 (avec réserve) | **149 748** |
| idem, petits blocs hors modèle (tables de points du Gibbles 2 016, 5 `TBinModel`) | + 7 616 | | 142 132 |
| pointe de chargement (carte + tampon + `d.rel` lu) | 2 249 408 | 3 726 830 | — |
| VRAM : carte 695 184 + GSL 1 263 792 + 5 familles 321 840 | 2 280 816 | 2 952 016 | **671 200** |
| objets (`obj_heap`), pire cas : 69 vivants | 106 720 | 213 960 libres (plus bas des vidages) | 107 240 |
| extension : code et données des deux lots, table, zone | 98 560 + bss 2 560 | 523 264 | 422 144 |
| RAM son : fin de `SE_JUNGLE.MLT` | 0x172040 | 0x1EBEC0 (premier anneau ADX) | **499 328** |

Par famille (tas / VRAM, BML décompressés) : Gibbon 202 092 / 73 792 ; Gibbles 209 176 / 43 056 ; Merillia
128 100 / 73 792 ; Gee 33 720 / 20 512 ; Sinow Berill 125 808 / 110 688.

Extension par lot (objets de la liaison) : lot A 44 889 octets (dont table GC 3 284), lot B 52 871 (dont table GC
3 284), zone 1 462, tables déplacées 1 540. Estimation de docs/11 §3.4 : ~64 000 octets SH-4 pour les 39 classes
d'ennemis Ep2 ; ces 5 classes en font déjà 84 000 (.text) : l'estimation était basse (**mesuré**), l'extension
reste à 19 % de sa place.

- **Supposé** : objets créés par vagues, rarement les 69 à la fois. `obj_heap` libre mesuré en ligne seulement.
- **Levier de tas (supposé)** : la GSL du Temple a 7 fichiers aux noms des ennemis de l'épisode I (tas 906 268,
  VRAM 527 344), chargés par leurs chargeurs sans être placés. Les retirer des ressources (§2.1) les libérerait,
  si aucun slot copié (Delsaber, Sinow Beat) ne les lit. À mesurer par un vidage avant de s'en servir.
- Comparaison avec docs/11 §4.3 (jungle04, GSL GC convertie entière) : 3,31 Mo estimés, 3,58 Mo ici. L'écart vient
  de la GSL du Temple gardée (1,24 Mo) en plus des 5 familles (0,70 Mo).

## 5. RAM son (T003, point dur)

### 5.1 Où la RAM son est libre (mesuré)

- Une zone charge **une** MLT entière à partir de 0x18000 (pilote `MANATEE.DRV` dessous ; docs/10 §2).
- Flux ADX : `snd_adxt_init` (8C10052C) crée deux poignées ADXT de musique (2 voies) et une d'effets (1 voie).
  Chaque voie ouvre un port PSTM du SDK (`mwSndOpenPort`, 8C36162A, `sg_mw`) : tampon AICA de 0x4000 octets à
  **0x200000 − (16 − n) × 0x4040**, `n` pris dans `mwg_snd_buf` (8C550D18, 8 numéros, de 15 vers 8, au premier
  libre ; `mwSndBufInit` 8C361580, `mwSndBufCreate` 8C3615A6). Ce sont des faits lus dans le C décompilé du SDK.
- **23 vidages sur 23** : numéros 15 à 11 pris, 10 à 8 libres ; `mwg_sb_obj` (8C550D58) : musique 0 →
  0x1FBFC0 et 0x1F7F80, musique 1 → 0x1F3F40 et 0x1EFF00, effets → 0x1EBEC0.
- Donc **0x1EBEC0..0x1FFFC0 est pris par les anneaux** pendant tout le jeu. La plus haute MLT du disque finit à
  0x1EBCA0 (`SE_BOSS04`), 544 octets dessous : Sega a rangé ses banques sous les anneaux.
- Conséquence : la place d'une MLT de zone s'arrête à **0x1EBEC0**, pas à 0x200000 (docs/10 §6 et docs/11 §2.7 le
  supposaient libre ; corrigé dans ces deux docs). Une MLT qui déborde est écrasée par la musique en cours de jeu
  (et l'écrase au chargement). **Supposé** : sons de la fin de la banque 5 (communs) abîmés, musique perturbée.
- Phase 152 (`SE_JUNGLE.MLT` 0x1F08A0) et démos des lots (0x1FECA0, 0x1F9D60) débordent : 18 912, 77 280 et
  56 992 octets. Leurs GDI ne sont pas à essayer pour le son ; la phase 154 les remplace.

### 5.2 Avant / après

| MLT | Fin AICA | Marge sous 0x200000 | Marge sous 0x1EBEC0 |
|---|---:|---:|---:|
| `SE_DUEL02.MLT` (Temple, base) | 0x1EB280 | 85 376 | 3 136 |
| phase 152 (Temple + Dolmolm) | 0x1F08A0 | 63 328 | −18 912 |
| démo lot A (152 + 6 muets + 16 sons, 3 coupés) | 0x1FECA0 | 4 960 | −77 280 |
| démo lot B (Temple + 28 copies + 16 sons) | 0x1F9D60 | 25 248 | −56 992 |
| A + B ajoutés tels quels (estimé) | ≈ 0x20CF10 | ≈ −53 000 | ≈ −135 000 |
| **phase 154, MLT commune** | **0x172040** | **581 568** | **499 328** |

### 5.3 Ce qui a été retiré

- Banque 3 du Temple : 68 entrées, 58 échantillons. **Mesuré** (C décompilé DC) : les entrées 0x00..0x42 ne sont
  jouées que par les ennemis de l'épisode I (Hildebear, Grass Assassin, Evil Shark, Sinow Beat, Delsaber, Chaos
  Bringer, et ceux du Vaisseau) via `remap_enemy_se_id` (table 8C34C420 : décalages +0, +21, +26, +49…), et par
  des boss. Aucun objet de la zone (boîtes, téléporteurs, barrières, mines, `TObjRoomId`) ne joue la banque 3.
- **Mesuré** : aucun slot gardé des vtables copiées (loup, Delsaber, PackBase, Canadine, Sinow Beat), ni leurs
  appelés directs, ne joue un son de la banque 3. Les fonctions du jeu appelées par les classes ne jouent que
  0x30043 (`remap_enemy_effect_se`, apparition des ennemis) dans les zones 0x10..0x12. Script :
  `pso/scratch/p154/int/py/se_users.py` (hors dépôt, lit le C décompilé).
- Donc : 0x00..0x42 et 0x44..0x4F → **un échantillon muet partagé** (32 échantillons, 16 octets ; entrées gardées
  pour les numéros). 0x43 gardée à l'octet (SOSP et échantillon). 623 472 octets d'échantillons libérés.
- Lots : 0x50..0x5F (A), 0x60..0x6F (B), sons GC du jeu 12 à 11 025 Hz, modèle SOSP 3:16 de `SE_DUEL02` (celui
  des deux lots). Les trois sons coupés du lot A (16 000 échantillons) sont **entiers** maintenant : 0x3005C
  35 805, 0x3005D 16 584, 0x3005E 17 550 échantillons. Banque 3 : 636 896 → 140 704 octets (lot A 68 688, lot B
  58 212).
- **Supposé** : la marge permettrait 22 050 Hz (≈ +127 Ko), sauf 0x3005C (plus de 65 535 échantillons). Non fait :
  les lots ont choisi 11 025 Hz, comme le Dolmolm.

## 6. Données converties (à la construction)

| Source GC (`gsl_jungle04.gsl`) | DC | Octets |
|---|---|---:|
| `bm_ene_bm5_gibon_u.bml` | `/PSO/ZONE154A_GIBON.BML` | 167 584 |
| `bm_ene_gibbles.bml` | `/PSO/ZONE154A_GIBB.BML` | 134 080 |
| `bm_ene_re8_merill_lia.bml` | `/PSO/ZONE154B_MERIL.BML` | 134 304 |
| `bm_ene_me1_gee.bml` | `/PSO/ZONE154B_GEE.BML` | 38 048 |
| `bm_ene_me3_stelthshinowa.bml` | `/PSO/ZONE154B_BERIL.BML` | 157 984 |
| `BattleParamEntry_lab.dat` | `gc_bp154a.cpp` (0x3B..0x3F), `gc_bp154b.cpp` (4B..4F, 07, 06, 13…) | 3 280 + 3 280 |
| `sound.bin` + `PsoV3.dol`, jeu 12 | banque 3 de `/PSO/SE_JUNGLE.MLT` | 1 352 000 (fichier) |

PV / EXP en normal (BattleParam GC, mesuré) : Ul Gibbon 225 / 12, Zol Gibbon 400 / 15, Gibbles 1 000 / 52,
Merillia 170 / 11, Meriltas 341 / 13, Gee 119 / 10, Sinow Berill 354 / 19, Sinow Spigell 475 / 21.

## 7. Procédure

```
decomp/tools/relink.sh
python3 -I tools/dc/zone154.py selftest --work ../scratch/p154/int/st
python3 -I tools/dc/zone154.py build --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
    --gc-files disc/extract/files --gdi ../scratch/p154/gdi --work ../scratch/p154/int/work
```

Quelques minutes (essais qemu des deux lots, conversions, GDI). Rapport : `WORK/REPORT.txt`.
GDI : `pso/scratch/p154/gdi/` (`SHA1SUMS`) : disc.gdi `9d50b816…`, track01 `12878ce7…`, track02 `aa64beff…`,
track03 `6cbffc192fd60db0fdfe980e5cc47ba69564dd91`. Les GDI de démo des lots (`p154/a/gdi`, `p154/b/gdi`) ont été
supprimés (leurs sha1 sont gardés dans `p154/int/demo-lots-SHA1SUMS.txt`).

## 8. Essai (T005, utilisateur)

_Les défauts ci-dessous sont corrigés en phase 161 (`264-montagne-corrigee.md`)._

1. Flycast (puis console) sur `pso/scratch/p154/gdi/disc.gdi`. Hors ligne, Quête → « Ep.II foes of zone 0x12 ».
2. Téléporteur près de la porte des Telepipes (salle 10 de la ville). Attendu : la Montagne GC, musique de la
   Jungle, joueurs en salle 9.
3. Par famille, regarder :
   - **Ul / Zol Gibbon** : apparition (saut ou fondu), cris, errance en groupe autour du chef (Zol), saut
     d'attaque, sorts (Foie, Barta, Zonde ; en Ultimate Megid du chef, Gi-Zonde des membres), rage des membres à la
     mort du chef, sons de pas, cri, mort.
   - **Gibbles** (salle de fin) : chute d'apparition et onde, trois coups, coup fort, saut vers la cible, garde
     qui se vide, recul, mort (s'enfonce).
   - **Merillia / Meriltas** : sortie de terre, spores (poison), s'enfouir et guetter, fuite, couleurs des deux
     variantes.
   - **Gee** (4, en l'air) : vol stable à sa hauteur, tir d'aiguilles, dard (lenteur), mort en morceaux.
   - **Sinow Berill** (2) : invisibilité, chute du plafond, coupe, techniques (Resta, Shifta, Deband, Gi / Ra
     Foie), téléportation, couleur des yeux.
   - Pour tous : nom au viseur, dégâts et PV (tableau §6), objets lâchés, expérience, Ultimate (lumière 0x4A).
4. **Son** : chaque famille a ses sons ; la musique ne doit pas grésiller ; les sons communs (menus, coups des
   joueurs) intacts. Un son muet d'ennemi de l'épisode I serait normal (aucun n'est placé).
5. Atteindre le téléporteur de la salle 1 : retour à la ville, 1 000 Meseta.

### Premier essai en jeu (2026-12-19, Flycast, écran virtuel, par l'agent)

Outils et captures : `pso/scratch/p159/flycast/` (`pso.py`, `boite.py`, `quete.sh`, `montagne.sh`) et `pso/scratch/p154/essai/`.
Mode Normal, hors ligne, HUmar niveau 200. **L'image telle quelle plante** ; la suite est vue avec deux contournements
écrits en mémoire (défauts 1 et 3), pas dans l'image.

**Vu et correct** : quête au comptoir, téléporteur aller et retour, carte, radar, portes laser ; les cinq familles
présentes, texturées, animées ; vagues ; expérience ; dégâts reçus (Gibbon, Gee, Gibbles, sorts) ; Foie, Barta et gel ;
vol du Gee ; transparence du Berill. Plus de 4 minutes de combat sans plantage avec les contournements.

**Défauts (mesurés)** :

1. **Plantage dès qu'une boîte est dessinée.** `TOContainerAncient_load_assets` (8C1E42A0) prend le modèle du Temple si
   la zone vaut exactement 17 (`cmp/eq #17`, 8C1E4326). En zone 0x12 il cherche `bm_o_container_ancient.bml`, absent de
   `GSL_VERSUS02.GSL` : modèle nul, saut à 0x3E99999A, redémarrage. Trois fois sur trois. Essai : 17 -> 18 en mémoire,
   boîtes correctes, plus de plantage.
2. **Tampon de sommets translucides trop petit.** 0xB0000 octets (`njInitVertexBuffer`, 0x2C000 x 4). Le décor en demande
   jusqu'à 0xCB480 (mesuré) : interface, sabre et morceaux d'ennemis disparaissent selon la caméra. Les sommets
   écrasent aussi 5 120 octets du tas après la fin du tampon (8CEC47A0). Non corrigé. Risque annoncé par `docs/11` §5.3.
3. **Les Merillias ne se réveillent pas.** `player_update_floor` (8C02C100) range la **zone** (0x12) dans le champ étage
   du joueur (+0x37C) ; `entity_find_nearest_player_in_view` et `meril_player_on_floor` le comparent à l'**étage**
   (0x11). Elles restent en phase 12. Essai : champ forcé à 0x11, réveil immédiat, attaque, mort. Autres fonctions
   touchées : à inventorier (**supposé**).
4. **Mauvais noms au viseur.** Savage Wolf (Gibbon), Poison Lily (Merillia), Delsaber (Gibbles), Sinow Beat (Berill).
   La fenêtre lit `get_enemy_name_text(+0x38C)`, l'indice de butin, et non le slot 13.
5. Texte : « Mounta/in » coupé dans la description ; téléporteur nommé « PALACE ».

**Pas vu** : sons (sortie audio coupée), Ultimate, récompense de fin, jeu en ligne, console.

### Adresses (mesurées sur cette construction, reproductible)

| Adresse | Contenu |
|---|---|
| `8C45C904` | étage courant (0x11 dans la Montagne) |
| `8C4F2450 + 0x11 × 12` | `quest_floor_maps[0x11]` (0x12, 0, …) |
| `8CF80000` | `ext152_area_init` |
| `8CF80924`, `8CF86944` | `ext154a_gibbon_create`, `ext154a_gibbles_create` |
| `8CF8A050`, `8CF8CB4C`, `8CF914D0` | `ext154b_merillia_create`, `_gee_create`, `_berill_create` |
| `8CF94E38`, `8CF95B0C` | tables de combat GC des lots A et B |
| `8CF96C30`, `8CF96CC8` | `enemy_create_tables` et `area_enemy_asset_lists` déplacées (entrée 18 → ci-dessous) |
| `8CF9741C`, `8CF974DC` | `ext154_enemy_create`, `ext154_enemy_assets` |
| `8CF98100..8CF98B00` | bss de l'extension (vtables copiées des 5 classes) |
| `8C550D18`, `8C550D58` | anneaux ADX : `mwg_snd_buf` (5 pris), `mwg_sb_obj` (adresses AICA) |
| RAM son `0x18000..0x172040` | `SE_JUNGLE.MLT` ; `0x172040..0x1EBEC0` libre ; `0x1EBEC0..0x1FFFC0` anneaux |

Le tas libre et `obj_heap` se lisent comme en phase 148 (`docs/dc/253`, `tools/study/dc_heap.py`).

## 9. Compatibilité

- Aucun outil existant modifié : `zone154.py` importe `zone152.py`, `enemy154a.py`, `enemy154b.py` et copie
  `zone152.cpp` dans son dossier de travail. `tools/convert/` et pso-v2-decomp inchangés.
- **Mesuré** : `../scratch/p150/verify.sh` : zone144 `61f58180…`, enemy145 `4eb2cd8f…`, weapon146 `5c62518f…`,
  space147 `8e46096c…`, zones148 `20496674…`, GDI de base `b7a56546…`, GDI de démonstration `0a84b6ea…`,
  zone152 `ab55a6e1…` : **identiques**.
