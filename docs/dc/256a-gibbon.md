# 256a — Gibbon et Gibbles sur le DC (phase 154, lot A)

> **Intégration (phase 154, `docs/dc/256-ennemis-ep2-2.md`).** Les deux lots sont liés dans la zone 0x12 par
> `tools/dc/zone154.py`. Les § RAM son et démo ci-dessous sont **dépassés** : au-dessus de 0x1EBEC0, la RAM son
> n'est pas libre (anneaux de flux ADX, mesuré) ; la démo du lot finissait dessus. Voir 256 §5.


Lot A de la phase 154 : **Ul Gibbon / Zol Gibbon** (type GC 0xD7, deux variantes par `param6`) et **Gibbles**
(type GC 0xD8). Code dans `ext/enemy154a/`, outil `tools/dc/enemy154a.py`. Démo : la zone 0x12 de la phase 152
(Montagne, jungle04), où les 52 Gibbon et le Gibbles du placement GC restent eux-mêmes.

Légende : **mesuré** = lu sur les disques, dans l'image, ou exécuté (qemu-sh4, relecture) ; **supposé** =
déduit, non essayé en jeu. Rien n'a été lancé dans Flycast ni sur console.

## 1. Fichiers

| Fichier | Rôle |
|---|---|
| `ext/enemy154a/core.json` | manifeste : `gibbon.cpp`, `gibbles.cpp`. Il faut en plus une source qui définit `ext154a_bp_table`. |
| `ext/enemy154a/ext.json` | `core.json` + `bp_dc.cpp` (table nulle : fiches DC). Construit seul par `tools/dc/extension.py`. |
| `ext/enemy154a/gibbon.cpp` | Ul / Zol Gibbon. Exporte `ext154a_gibbon_create`, `_load_assets`, `_release_assets`. |
| `ext/enemy154a/gibbles.cpp` | Gibbles. Exporte `ext154a_gibbles_create`, `_load_assets`, `_release_assets`. |
| `ext/enemy154a/include/enemy154a.h` | structures (`Gib` 0x520, `Gbl` 0x410), décalages DC. |
| `ext/enemy154a/selftest.cpp` | essai qemu-sh4 (hors manifeste). |
| `tools/dc/enemy154a.py` | `--selftest DIR` ; `build` : données GC converties, démo, GDI. |

Tous les symboles globaux commencent par `ext154a_`. Les fonctions internes sont `static`.

## 2. Classes

### Ul / Zol Gibbon (0xD7)

- **Mesuré.** GC `TObjEneBm5GibonU` (800CC918..800D1C00), objet de 0x568 octets, dérivé du loup
  (`TObjEneBm5Wolf`). Parent DC choisi : `TObjEneDD_ST` (0x3DC), comme le loup DC (preuve
  `decomp/tests/mwshc/units/TObjEneBm5Wolf.cpp`). Objet DC : 0x520 octets.
- **Mesuré.** Vtable : copie de celle du loup DC (8C26E120, 2 + 112 mots), faite au chargement. Slots propres :
  0 destructeur, 1 tâche, 2 rendu, 13 nom, 70 coup reçu, 71 mort, 93 phases, 94 sphères, 110/111 (vides).
- **Mesuré.** Variante : `param6 < 1` → Ul Gibbon (membre, modèle 0, sphère 8) ; sinon Zol Gibbon (chef,
  modèle 1 « gibonb », sphère 12). Groupe = `floor(param1)`. `param2 < 1` : apparition sur place (fondu) ;
  sinon saut d'apparition. Chances : saut arrière `param3 + 0.4`, sort en courant `param4 + 0.3`, sort après
  le saut `param5 + 0.3`.
- **Mesuré.** 21 phases GC, toutes portées : 0 départ (le membre prend l'id et le centre du chef), 1 saut
  d'apparition, 2 apparition sur place, 3 repos, 4 vide, 5 attente, 6/7 cris, 8 errance autour du centre du
  groupe, 9 course, 10 zigzag, 11 tour de la cible, 12 saut d'attaque (coup à l'image 22, projection 7),
  13 course en arc, 14 bond d'esquive, 15 rage (mort du chef : 20 images, deux coups à soi-même 10 puis 9),
  16 recul, 17 mort, 18 disparition, 19 saut arrière (sonde d'obstacle), 20 sort.
- **Mesuré.** Sorts : Foie (normal), Barta, Zonde ; en Ultimate, le chef lance Megid visé, le membre Gi-Zonde
  sur la cible (`TTecMegid`, `TTecGiZonde`, `TTecZondeEff`, tous présents sur DC).
- **Mesuré.** Rendu : ombre au sol (sprite), fondus additif et caméra, rappel de nœud 48..49 (tête, rotation Y).

### Gibbles (0xD8)

- **Mesuré.** GC `TObjEneGibbles` (802D7180..802DB428), 0x44C octets. Sa structure reprend celle du Delsaber
  (mêmes phases d'apparition, de garde, de saut). Parent DC : `TObjEnemy` (0x390), créé sous un `TObjControl`
  (0x24) comme le Delsaber DC (preuve `TObjEneSaver.cpp`). Objet DC : 0x410 octets.
- **Mesuré.** Vtable : copie de celle du Delsaber DC (8C271854, 2 + 89 mots). Slots propres : 0, 1, 2, 10 (point
  d'effet = centre), 13 (nom), 37 recherche, 39 portée, 40 garde, 45/48 paralysie et gel, 66..71 IA.
- **Mesuré.** Paramètres : `param1 + 100` = jauge de garde, `param2` = classe préférée (0..8), `param3` =
  chance de saut en poursuite, `param4` = chance de saut après un recul. `param6` non lu (une seule variante).
- **Mesuré.** 12 phases : 0 caché, 1 attente, 2 apparition (chute de 100, onde à l'atterrissage, secousse),
  3 poursuite, 4 trois coups (ondes au sol aux images 8, 23, 40 ; main toutes les 5 images), 5 coup fort,
  6 saut (élan vers la cible, onde à l'atterrissage), 7 garde (jauge vidée de `0.2 × (atp_min + atp_max − dfp)`),
  8 recul, 9 mort (s'enfonce de 25), 10 disparition (saut), 11 errance.
- **Mesuré.** Mains : le GC lit les nœuds 0x1F et 0x35 dans la matrice du modèle. Ici, deux tables de points de
  mouvement DC (`motion_point_table`, comme le Delsaber) sur les motions « attack » (50 images) et « punch »
  (34 images).

## 3. Écarts avec le GC

| Écart | Raison |
|---|---|
| Pas des Gibbon : un seul son (le GC en joue plusieurs selon le sol) | ids de son limités à 16 |
| Éclaboussures d'eau retirées | pas de sol d'eau dans la zone ; code GC absent du DC |
| Particules GC 0x20E et 100 → particule DC 0xF3 (poussière du Delsaber) | ids GC sans équivalent DC |
| Aura d'étourdissement du Gibbles : pas d'effet (le champ est gardé) | pas de particule DC |
| `FUN_802d6974` (réglage au chargement du Gibbles) non porté | **supposé** sans effet visible |
| Modèle « low » de l'écran partagé et 4 fondus caméra → 1 | pas d'écran partagé sur DC |
| `csnVectorUnder` masque 21 au lieu de 0x16EF | masques DC (comme le Delsaber) |
| Garde : formule DC du Delsaber (le GC ajoute un terme) | **supposé** proche |
| Écriture GC à +0x2DC dans le coup reçu supprimée | champ sans équivalent DC |
| Sphère « grande » du Gibbles non allouée | jamais testée sur GC |
| Attribut GC 0x11 → DC `|= 1` ; drapeaux d'entité convertis | **supposé** |
| Secousse : « même salle » → joueur local à moins de 300 | pas de salle DC équivalente |
| Distance de rendu propre à la zone GC 0x23 retirée | zone absente |
| Rage : coups 10 puis 9 | **supposé** (sortes DC équivalentes) |
| Tables de rareté : Gibbon 7 / 8 (loup DC), Gibbles 30 (Delsaber DC) | pas de table Ep2 sur DC |
| Sons coupés à 16 000 échantillons (1,45 s) : 0x3005C (35 805), 0x3005D, 0x3005E | RAM son (marge 4 960 octets) |

## 4. Données

- **Mesuré.** Modèles (gsl_jungle04.gsl), convertis par `tools/convert conv` :
  `bm_ene_bm5_gibon_u.bml` → `/PSO/ZONE154A_GIBON.BML` (167 584 octets, 2 modèles, 9 motions, 4 textures
  256 × 256) ; `bm_ene_gibbles.bml` → `/PSO/ZONE154A_GIBB.BML` (134 080 octets, 1 modèle, 10 motions,
  3 textures). Ordre des entrées = descripteurs des sources (contrôlé par l'outil).
- **Mesuré.** BattleParam (`BattleParamEntry_lab.dat`) → `gc_bp.cpp` généré (`ext154a_gc_bp`, 4 × 5 × 41 mots) :
  0x3B Ul (fiche, attaque), 0x3C Zol, 0x3D Gibbles (fiche, attaque 0, résistances, mouvement), 0x3E attaque 2
  (coup fort, puissance 500 en normal), 0x3F attaque 1 (atterrissage, 400). Normal : Ul 225 PV, 12 exp ;
  Zol 400 PV, 15 exp ; Gibbles 1 000 PV, 52 exp. Sans table (ext.json seul) : fiches DC du loup (2, 3) et du
  Delsaber (82, 87, 89, 88, 81, 81).
- **Mesuré.** Noms : slot 13, chaînes « Ul Gibbon », « Zol Gibbon », « Gibbles ». Pas d'id de texte.
- **Mesuré.** Sons : banque 3 de `/PSO/SE_JUNGLE.MLT` = celle de la phase 152 + 6 entrées muettes
  (0x3004A..0x3004F) + 16 sons GC du jeu 12 (Montagne) à 11 025 Hz :

| Id DC | GC | Son |
|---|---|---|
| 0x30050..0x30057 | 0x4003BC21, AA22, A523, A824, A826, A828, A529, B22A | Gibbon : pas, rage, cri, coup reçu, mort, saut, réception, saut arrière |
| 0x30058..0x3005F | 0x4003AD34, A330, AD32, A82F, AD2E, A82D, A333, A82B | Gibbles : coup/recul, garde, atterrissage, saut, coup fort (début), coup fort (image 10), mort, pas |

## 5. Mémoire

- **Mesuré.** Code (objets de l'essai, `-O4`) : gibbon.cpp .text 21 600 + données 735 + .bss 508 ;
  gibbles.cpp .text 17 764 + données 590 + .bss 408. Extension de la démo : 55 328 octets chargés (+ bss 1 376).
- **Mesuré.** Par instance (tas des objets) : Gibbon 0x520 + sphère d'attaque `TObjColli` 0xE4 + 2 sphères
  (0x2C chacune) ≈ 1,6 Ko ; Gibbles 0x410 + `TObjControl` 0x24 + `TObjColli` 0xE4 + 2 sphères ≈ 1,4 Ko.
  En-têtes de bloc du tas non comptés (**supposé** 32 octets par bloc).
- **Mesuré.** Par famille (tas malloc9, au chargement) : BML Gibbon 202 092 octets décompressés, VRAM 73 792 ;
  BML Gibbles 209 176, VRAM 43 056 + tables de points 1 200 + 816 octets ; `TBinModel` 0x440 chacun.
- **Mesuré.** Zone 0x12 de la démo : tas 3 518 566 octets (marge 208 264 avec la réserve de l'extension) ;
  VRAM 2 149 616 (marge 802 400) ; RAM son fin 0x1FECA0 (marge 4 960). 52 Gibbon ≈ 85 Ko de tas d'objets.

## 6. Essais

- **Mesuré.** `python3 -I tools/dc/enemy154a.py --selftest DIR` : 35/35 cas sous qemu-sh4 (64 fonctions du jeu
  sans effet). Cas : disposition, chargement (descripteurs, fiches DC puis GC, tables de points), vtables,
  création des trois variantes, puis images de jeu : départ et apparitions, repos → cri → errance → course,
  recul, saut arrière et sort, Megid et Gi-Zonde en Ultimate, saut d'attaque, mort du chef et rage du membre,
  mort du membre ; Gibbles : apparition (chute, onde 401), portée et choix d'attaque, trois coups, garde
  (jauge 150 → 10 → 0), recul puis saut, recherche de la classe préférée, paralysie, errance, disparition, mort.
- **Mesuré.** `build` : tables de la zone relues contre l'image, fonctions de zone sous qemu-sh4 identiques au
  relink A, GDI relu (secteurs, ISO, chaque fichier), quête relue (69 ennemis dont 52 × 0xD7 et 1 × 0xD8, tous à
  moins de 10 du sol).
- **À faire (utilisateur).** Flycast puis console : quête « Gibbons of zone 0x12 », téléporteur près de la porte.

## 7. Procédure

```
decomp/tools/relink.sh
python3 -I tools/dc/enemy154a.py --selftest ../scratch/p154/a/st
python3 -I tools/dc/enemy154a.py build --cdi IVES_PSOV2_US_R2_EP.cdi --gc-files disc/extract/files \
    --gdi ../scratch/p154/a/gdi --work ../scratch/p154/a/bwork
```

Intégration dans une autre zone : inclure `ext/enemy154a/core.json`, une source qui définit
`ext154a_bp_table` (générée ou `bp_dc.cpp`), mettre 0xD7 / 0xD8 et les deux paires de ressources dans les tables
de la zone, ajouter les deux BML et les sons aux ids 0x30050..0x3005F de sa banque.

## 8. Compatibilité

- `ext/zone152`, `tools/dc/zone152.py`, `tools/dc/enemy145.py` et `tools/convert/` ne sont pas modifiés :
  l'outil importe `zone152.py` et copie `zone152.cpp` dans son dossier de travail.
- **Mesuré.** `zone152.py build` refait : piste 3 sha1 `ab55a6e106c757a8334e797052ca96899c3c2c2f` (inchangée). Essais `enemy145 --selftest`
  (29/29) et `zone152 selftest` : OK.

## 9. Image de la démo

- **Mesuré.** `../scratch/p154/a/gdi/disc.gdi` (hors dépôt) : piste 3 sha1
  `eab0c4d36d2fdd79bffa63ef56913bc443f9fb98`, disc.gdi `9d50b816…`. Fichiers ajoutés par rapport à la phase 152 :
  `/PSO/ZONE154A_GIBON.BML`, `/PSO/ZONE154A_GIBB.BML` ; `/PSO/SE_JUNGLE.MLT` et `DP_ADDRESS.JPN` changent.
