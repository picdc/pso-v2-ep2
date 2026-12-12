# 06 — Appariement des fonctions et des champs GC ↔ DC (chantiers M2 et M3)

_Rédigé le 2026-12-12. GC : `PsoV3.dol` (Europe, GPOP8P), bornes de fonctions de l'export M1
([05](05-export-ghidra-gc.md)). DC : `pso-v2-decomp` (lecture seule), exécutable
`build/disc/dp_address.dec` chargé en 8C010000, `symbols/*.csv`._

Niveaux employés :

- **mesuré** : sorti des scripts de `tools/match/`, reproductible ;
- **supposé** : déduction plausible, non relue instruction par instruction.

## 0. Résumé

- **8 360 fonctions GC** sont appariées à une fonction DC (cible : 8 000). Elles couvrent 1,64 Mo
  de PPC (46 % du jeu GC) et 1,23 Mo de SH-4 (63 % du jeu DC). Mesuré.
- **Précision** : 561 justes sur 563 contrôlables par les noms pso-gc (99,6 %) ; **30 sur 30** sur
  un tirage au hasard relu à la main (graine 11). Mesuré.
- Après un nouveau passage de `tools/ghidra_gc/run.sh`, **11 391 fonctions GC sur 27 278 ont un
  nom** dans l'export (M1 : 6 722). Dans le jeu : 11 062 sur 24 059. Mesuré.
- **Champs** : 4 078 lignes classe/offset GC → offset DC, dont 919 de confiance haute,
  832 moyenne et 526 déduites. `TObject`, `TObjBase`, `TObjMotion`, `TObjEnemy`, `TObjEneDD_ST`,
  `TObjEnemyCustom`, `TWindowMessage` sont couverts à 95 % ou plus. Mesuré.
- Contrôle manuel des champs sur 3 classes et 2 fonctions chacune : tout concorde.

## 1. Commandes

```sh
python3 -I tools/match/match.py      # ~45 s : analysis/gc-dc-match.tsv
python3 -I tools/match/evaluate.py   # contrôle par pso-gc ; --sample 30 --seed 11 : tirage
python3 -I tools/match/fields.py     # ~4 s : analysis/gc-dc-fields.tsv, gc-dc-fields-gc-seuls.tsv
tools/ghidra_gc/run.sh               # ~2 min : applique les noms (provenance dc_match-…)
```

Tout est déterministe : deux passages donnent des fichiers identiques (mesuré). Le nouveau passage de
`run.sh` garde les mêmes bornes pour les 27 278 fonctions (mesuré : adresses, tailles et sections
identiques) ; l'apparieur redonne alors la même table.

| Fichier | Rôle |
|---|---|
| `tools/match/gcfeat.py` | lecture du DOL ; par fonction PPC : appels, adresses de données, flottants, accès `this+off` |
| `tools/match/dcfeat.py` | même chose pour le SH-4 (réserves de littéraux sautées) |
| `tools/match/match.py` | l'apparieur |
| `tools/match/evaluate.py` | précision et rappel contre pso-gc, tirage au hasard |
| `tools/match/fields.py` | la table des champs (M3) |
| `tools/ghidra_gc/prepare_names.py` | lit `gc-dc-match.tsv` (priorité 2, après pso-gc) ; le prototype M1 seulement s'il manque |

## 2. Méthode de l'apparieur (M2)

### 2.1 Ce qu'on lit dans chaque fonction

Des deux côtés, dans l'ordre des instructions :

- les **appels** et pointeurs de fonction (`bl`, `lis`/`addi` vers une fonction ; `bsr`, `jsr` par
  littéral, `bra` hors de la fonction) ;
- les **adresses de données** (`lis`/`addi`, `r13`, `r2` ; littéraux SH-4) et les **chaînes** qu'elles
  désignent, directement ou par un pointeur ;
- les **constantes flottantes** (`lfs`/`lfd` par `r2` ou `lis` ; littéraux SH-4 qui se lisent comme
  un flottant plausible) ;
- les **accès à `this`** (`r3` à l'entrée sur GC, `r4` sur DC, suivis par `mr`/`mov` et
  `addi`/`add`) : genre (lecture, écriture, flottant, adresse prise), taille, offset. Sert à M3.

### 2.2 Ancres

| Ancre | Paires | Comment |
|---|---:|---|
| `vtable` | 2 405 | 674 classes communes. Positions des slots alignées classe par classe (ci-dessous), puis vote : une fonction GC prend la fonction DC qui a plus des 2/3 des votes. |
| `ctor` | 458 | ctor et dtor des classes communes (`gc-vtables.tsv` ↔ `class-hierarchy.csv`), si un seul ctor de chaque côté. |
| `creation` | 258 | tables de création : même (table, zone 0–17, type, rang) → même fabrique. |
| `chaine` | 164 | chaîne d'au moins 5 caractères citée par une seule fonction de chaque côté. |

**Alignement des slots.** Les écarts connus (DC : `TObject_log` en slot 4 ; GC : `TObjBase` −2,
`TObjAction` −8, `TShopWindowBase` +5, `TWindowMainMenu` +4… ; [03](03-code-gc-dc.md) §3.2) naissent dans quelques classes et
passent aux filles. Pour chaque classe, on aligne seulement ses **nouveaux** slots, après ceux du
parent déjà alignés. Le score d'une paire (slot GC i, slot DC j) compare les **ensembles de classes
filles qui surchargent** ces slots (même ensemble des deux côtés = même méthode), plus la taille.
On fait deux alignements (trous placés le plus tôt, puis le plus tard) et on garde les paires
communes : un bloc dont l'ordre n'est pas décidé ne donne rien. `TObject` est fixé à la main
(slots 0–3 identiques, slot 4 DC seulement).

Exemple mesuré : dans `TObjAction`, les slots GC 23–25 sont surchargés par les mêmes 8 à
10 classes d'objets (`TOMine`, `TOTrap`, `TObjContainerBase`…) que les slots DC 27–29
(`apply_knockback`, `try_hit`, `roll_hit`). Le prototype de M1 les prenait pour
`show_tp_text`… ; ses 1 960 paires de vtable en contiennent **278 fausses** de ce genre (mesuré
par comparaison).

### 2.3 Propagation

Par tours, jusqu'à ce que plus rien ne change :

1. **Graphe** (`graphe`). Candidats d'une fonction GC non appariée : appelants DC des images de ses
   appelés, appelés DC des images de ses appelants, fonctions DC qui partagent une chaîne, un
   flottant ou une adresse de donnée rares, positions alignées dans les listes d'appels de deux
   fonctions déjà appariées (`difflib`). Score = preuves partagées pondérées par leur rareté
   (1/log₂(1+n)) moins les contradictions (un appelé apparié dont l'image n'est pas appelée…), plus
   la taille (rapport attendu 1,57). Le meilleur candidat gagne s'il devance le second d'une marge,
   et s'il est aussi le meilleur pour la fonction DC.
2. **Ordre** (`ordre`, `ordre-dp`, `ordre-ext`). Dans une unité de traduction, **CodeWarrior émet les
   fonctions dans l'ordre inverse** du SH-4 (mesuré sur les paires de vtable : adresses GC
   croissantes, adresses DC décroissantes, voir `TObjEneSlimeTailAttack`). Entre deux paires voisines
   d'une même unité DC (`symbols/translation-units.csv`, ou à moins de 12 fonctions) :
   - `ordre` : même nombre de fonctions non appariées des deux côtés → appariées dans l'ordre, si
     les tailles sont plausibles et qu'aucune preuve ne contredit ;
   - `ordre-dp` : nombres différents → alignement par programmation dynamique sur la forme
     (taille, nombre d'appelés, accès à `this`, flottants) et les preuves ;
   - `ordre-ext` : à partir d'une paire, on avance d'une fonction de chaque côté tant que la forme
     reste plausible.
3. **Données** : les adresses GC et DC citées à la même place par des paires appariées forment une
   table (487 adresses) qui sert de preuve aux tours suivants.

**Garde-fous** (toutes méthodes sauf `vtable`) : un slot d'une classe commune ne va qu'à un slot de
la même classe ; un ctor qu'à un ctor de la même classe ; un destructeur (slot 0 d'une vtable)
qu'à un destructeur. Ces règles viennent des erreurs trouvées dans les premiers tirages (§3.3).

Deux passes : seuils stricts (7 034 paires), puis seuils relâchés (1 326 de plus).

## 3. Chiffres (mesuré)

### 3.1 Volume

| Mesure | Valeur |
|---|---:|
| Fonctions de jeu GC (8000F740–8036E378) | 24 059 |
| Fonctions de jeu DC (texte + initialiseurs) | 15 160 |
| **Paires** | **8 360** |
| dont `vtable` / `ctor` / `creation` / `chaine` | 2 405 / 458 / 258 / 164 |
| dont `graphe` | 2 265 |
| dont `ordre` / `ordre-dp` / `ordre-ext` | 1 817 / 476 / 517 |
| passe 1 / passe 2 | 7 034 / 1 326 |
| octets GC couverts | 1 639 216 / 3 529 528 (46 %) |
| octets DC couverts | 1 228 126 / 1 958 572 (63 %) |
| prototype M1 (2 380 paires) : mêmes / différentes / absentes | 1 834 / 302 / 244 |

Pourquoi pas plus : 3 503 fonctions DC non appariées sont dans 522 unités DC où rien n'est
apparié. Ce sont surtout des parties propres au DC : pile PPP/TCP (657 fonctions), Dricas (316),
éditeurs de debug (`TGroupSetEditor`, `TFogEditor`…), écrans `TAd*` remplacés sur GC, armes
spéciales absentes du GC (supposé d'après les noms). Côté GC, 327 classes et la majorité du SDK
n'ont pas d'équivalent ([03](03-code-gc-dc.md) §4).

### 3.2 Contrôle par pso-gc

`evaluate.py` lit les 2 002 noms pso-gc placés en EU à taille égale. Un nom est contrôlable quand sa
classe existe sur DC (ou, pour une fonction libre, quand le DC a le même nom) : 754 noms.
Règles : `__ct__C` ↔ `C_ctor` ; `__dt__C` ↔ `C_dtor` ou slot 0 de `C` ; `C__vtN` ↔ un slot de la
vtable DC de `C` (méthode héritée admise) — pso-gc nomme aussi `vtN` les pointeurs des tables qui
suivent une vtable (états) : pour ceux-là, la classe suffit ; méthode `m__C` ↔ fonction DC de `C`,
d'un ancêtre ou d'une fille.

| Méthode | Justes | Fausses |
|---|---:|---:|
| `vtable` | 458 | 0 |
| `ctor` | 54 | 0 |
| `graphe` | 11 | 1 |
| `ordre`, `ordre-dp`, `ordre-ext` | 38 | 1 |
| **total** | **561** | **2 (99,6 %)** |
| rappel (contrôlables appariés justes) | 561 / 754 | 74,4 % |

Les deux « fausses » sont des ctors de classes à plusieurs ctors (`TParticleCtrl`,
`TFontSmallTask`) : appariés à un autre ctor de la même classe (`_ctor4`). Supposé : surcharge
différente.

Limite : les noms pso-gc sont surtout des slots de vtable et des ctors. Ils contrôlent bien
`vtable`/`ctor`, peu `graphe` et `ordre` (51 noms). D'où le tirage manuel.

### 3.3 Tirage relu à la main

`evaluate.py --sample 30 --seed 11` sur la table finale. Pour chaque paire : appels, chaînes,
flottants, puis le C GC (`build/decomp/`) en face de la source DC (`decomp/build/src/`).

| Résultat | Paires |
|---|---:|
| même fonction, corps équivalent | 26 |
| même fonction, corps modifié sur GC (`sub6x16_handler`, nommé `handle_6x16_vol_opt_boss_actions` par pso-gc ; `local_player_get_meseta` qui prend un paramètre ; `TWindowKeyBoardBase_key_left` sur l'IME GC ; `map_sets_clear`) | 4 |
| fausse | 0 |

**30 / 30** (borne basse de Wilson à 95 % : 89 %). Méthodes du tirage : 12 `graphe`, 4 `ordre`,
2 `ordre-dp`, 3 `ordre-ext`, 7 `vtable`, 2 `ctor`, dont 3 stubs vides placés par leur slot ou leur
ordre (`return;` des deux côtés).

Les tirages des versions antérieures de l'outil (environ 75 paires relues) avaient trouvé 3 erreurs :
`TItemWpnHand_ctor` (fonction GC sans rapport, placée par `ordre-dp`), `TParticleBallistic_dtor`
(une fabrique GC, `ordre-dp`) et 8024DC18 ↔ `window_main_menu_clear_global` (`graphe` : stub GC
vide en face d'une fonction DC qui remet un global à zéro). Les garde-fous ctor et destructeur du
§2.3 viennent de là. Les deux premières ne se reproduisent plus ; la troisième reste dans la table
(supposé : la GC a vidé la fonction, ou c'est une erreur).

## 4. Table des champs (M3)

### 4.1 Méthode

Pour chaque paire dont la fonction DC est une méthode d'une classe connue (`method-names.csv`, ctor
ou dtor de `class-hierarchy.csv`, préfixe du nom) :

1. on liste les accès `this+off` des deux côtés (genre et taille) ;
2. on aligne les deux listes : `difflib` au premier passage, puis programmation dynamique qui
   favorise l'offset DC prédit par la table du passage précédent (deux passages) ;
3. chaque accès aligné vote `offset GC → offset DC`. Le vote va à la classe DC qui **possède**
   l'offset DC : la plus basse de la chaîne dont les champs propres (`class-fields.csv`) commencent
   avant lui ;
4. confiance : **haute** si au moins 3 fonctions et 75 % des votes, **moyenne** si 2 fonctions et
   60 %, sinon basse ;
5. cohérence : dans une classe, l'ordre des champs est conservé. On garde la plus lourde chaîne
   croissante des deux côtés ; le reste devient `basse (incoherent)`. Une ligne confiante prise
   entre deux lignes de même écart, mais d'écart différent, devient `basse (delta)` ;
6. **déduite** : entre deux lignes confiantes de même écart, un offset GC lu ou écrit par les
   méthodes de la classe reçoit le champ DC qui commence au même écart.

Sortie : `analysis/gc-dc-fields.tsv` (classe, gc_off, dc_off, taille, nom DC, n_acces,
n_fonctions, part, confiance). Pour `deduite`, `n_acces` compte les accès GC et `n_fonctions`
vaut 0. Les offsets GC sans équivalent : `analysis/gc-dc-fields-gc-seuls.tsv`.

### 4.2 Chiffres (mesuré)

4 091 paires avec des accès à `this` ; 4 078 lignes sur 562 classes : haute 919, moyenne 832,
déduite 526, basse 1 292, incohérentes 509.

| Classe | Haute | Moyenne | Déduite | Champs DC de la classe | Couverts |
|---|---:|---:|---:|---:|---:|
| `TObject` | 8 | 1 | 1 | 10 | 10 |
| `TObjBase` | 24 | 2 | 2 | 26 | 26 (+2 sous-champs) |
| `TObjColli` | 6 | 0 | 0 | 11 | 6 |
| `TObjMotion` | 11 | 10 | 0 | 22 | 21 |
| `TObjAction` | 20 | 3 | 5 | 93 | 28 |
| `TObjEnemy` | 13 | 2 | 3 | 18 | 18 |
| `TObjEneDD_ST` | 6 | 2 | 4 | 12 | 12 |
| `TObjEneDD_Damage` | 1 | 0 | 0 | 1 | 1 |
| `TObjEnemyCustom` | 6 | 0 | 0 | 6 | 6 |
| `TObjEnePackBase` | 1 | 2 | 0 | 14 | 3 |
| `TWindowBase` | 12 | 2 | 0 | 18 | 14 |
| `TWindowMessage` | 4 | 1 | 3 | 8 | 8 |
| `TShopWindowBase` | 2 | 0 | 0 | 3 | 2 |
| `TWindowSimpleStatus`, `TWindowMeseta` | 0 | 0 | 0 | 2 et 2 | 0 (lignes basses seulement) |
| `TObjNpcMale`, `TWindowMessageQuest` | — | — | — | 0 | aucun champ propre connu sur DC |

Lecture (mesuré sur les lignes hautes) :

- `TObject` : mêmes offsets de 0 à 0x18 (`name`, `flags`, `prev`, `next`, `up`, `down`, `vtable`).
  L'objet GC s'arrête à 0x1C ; `TObjBase` commence à 0x1C sur GC, 0x20 sur DC.
- `TObjBase` : **écart constant +4** de 0x1C à 0x80 (`pos_x` GC 0x38 → DC 0x3C, `angle_y`
  0x60 → 0x64, `set_entry` 0x80 → 0x84).
- `TWindowBase` : +4 pour `priority`, puis **+8** de 0x2C à 0x5C (`window_flags` 0x2C → 0x34,
  `open_frames` 0x5C → 0x64). GC 0x20 n'a pas d'équivalent (fichier « GC seuls »).
- `TObjEnemy` : **+0x1C** (`target_id` 0x338 → 0x354, `entry_param1` 0x354 → 0x370).
- `TObjEneDD_ST` : +0x1C (`target_entity` 0x390 → 0x3AC, `target_distance` 0x3AC → 0x3C8).
- `TObjAction` : écarts variables. Le début de `TObjAction` est à 0xB8 sur GC contre 0x134 sur DC ;
  `move_origin_x` 0x290 → 0x158, puis `phase` 0x326 → 0x30A, `target` 0x338 → 0x334. Supposé : la
  GC insère de gros blocs au début de `TObjAction` et ailleurs. Seuls 28 champs DC sur 93 sont
  couverts : beaucoup ne sont lus que par des fonctions de `TObjPlayer` non appariées.
- Offsets GC sans équivalent (`gc-dc-fields-gc-seuls.tsv`) : `TObjAction` 0x2A8 (12 accès ; le
  choix de cible ajouté sur GC, [05](05-export-ghidra-gc.md) §4), 0x330 (9), 0x11A, 0x2F8–0x310 ;
  `TWindowBase` 0x20.

### 4.3 Contrôle manuel (3 classes × 2 fonctions)

| Classe | Fonction GC ↔ DC | Accès vérifiés | Résultat |
|---|---|---|---|
| `TObjBase` | 801A2A34 ↔ 8C01D32C `TObjBase_reset` | 14 écritures : 0x20 → `f_0024`, 0x44–0x4C → `prev_pos_*`, 0x50–0x58 → `spawn_pos_*`, 0x5C–0x64 → `angle_*`, 0x74–0x7C → `effect_pos*`, 0x80 → `set_entry` | toutes conformes à la table |
| `TObjBase` | 800C3D8C ↔ 8C05D2FC `TObjEneRe2Flower_update_center_point` | 0x38 → `pos_x`, 0x74 → `effect_pos` | conformes |
| `TObjEneDD_ST` | 800B99A0 ↔ 8C05C130 `TObjEneDD_ST_update_target_direction` | 0x394/0x39C → `target_point_x/z`, 0x3A0–0x3A8 → `target_dir_x/y/z`, 0x3AC → `target_distance` | conformes après la règle du delta (avant : x et z inversés, §4.1 point 5) |
| `TObjEneDD_ST` | 800B9648 ↔ 8C05C500 `TObjEneDD_ST_set_target_point` | copie de vecteur en 0x394 → `target_point_x` | conforme |
| `TWindowBase` | 80244108 ↔ 8C0DCBB8 `TWindowBase_snap_rect` | 0x30–0x3C → `target_*`, 0x40–0x4C → `rect_*` | conformes |
| `TWindowBase` | 802443AC ↔ 8C0DCA74 `TWindowBase_open` | 0x2C → `window_flags` (bits 1, 2, 4, 0x20), 0x5C → `open_frames` | conformes |

## 5. Limites

- Les **petites fonctions** (stubs `return;`, accesseurs d'un champ) n'ont presque aucune preuve.
  Elles tiennent à leur slot ou à leur place dans l'unité. Un stub peut être échangé avec son voisin
  sans que rien ne le montre (supposé rare : 0 cas dans le tirage final, 1 douteux connu, §3.3).
- Les **unités DC** de `translation-units.csv` sont en partie heuristiques ; l'ordre inverse n'est
  vrai que dans une unité (mesuré sur les paires, pas démontré pour toutes).
- Les **ctors multiples** d'une classe peuvent être croisés (2 cas dans le contrôle pso-gc).
- La précision des méthodes `graphe`/`ordre` repose sur 30 paires relues (+ 51 noms pso-gc). Une
  erreur de 3 à 5 % reste possible (supposé).
- **M3** : l'alignement des accès est séquentiel ; la planification d'instructions diffère entre PPC
  et SH-4. La règle du delta corrige les inversions locales, pas les gros réarrangements. Les
  classes sans champ propre dans `class-fields.csv` (`TObjNpcMale`, `TWindowMessageQuest`) voient
  leurs accès rangés chez le parent. Les classes à peu de méthodes appariées (`TWindowSimpleStatus`,
  `TWindowMeseta`) n'ont que des lignes basses : à relire à la main.
- Les lignes `deduite` supposent un écart constant entre deux champs confirmés : à vérifier avant de
  s'en servir pour écrire du code.

## 6. Usage pour le portage

**Lire le C GC.** Après `run.sh`, les fonctions appariées s'appellent `dc_<nom DC>` dans le C GC
(`build/decomp/`) et dans le projet Ghidra. On lit une méthode GC propre avec les noms des aides DC
et, par `gc-dc-fields.tsv`, avec les noms des champs DC.

**Ce que la GC appelle et que le DC a déjà** (mesuré par `../scratch/p141/m2/portage.py` : appels
directs vers le jeu hors du groupe, reconnus par l'apparieur) :

| Groupe | Fonctions GC | Appelés hors groupe | Reconnus sur DC |
|---|---:|---:|---:|
| I1 statut d'équipe (`TWindowPartyStatus`) | 6 | 20 | 7 (35 %) |
| I2 messages défilants, oui/non, coût | 10 | 16 | 10 (62 %) |
| I3 tableau d'informations | 4 | 30 | 10 (33 %) |
| I4 boutiques GC | 94 (31 appariées) | 98 | 71 (72 %) |
| I5 échange | 33 | 121 | 24 (20 %) |
| ennemis Ep2 (méthodes propres + ctors) | 369 | 560 | 150 (27 %) |
| boss 5–8 | 363 | 534 | 116 (22 %) |

Les appelés non reconnus sont surtout le SDK GC (rendu GX, son, IME), des aides propres au GC et des
fonctions DC dont le corps a trop changé (supposé d'après un examen rapide).

- **I1** : `TWindowSimpleStatus` est apparié (ctor 8026FEB0 ↔ 8C0E35F8, `run_task`, `render`,
  `draw_texture`). Ses champs n'ont que des lignes basses : relire les 4 fonctions à la main avant
  d'écrire `TWindowPartyStatus`. `TWindowBase` est sûr (+4 puis +8).
- **I2** : 62 % des appelés reconnus. `TWindowMessage` est couvert (8 champs sur 8, +0x10 à +0x14) ;
  `TWindowMessageQuest` (render, dtor) et `TWindowMeseta` (ctor, `run_task`, `render`,
  `draw_frame`) sont appariés, mais sans champ propre confirmé.
- **Z3** (premier ennemi Ep2, fille de `TObjEneDD_ST`) : la chaîne `TObject` → `TObjBase` →
  `TObjMotion` → `TObjEnemy` → `TObjEneDD_ST` est couverte à 95 % ou plus, sauf `TObjColli`
  (6 sur 11) et `TObjAction` (28 sur 93). Pour un ennemi, on traduit les offsets des champs hérités
  par la table, puis on lit les champs propres de la classe GC à partir de la fin GC de
  `TObjEneDD_ST` (≥ 0x3C0, supposé). Les appels de base (`TObjEneDD_ST_*`,
  `TObjEnemy_*`, `TObjMotion_advance_motion`…) sont presque tous nommés.
- Les champs `TObjAction` utiles à un ennemi (`phase` 0x326 → 0x30A, `phase_step`, `target`,
  `max_hp`, `cur_*`) sont en confiance haute ; les autres sont à lire au cas par cas.

## 7. Fichiers produits

- `analysis/gc-dc-match.tsv` : 8 360 paires (gc_addr, gc_size, dc_addr, dc_size, dc_name, méthode,
  score, passe, tour). Remplace `gc-dc-fonctions-correspondance.tsv` (prototype M1, gardé pour
  mémoire).
- `analysis/gc-dc-fields.tsv`, `analysis/gc-dc-fields-gc-seuls.tsv` : table des champs (M3).
- `analysis/gc-functions.tsv` : export M1 repassé avec les noms `dc_match` (11 391 noms).
- Brouillon : `../scratch/p141/m2/` (journaux, `review.py` pour relire une paire, `portage.py`,
  tirages).
