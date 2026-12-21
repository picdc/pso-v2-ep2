# 376 — Équilibrage de l'Ultimate d'Ep1&2 : tables d'objets, étude (phase 256)

_2026-12-21. Étude seule : ni code ni patch. Domaine Objets du doc 21 §5. Monstres, PlyLevelTbl et BattleParam : Lieux.
Armes de rang S : reportées._

Scripts d'étude (comptes seulement, hors dépôt) : `../scratch/p256/etude.py`, `armes.py`, `trois.py`, `pt.py`. Journaux à
côté. Sources :
- GC : `disc/extract/files` (GPOP8P) ;
- disque DC : `../scratch/p141/formats/dc/PSO`. C'est l'image `IVES_PSOV2_US_R2_EP`, donc **l'Enhancement Pack** (EP) ;
- Ver.2 d'origine : tables de newserv (`item-parameter-table-dc-v2.json`, faits seulement).

## 1. Les sources

| Table | GC | DC | Format |
|---|---|---|---|
| ItemPMT | `ItemPMT.prs` (PRS, REL gros-boutiste, V3) | `PSO/ITEMPMT.PRS` (PRS, REL petit-boutiste, V2), tampon 0x6800 (`item_pmt_load`) | V3 → V2 : `tools/convert/itempmt.py` |
| ItemPT | `itempt.gsl` : `ItemPT{n,h,v,u}0..9.rel` (Ep1), `ItemPTl…` (Ep2), `ItemPTc…` (défi) | `PSO/ITEMPT.AFS`, entrées 0–39 Ep1 (0x940 octets) ; 40–79 Ep2 (phase 202) | même disposition ; tables de u16 permutées (`build_item_pt`) |
| ItemRT | `itemrt.gsl`, mêmes noms | `PSO/ITEMRT.AFS`, entrées 0–39 Ep1 (0x280) ; 40–79 Ep2 | 0x65 rares de monstres + 30 de caisses ; codes GC → DC (`build_item_rt`) |

Entrée = section ID + 10 × difficulté. Les lecteurs DC sont 8C219DE0 et 8C219E60, déjà recompilés en phase 202.

## 2. ItemRT de l'épisode 1 (butin rare)

Chance d'une case : `(2 << max(v/8 - 4, 0)) × (v%8 + 7) / 2³²`, comme `tools/study/regles_tables.py`.

| | Cases non nulles DC / GC | Cases communes | Même objet | GC / DC, médiane | GC / DC, chance moyenne d'une case de monstre |
|---|---|---|---|---|---|
| Normal | 270 / 363 | 266 | 20 | **2,15** | 1/25 → 1/7 (× 3,4) |
| Hard | 352 / 410 | 352 | 1 | **14,2** | 1/31 → 1/24 (× 1,3) |
| Very Hard | 440 / 410 | 410 | 11 | **9,1** | 1/34 → 1/23 (× 1,45) |
| Ultimate | 440 / 430 | 420 | 12 | **0,36** | 1/24 → 1/44 (× 0,55) |

- **Doc 20 §7 vérifié** : 2,2 / 14 / 9 / 0,36. Mais la médiane trompe, car les cases portent presque toujours un autre
  objet. La chance moyenne dit mieux l'effet : plus de rares en N, H et VH, moitié moins en Ultimate.
- Exemple, Ultimate, Viridia :
  - case 1 : DC 005B00 à 1/47 ; GC 030E09 à 1/315 ;
  - case 5 : DC 030C00 à 1/293 ; GC 000F01 à 1/64.
- Caisses : même objet et même zone pour 160/300 cases en N, 51 en H, 18 en VH, **0 en Ultimate**.
- **Codes** : 3 rares GC de l'épisode 1 n'ont pas d'équivalent DC.
  - 010232 RICO'S EARRING ;
  - 030D04 Bringer's Right Arm ;
  - 030D05 Delsaber's Left Arm.

  Les 2 derniers sont des objets de quête. 68 rares GC sont servis par les ids propres des phases 176 à 211
  (`loot_code_map` de `items176`). Le reste a le même code ou le même nom.

## 3. ItemPT de l'épisode 1 (butin courant)

Éléments différents sur les 10 sections. La table des valeurs de bonus (u8 en V2, u16 en V3) est exclue : elle est
identique en Ep1 et Ep2 du GC (doc 320).

| Table | N | H | VH | U |
|---|---|---|---|---|
| Sous-types d'armes (base, durée) | 0 + 54 / 120 | 70 + 54 | 63 + 87 | 60 + **120** |
| Taux par ennemi (0x64 × 10) | 0 | 0 | 0 | **180 / 1000** |
| Mesetas des ennemis | 0 | 0 | 21 / 2000 | 0 |
| Mesetas des caisses | 200 / 200 | 200 | 200 | 200 |
| Classes d'outils (28 × 10) | 1825 / 2800 | 1846 | 2470 | 2420 |
| Techniques, niveaux | 820 + 1760 | 1557 + 2499 | 1737 + 2292 | 1830 + 3316 |
| Étoiles des unités | 39 / 100 | 74 | 100 | 76 |
| Classes des caisses | 230 / 700 | 212 | 212 | 220 |
| Grind, fentes, spéciaux | identiques (sauf armure/bouclier : 5 en N, 40 en VH) | | | |

Exemples, Ultimate, Viridia :
- taux par ennemi : rt 3 de 35 à 25 %, rt 18 de 40 à 15 %, rt 22 et 23 de 90 à 45 % ;
- mesetas des caisses, zone 1 : DC 280–320, GC 60–150 ;
- étoiles des unités : DC 7 à 11 selon la zone, GC 8 partout.

Tout se transpose tel quel : même disposition, et l'outil de la phase 202 le fait déjà pour l'Ep2.

## 4. ItemPMT

Trois jeux : Ver.2 d'origine (v2), disque (EP), GC. Objets de même code.

| Famille | Communs | Changés par l'EP | Changés par le GC | Les deux | GC = EP |
|---|---|---|---|---|---|
| Armes | 233 | 112 | 218 | 112 | 15 |
| Armures | 53 | 3 | 15 | 1 | 36 |
| Boucliers | 58 | 17 | 19 | 14 | 36 |
| Unités | 68 | 30 | 32 | 14 | 29 |
| Mags | 57 | — | 4 (activation 75 → 50) | | |
| Outils | 96 | 0 | 70 (surtout les prix : disques 1000 → 5000) | | |

Armes :
- L'EP a monté les griffes et les poings de 300 à 500 d'ATP et de 100 d'ATA.
  - SILENCE CLAW : v2 265–285, ATA 39 ; EP 565–585, ATA 139 ; GC 335–345, ATA 50.
  - GOD HAND : v2 320–330 ; EP 820–830 ; GC 580–700.
- Le GC baisse souvent l'ATA (médiane 0,31 du disque quand elle bouge) et monte le grind des rares.
  - DURANDAL : 300–335, grind 9 → 300–376, grind 37.
  - DRAGON SLAYER : 270–300 → 345–352, grind 34.
  - KALADBOLG : 280–310, grind 9, ATA 55 → 260–320, grind 25, ATA 45.
- Le GC baisse aussi l'ATP max de 112 armes communes (SPREAD NEEDLE 245 → 110, S-BEAT'S BLADE 322 → 220).

Protections : boucliers GC plus faibles (DFP et EVP médians 0,38 du disque sur 17 lignes). Exemple : 010227, 165/277
→ 130/212, mais niveau 180 → 107.

**Bornes** : tout tient dans les champs V2.
- Armes GC : ATP max 900, ATA 70, besoins ≤ 999, grind ≤ 255.
- DC : ATP max 1060, ATA 254.
- Armures : DFP/EVP ≤ 248 sur GC, 335 sur DC.

## 5. Ce qui ne passe pas tel quel

| Quoi | Pourquoi | Réponse |
|---|---|---|
| Index des bonus de stats (`stat_boost`) | table DC de 64 entrées, GC de 52 ; 22 index diffèrent ; 13 contenus GC absents du DC | réindexer par contenu ; ajouter les 13 entrées si le tampon 0x6800 le permet (à mesurer avec les ajouts des phases 176+) |
| Bonus de MST des armes (champ V3 `mst`, 83 armes) | absent du V2 | code : un tableau dans l'extension, lu là où l'ATP de l'arme s'applique |
| Bonus de techniques (`tech_boost`, 24 armes, 16 armures) | absent du V2 | code, plus gros |
| Niveaux max de technique par classe (`max_tech_level`) | V3 : par technique et par classe (ex. Anti : HUmar 4, FOmar 6) ; DC : règle codée (15 hors force, 30 ; 8C1C93B8) | code, dans la copie `ext179` de 8C1C93B8 |
| Étoiles (`star_value`) | ids différents (premier id 0x4E DC, 0x94 GC) | par id DC, déjà fait pour les objets ajoutés |
| Objets GC sans équivalent | 557 codes d'armes, 82 protections, 10 mags, 69 outils absents de l'ItemPMT DC (Ep2, rang S, objets GC) ; voir `analysis/objets-absents.tsv` (251 absents, 76 variantes) | hors de cette tâche : seules les lignes communes changent ; les ids propres d'`items176` gardent les valeurs GC qu'ils ont déjà |
| Rares Ep1 sans code DC | 3 (§2) | case vide, comme en phase 202 |
| Disque déjà EP | reprendre le GC efface l'EP sur 112 armes, 14 boucliers, 14 unités | d'où l'option du §7 |

## 6. Coût

| Partie | Disque | Mémoire | Outil | Tests |
|---|---|---|---|---|
| ItemPT, ItemRT Ep1 | aucun : 40 entrées remplacées à leur place, même taille d'AFS | aucun | `build_item_pt` et `build_item_rt` sur `ItemPT{d}{s}` | entrée par entrée contre le GC, codes DC valides, sections et difficultés |
| ItemPMT, lignes communes | aucun (valeurs en place) ; `stat_boost` + 13 × 6 octets | tampon 0x6800 à vérifier | `build_pmt` de `items176`, recopie des champs GC des lignes communes | champ par champ, bornes V2 |
| MST, tech_boost, niveaux max | quelques Ko d'extension | négligeable | tableau généré du GC | essai qemu des fonctions recompilées |

## 7. Proposition : une seule option, « équilibrage GC »

- Nom et forme : `--equilibrage ep|gc` sur la ligne de toute chaîne de construction, comme `--regle-off`. Un module
  unique, `tools/dc/equilibrage.py`, retire l'option avant `zone154` et expose `gc()`. Chaque table (les nôtres et celles
  de Lieux : BattleParam, PlyLevelTbl) teste `equilibrage.gc()` à la construction. Le journal affiche le choix.
- Défaut : `ep` (le disque d'aujourd'hui). On passe le défaut à `gc` sur décision de l'utilisateur, après le banc de la
  coordination (doc 380).
- L'Enhancement Pack reste possible : `ep` ne touche aucune table. Le choix se fait par table entière, jamais à moitié.
  Monstres, armes et butin suivent la même option, donc on ne peut pas mélanger des monstres GC et des armes EP.
- Une option de construction plutôt qu'un octet du bloc 250 : les tables sont des fichiers du disque, lus avant tout code
  de l'extension. Les parties codées (MST, tech_boost, niveaux max) suivent la même option et n'ont pas d'octet.

## 8. Découpage proposé

| Phase | Doc | Contenu |
|---|---|---|
| 256 | 376 | cette étude |
| 257 | 377 | `tools/dc/equilibrage.py` (option, journal, test), sans table ; à fusionner tôt, Lieux s'en sert |
| 258 | 378 | ItemPT et ItemRT de l'épisode 1 depuis le GC (40 + 40 entrées), avec l'option |
| 259 | 379 | ItemPMT : lignes communes (armes, armures, boucliers, unités, mags, outils) et réindexation de `stat_boost` |
| 270 | 390 | mesure du tampon ItemPMT et des 13 bonus de stats ajoutés |
| 271 | 391 | bonus de MST des armes (code) |
| 272 | 392 | niveaux max de technique par classe (code, copie `ext179`) |
| 273 | 393 | bonus de techniques des armes et armures (code) |
| 274 | 394 | contrôle croisé avec le banc de la coordination (doc 380) : taux de rares mesurés, ATP effective |
| 275–279 | 395–399 | réserve : rares Ep1 manquants (RICO'S EARRING), corrections issues du banc |
