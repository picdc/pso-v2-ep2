# 288 — Gol Dragon sur le DC (phase 174, lot A)

_2026-12-20. Classe GC `TBoss8Dragon` (type 0xCC, création 802FCE04) et ses objets. Code : `ext/enemy174/`. Outil :
`tools/dc/enemy174.py`. Test : `tests/test_enemy174.py`. Brouillon : `pso/scratch/p174/a/`. L'arène est au lot B
(`ext/arena174/`)._

## 1. En bref

- Réécriture C++. Les formes suivent la source DC du Dragon (`TBoss1Dragon`, prouvée) ; le comportement suit `PsoV3.dol`.
  Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 41/41 cas sous qemu-sh4 avec de fausses tables, 41/41 sans table (repli), 41/41 avec les données du
  disque. L'essai simule seize combats (quatre par difficulté), jusqu'à la mort. Liaison seule : OK.
- **Essayé dans Flycast** (§ 9). Pas sur console ; aucun son écouté.
- Le Dragon d'origine reste intact : aucune de ses fonctions n'est appelée, aucune de ses données n'est écrite.

## 2. Intégration

Inclure `ext/enemy174/core.json` et le `gc_data174.cpp` généré (il remplace `bp_dc.cpp`). `ext174_arena_pillar_hit`
vient de `ext/arena174`.

| Table | Ligne à ajouter |
|---|---|
| création | type 0xCC → `ext174_dragon_create` |
| ressources | `ext174_dragon_load_assets`, `ext174_dragon_release_assets` |

- Fichier disque : `/PSO/ZONE174_GOLDRAGON.BML`.
- **`goldeath.adx`** : cri de mort, à mettre sur le disque. Il n'existe que côté GC. `DRADEATH.ADX` et `DRAROAR.ADX`
  sont déjà sur le disque DC.
- Sons : 15 entrées de plus dans la banque 3 de la MLT de la zone (`add_sounds(m, gc, say, first)`). Premier numéro : 0x20.
  Pour le changer, changer aussi `EXT174_SE` dans `enemy174.h`.
- Particules : 21 entrées GC, dans une table propre au lot. Aucun numéro n'est pris dans la table du jeu.
- Sans le BML, la création rend 0 (cas 1).
- `load_assets` cache le HUD et le radar. La fin de la démo d'entrée les rend.

```
python3 -I tools/dc/enemy174.py --selftest DIR
python3 -I tools/dc/enemy174.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x20]]
python3 tests/run.py test_enemy174
```

## 3. Comportement

Parent DC : `TObjEneDD_ST` (vtable 8C26DB1C). Le boss suit deux scripts, les mêmes à toutes les difficultés. Le premier
vaut jusqu'au palier de PV (60 % en Normal et Hard, 50 % ensuite). Il rugit alors, et passe au second.

- **Premier script** : souffle, effacement en marchant, effacement en volant, souffle, envol, vol, barrage, atterrissage.
- **Second script** : vol, plongeon, **copies**, sortie du sol, puis les mêmes attaques dans un autre ordre.
- **Copies** : une en Normal et Hard, deux ensuite. Le boss attend sous terre la fin des précédentes, puis tous
  ressortent d'un cercle de rayon 320. Une copie suit son propre script, puis disparaît. À zéro PV, elle disparaît aussi.
- **Élément** : feu, glace ou foudre, tiré à chaque action. Il change les particules et le genre des coups.

| Phase | Rôle | Phase | Rôle |
|---|---|---|---|
| 2 | marche | 21, 23 | mort (démo), fondu final |
| 3 | souffle | 22 | fin d'une copie |
| 4 | coup de queue | 30 | démo d'entrée |
| 5, 6, 8 | envol, vol, atterrissage | 35 | barrage : quarante boules |
| 11, 12 | atterrissage avant le palier, avant la mort | 39, 40 | s'efface et revient en marchant |
| 13 | rugissement du palier | 41, 42 | s'efface et revient en volant |
| 15 | plongeon | 43 | attente et création des copies |
| 19 | sortie du sol | | |

**La queue (phase 4) n'est dans aucun script.** Sur GC, seul le pilotage l'envoie. Elle est écrite et essayée, mais le
combat ne la joue pas. Pour l'ajouter : mettre 4 dans un script de `goldragon.cpp`.

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV | 4800 | 5900 | 8900 | 9900 |
| PV d'une copie | 900 | 1200 | 1500 | 1800 |
| ATP | 250 | 790 | 1300 | 1890 |
| Expérience | 880 | 2700 | 8100 | 15900 |
| Souffle | 210 | 850 | 1300 | 2040 |
| Boule | 180 | 710 | 1120 | 1360 |

| Objet GC | Ici |
|---|---|
| EffBreath, EffBullet, EffTail | `GdBreath`, `GdBullet`, `GdTail` (goldragon_fx.cpp) |
| TBoss8DragonDemo | `GdDemo` : elle n'appelle rien de l'arène |
| copies | le même `Gol`, drapeau `GF_COPY` |
| TBoss8DragonColli, _C | omis (§ 4) |

## 4. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| phases jamais atteintes | 1, 7, 9, 10, 14, 16 à 18, 24 à 29, 36 à 38 : pilotage, ou sans appel | omises |
| `TBoss8DragonColli`, `_C` | ne servent qu'à la phase 9 (à terre) | omises |
| dix motions de ces phases | dans le BML | retirées : 315 968 octets de tas en moins |
| réseau | phases envoyées en 6xA8 | envoyées en 6x19 par le chef depuis la phase 365 (doc [563](563-gol-dragon-a-deux.md)) |
| points du corps quand il est invisible | dessin à blanc d'un arbre sans polygones | les derniers points suivent sa position |
| ombre | autre méthode, non reprise | modèle aplati à y = 2, comme le Dragon DC ; aucune pendant un fondu |
| fondu | un par joueur de l'écran partagé | un seul |
| caméra | demandée par la caméra | réglée par le boss à chaque image, comme Gal Gryphon |
| objet rare | ligne 0x4C | ligne 44 (Dragon) : 0x4C est hors de la table DC |
| portée de la marche, Normal et Hard | vitesse nulle : calcul invalide, la marche finit à 150 images | même effet, écrit exprès |
| gravité du barrage | lue en mémoire vive, valeur inconnue | −0,5 : celle du Dragon DC |

Gardé tel quel : après l'effacement en vol, le GC tire un point près de la cible mais ne s'en sert pas. Le boss se
repose donc là où il s'était envolé.

## 5. Sons

Jeu de sons GC 21. Les 15 sons se convertissent : **168 408 octets** de RAM son à 11 025 Hz (mesuré). Dans
`SE_BOSS01.MLT`, fin AICA : 0x1A43E0 avant, 0x1CD940 après.

| Id DC | Id GC | Rôle | Id DC | Id GC | Rôle |
|---|---|---|---|---|---|
| 0x30020 | 3A801 | pas | 0x30028 | 3AD07 | chute (mort) |
| 0x30021 | 3A804 | aile | 0x30029 | 3AD0E | atterrissage |
| 0x30022 | 3A803 | décollage | 0x3002A | 3AD0F | traverse le sol |
| 0x30023 | 3AD09 | queue | 0x3002B | 3B210 | plongeon, barrage |
| 0x30024 | 3B20B | départ d'une boule | 0x3002C | 3A315 | réapparition en marchant |
| 0x30025 | 3AD0C | impact d'une boule | 0x3002D | 3A814 | réapparition en vol |
| 0x30026 | 3AD0D | souffle, entretenu | 0x3002E | 3D013 | copie, entretenu |
| 0x30027 | 3AD06 | grognement | | | |

Les rôles viennent des appels lus dans le code. Les sons n'ont pas été écoutés.

## 6. Mémoire (mesuré ; tas et VRAM du BML selon le modèle de docs/11)

| | Octets |
|---|---:|
| Code et données chargés, avec les données GC | 40 832 |
| Code chargé sans données GC (`ext.json`) | 35 840 |
| bss | 1 536 |
| Tas du BML | 1 225 364 |
| VRAM du BML | 119 504 |
| RAM son | 168 408 |
| Boss à la création, avec sa queue (`INSTANCE`) | 3 144 (phase 365) |
| Pic du tas pendant les combats simulés | 13 944 (89 objets vivants) |

Avec le même modèle de calcul, le BML du Dragon d'origine prend 1 313 448 octets de tas et 138 016 de VRAM.
Le pic compte les contrôles de particules, pas les particules elles-mêmes, ni les colonnes de l'arène.

## 7. Le boss et l'arène

Fourni à l'arène (`boss174.h`) :

- `ext174_dragon_pillar_strike(enemy, pos, radius)` : coup des colonnes hexagonales. La liste de touchés est celle du
  dragon, vidée juste avant chaque choc : un joueur n'est touché qu'une fois par choc. Un `enemy` nul ou d'un autre type
  ne fait rien.
- `ext174_dragon_intro_over()` : 1 si le boss existe et que sa phase n'est plus 30. Elle rend 0 avant sa création, après
  sa destruction, et pour un boss déjà vaincu.

Attendu de l'arène :

- **`ext174_arena_pillar_hit(pos, radius, id)`** : fait jaillir les colonnes hexagonales. Appelée à l'entrée, à chaque
  atterrissage et à chaque passage du sol ; `radius` vaut 100. `id` est l'identifiant du dragon qui frappe.
- **Sol** à y = 0, trouvé par `csnVecterUnder` avec le masque 0x16EF. Au-dessus de y = 30, pas de poussière.
- **Place** : centre en (0, 0). Copies et boss à 320 du centre ; plongeon entre 100 et 220. Il faut du sol jusqu'à 345 environ.
  Rien ne doit arrêter le vol (y de 180 à 435) ni le passage sous terre (y = −400).
- **Identifiants** : garder 5 identifiants et 5 entrées de set après ceux du boss, pour les copies (2 servent).
- **Caméras de démo** (`camera_set_mode(2)`) : modèle de caméra **1** pour l'entrée (angle de vue 0x3333), modèle **2** pour
  la mort (angle 0x31C7), première motion de chacun, vitesse 0,5. Pour la mort, l'origine est la position du boss.
- **Fin de combat** : drapeau de quête 0x4F, entité 0x12008, récompense à la position du boss. Le téléporteur est à l'arène.

La démo d'entrée ne bloque pas le combat. Le boss joue ses 169 images de motion (environ 340 images à l'écran), puis
passe à la suite. La caméra revient au joueur à ce moment, ou plus tôt si son trajet finit avant.

## 8. Défaut corrigé : la phase d'une copie

`TObjEnemy` **ne pose pas sa phase** (+0x30A) à la construction : elle garde ce que le tas contenait. Le boss la posait, pas ses
copies. Selon la mémoire, une copie naissait dans une phase inconnue (16803 vu) : elle ne faisait plus rien, et le boss
l'attendait sous terre pour toujours (phase 43). L'essai qemu ne le voyait pas : sa doublure mettait le champ à zéro.
Maintenant `gol_new` pose toujours la phase, et les doublures des phases 173 et 174 rendent un champ sale. Une mutation le garde.

**Table de création** (colonne 4) : le GC réserve 5 rangs enfants au Gol Dragon et 47 à Barba Ray. Sans eux, les enfants
marquent l'état des monstres suivants de la quête.

## 9. Essais dans Flycast

| Quoi | Résultat |
|---|---|
| Entrée | tunnel holographique, écrans, colonnes au premier choc : bons |
| Attaques | souffle, effacements, vol, barrage, plongeon : vus |
| Palier | vrais coups de sabre (environ 165), 4 800 → 2 880 PV, rugissement, second script |
| Copies | une copie à 900 PV ; tuée par de vrais coups, elle disparaît ; une seconde copie vient ensuite |
| Mort | PV mis à 1 par l'outil, puis un vrai coup : chute, caméra de mort, dissolution, objets au sol |
| Retour | téléporteur, ville ; tas rendu à l'octet près (2 109 504) |
| Seconde entrée, boss battu | ni boss ni démo, téléporteur présent, tas rendu |
| Tas libre le plus bas | 1 009 120 octets |

**Non vérifié** : console, sons, Ultimate, fluidité réelle avec plusieurs dragons, plus d'une copie à la fois.
