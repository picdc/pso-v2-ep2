# 03 — Code GC, code DC et décompilations existantes

_Rédigé le 2026-12-12 (phase 141, étude). Exécutable GC étudié : `disc/extract/files/PsoV3.dol`
(Europe, GPOP8P). Décompilation DC : `pso-v2-decomp` (état final de la phase 139). Décompilation GC
tierce : `pso-v2-decomp/tools/external/pso-gc` (US, GPOE8P), lue pour les faits seulement._

Niveaux employés :

- **vérifié** : lu dans l'image par un script du brouillon, chiffre reproductible ;
- **supposé** : déduction plausible, non relue instruction par instruction.

Scripts (tous lancés en `python3 -I`) : `pso/scratch/p141/code/`. Tables longues : `analysis/` (liste
au §8).

## 0. Résumé

- pso-gc est **peu avancé** : 2 283 fonctions nommées sur 27 573 (8 %). Aucun objet du jeu n'est
  « Matching ». Environ 6 800 fonctions ont un corps C (341 Ko, 8 % du texte), découpées en
  3 197 fichiers d'une fonction. Seule une dizaine de fichiers contient du vrai code de classe.
- Le code de jeu GC est **le même source que le DC, recompilé** pour PowerPC et enrichi. Mêmes
  chaînes de classes, même ordre des vtables (93 % d'accord sur les surcharges), mêmes constantes
  flottantes (73 à 100 % des constantes d'une classe se retrouvent sur DC).
- Les décalages de champs **diffèrent** : `TObject` fait 0x1C octets sur GC, 0x20 sur DC. Les tailles
  d'objets sont presque toutes différentes. Les offsets GC ne se reportent pas tels quels.
- Les ennemis Ep2 dérivent tous de bases qui existent sur DC (`TObjEneDD_ST`, `TObjEnemy`,
  `TObjEnePackBase`, `TObjEnemyCustom`). La création passe par les mêmes tables `CreationEntry`,
  étendues à 36 zones.
- Méthode recommandée : **réécrire en C++ pour mwshc à partir du PPC**, en partant de la classe sœur DC
  déjà prouvée. L'outil qui manque est un **apparieur de fonctions GC↔DC**. Un prototype apparie déjà
  2 380 fonctions (447 Ko de PPC) à des noms DC.

## 1. Avancement de pso-gc (question 1)

### 1.1 Chiffres (vérifié)

| Mesure | Valeur | Source |
|---|---:|---|
| Fonctions dans `symbols.txt` | 27 573 (27 561 en `.text`) | `config/GPOE8P/psov3/symbols.txt` |
| dont nommées (pas `fn_`) | 2 283 (8,3 %) | idem |
| dont noms factices `Classe__vtN` (slot N d'une vtable) | 711 | idem |
| dont `ret_*` (fonctions vides) et `handle_6x*` (sous-commandes) | 157 et 145 | idem |
| dont noms décorés CodeWarrior (`__ct__`, `method__7TObjectFv`…) | ~680 | idem |
| Vtables nommées `__vt__…` | 222 | idem |
| Fonctions du jeu (avant le SDK, US < 8036F8BC) | 24 304 | idem |
| Objets déclarés au build | 3 461 `NonMatching`, 42 `Matching` | `configure.py` |
| Objets `Matching` | 42, **tous du SDK** (`os/`, `db/`, `base/`) | idem |
| Fichiers source | 4 371, dont 928 coquilles `gen/` (un `#include`) | `src/` |
| Fichiers « carve » (une ou quelques fonctions) | 3 197 | `src/pso/pso_carve_*.cpp` |
| Fonctions `fn_XXXXXXXX` avec un corps C | 6 796, 341 372 octets PPC | script `gc_cov.py` |
| Fichiers de classe avec du vrai code | ~10 : `TProtocol` (1 125 lignes), `TTcpSocket`, `TMainTask`, `TObject`, `THeap`, `TSocket`, `PSOV3Encryption`, `item_param`, `item_pmt`, `TItemShoot` | `wc -l` |
| Autres fichiers de classe | ~234 coquilles (un destructeur vide) | idem |
| Compilateur déclaré | `mw_version: GC/2.6`, `mw_comment_version: 10` | `configure.py`, `config.yml` |

Conclusion : pso-gc donne surtout des **noms** (2 283) et un découpage en unités. Il n'apporte presque
pas de logique de jeu exploitable. Notre DC en a déjà tiré parti : 2 517 noms de
`symbols/method-names.csv` ont la provenance `pso-gc`.

### 1.2 Passer des adresses US aux adresses EU (vérifié)

Le texte EU (8000F740, 0x423A80 octets) est plus court de 0xD60 octets que le texte US. Le décalage
change par morceaux. Méthode utilisée (`euus.py`, `usmap.py`, `usmap2.py`) :

1. Ancres : les ctor et dtor nommés par pso-gc (`__ct__N…`, `__dt__N…`) sont retrouvés en EU par le
   nom de classe (chaîne écrite par le ctor, §2.3). 581 ancres, dont 360 fonctions.
2. **358 ancres sur 360 ont exactement la même taille** en US et en EU : le code est identique.
3. Chaque fonction nommée US prend le décalage de l'ancre la plus proche. On l'accepte si une fonction
   EU de même taille commence là.
4. Pour le SDK, un vote par bloc de 64 Ko choisit le décalage le plus fréquent.

| Zone | Décalage EU − US |
|---|---|
| texte du jeu, début (8001xxxx) | +0x78 |
| texte du jeu, 801Dxxxx–801Exxxx | +0x58C à +0x63C |
| texte du jeu, 8020xxxx–8035xxxx | −0x604 à −0xCF4 |
| SDK Dolphin (8036xxxx–803Exxxx) | −0x1510 à −0x1544 |
| fin du texte (8040xxxx–8043xxxx) | −0xFF4 à −0xD6C |
| `.data` (vtables) | +0x2E0 à +0xF50 |

Résultat : **2 004 noms US sur 2 271 placés en EU** (1 592 par ancre, 412 par bloc ; 23 de plus
sans taille égale). Table : `analysis/pso-gc-us-vers-eu.tsv`. Les 243 restants sont surtout dans le
SDK et la MetroTRK. Une signature d'octets ferait mieux, mais nous n'avons pas l'exécutable US.

## 2. Structure de PsoV3.dol (question 2)

### 2.1 Sections (vérifié, en-tête DOL)

| Section | Adresse | Taille | Contenu |
|---|---|---:|---|
| T0 `.init` | 8000C000 | 0x2520 | démarrage, `memcpy`, MetroTRK |
| D0, D1 | 8000E520 | 0x740 + 0xAE0 | `extab`, `extabindex` (exceptions C++ CodeWarrior) |
| T1 `.text` | 8000F740 | 0x423A80 | code |
| D2, D3 | 804331C0 | 0x100 + 0x20 | `.ctors`, `.dtors` |
| D4 `.rodata` | 804332E0 | 0x4D5E0 | chaînes, constantes |
| D5 `.data` | 804808C0 | 0x7E720 | vtables, tables de création, sauts |
| bss | 804FEFE0 | 0xDE484 | |
| D6 `.sdata` | 805CE800 | 0x23E0 | petites données (`r13` = 805D6800) |
| D7 `.sdata2` | 805D3F40 | 0x9500 | constantes flottantes (`r2` = 805DBF40) |

`r2` et `r13` sont lus dans `__init_registers` (8000C178). Le jeu va de 8000F740 à ~8036E378 (EU) ;
le SDK Dolphin commence à `PPCMfmsr` (8036E378 EU, 8036F8BC US).

### 2.2 Compilateur et bibliothèques

- **CodeWarrior pour GameCube (vérifié par l'image, version supposée)** : sections `extab`/`extabindex`,
  vtables à deux mots nuls en tête (comme sur DC), 15 106 `lmw`/`stmw`, 4 252 `psq_l`/`psq_st`
  (sauvegarde des registres flottants en paires, propre au Gekko) et aucune opération « paired single »
  arithmétique dans le jeu. Version 2.6 : donnée par pso-gc (supposé).
- **Bibliothèques (vérifié par les chaînes)** : Dolphin SDK (« Dolphin OS $Revision: 54 $ », `DVDRead`,
  `OSLink`), MetroTRK for GAMECUBE v0.10, CRI Middleware (ADXT/GC 8.05, ADXF/GC 6.24, CVFS/GC 2.24,
  SJ/GC 6.07, LSC/GC 2.07, GCRNA 0.97, MFCI/GC, GCCI ; juin 2002), réseau AVE-TCP 6.0 d'ACCESS
  (Ver 1.16.1, oct. 2002, « SDKVER 12Dec2001Patch3 »), navigateur ACCESS (ASK), `mcFsGc`, `ntInf`,
  `ntUtl`.
- **Ninja GC (supposé)** : noms de sources `gjSystem.c`, `gjLight.c`, `nuReLoadTexture.c` ; aucune
  chaîne `nj…` de fonction. La couche Ninja existe sous un autre préfixe (`gj`, `nu`).
- Les 148 fichiers `.rel` du disque sont des **données** au format SEGA (chaîne en tête, table de
  relocations en fin), pas des modules Dolphin (vérifié sur `AdEnding.rel` et `Bo01EnCam.rel`).

### 2.3 Classes, noms et vtables (vérifié)

- **Pas de RTTI.** Le nom de classe est une chaîne de `.rodata`, pointée par un mot de `.sdata`. Le
  ctor écrit ce pointeur en +0 de l'objet. Exemple, `TObject_ctor` GC (8022A424) :
  `lis r5,0x804D ; addi r0,r5,-0x3B80 ; stw r0,0x18(r3)` (vtable 804CC480 en +0x18) puis
  `lwz r0,-0x6ECC(r13) ; stw r0,0(r3)` (nom « TObject »). C'est le schéma DC (vtable en +0x18).
- **Vtables** : `{0, 0, slots…}`, comme sur DC. Le script `gc_classes.py` en trouve **1 549**
  candidates dans `.data` ; **1 004 sont nommées** (978 par le ctor, 26 par la chaîne de parenté DC,
  §3). Le DC en a 1 148. Table : `analysis/gc-vtables.tsv`.
- **Piège** : une vtable est souvent suivie d'une table de sauts (`switch`) qui pointe aussi dans le
  code. On borne la vtable au premier mot adressé par du code (paire `lis`/`addi`), puis on l'étend
  jusqu'au nombre de slots du parent.
- Certaines classes n'ont pas de vtable propre : leur nom est réécrit après construction (ex.
  `TWindowMenuTeamStatus`, fonction 8033822C, qui ne fait que poser le nom et des champs). La liste
  naïve `classes-gc.txt` les compte comme classes.
- La liste naïve se trompe aussi dans l'autre sens : `TWindowBase`, `TWindowTimer`, `TLockOnCursor`,
  `TShopKeepItemWindow`… y sont « GC seulement » alors qu'elles ont une vtable sur DC.

### 2.4 Nombre de fonctions

- pso-gc (analyse dtk, US) : **27 561** fonctions de texte, dont 24 304 dans le jeu (vérifié dans son
  fichier).
- Notre scanner (`ppc.py` : cibles de `bl`, pointeurs de données vers le code, prologues) : 30 849
  débuts, dont 27 350 dans le jeu. C'est une borne haute : il compte des cibles de `switch`.
- Estimation retenue : **~27 500 fonctions, ~24 300 dans le jeu** (DC : 20 087, dont ~13 900 de jeu).
- Taille : jeu ~3,53 Mo de PPC, bibliothèques ~0,81 Mo.

### 2.5 Création des ennemis et des objets (vérifié)

Même structure que le DC (`CreationEntry`, docs/arch/35-cartes.md §5.4), en gros-boutiste :
`{u16 type ; u16 0 ; create ; f32 distance² ; u32 flags}`, fin à `type == 0xFFFF`.

| Table | Adresse GC | Zones | Entrées | Équivalent DC |
|---|---|---:|---:|---|
| ennemis (et PNJ) | 804991A8 | 36 | 307 | 8C2FA308 `enemy_create_tables` (18 zones) |
| objets de carte | 804C2358 | 36 | 1 855 | 8C2F7920 `object_create_tables` (18 zones) |

- Zones 0 à 17 : l'Ep1, dans le même ordre que sur DC (0 ville, 1–2 forêt, … 11–14 boss, 15 salon,
  16–17 combat). Zones 18 à 35 : l'Ep2.
- Les types Ep1 gardent leur numéro (0x40 Moja → `TObjEneMoja`, 0x43 `TObjEneBm5Wolf`, 0xC0
  `TBoss1Dragon`…).
- Types Ep2 : 0xD4 `TObjEneMe3StelthReal`, 0xD5 `TObjEneMerillLia`, 0xD6 `TObjEneBm9Mericarol`,
  0xD7 `TObjEneBm5GibonU`, 0xD8 `TObjEneGibbles`, 0xD9 `TObjEneMe1Gee`, 0xDA `TObjEneMe1GiGue`,
  0xDB `TObjEneDelDepth`, 0xDC `TObjEneDellBiter`, 0xDD `TObjEneDolmOlm`, 0xDE `TObjEneMorfos`,
  0xDF `TObjEneRecobox`, 0xE0 `TObjEneMe3SinowZoaReal`, 0xE0 en zone 35 `TObjEneEpsilonBody`,
  0xE1 `TObjEneIllGill`.
- Boss Ep2 : 0xC0 `TBoss5Gryphon` (zone 30, même type que le Dragon), 0xCA `TBoss6PlotFalz` (31),
  0xCB `TBoss7DeRolLeC` (32), 0xCC `TBoss8Dragon` (33).
- Nouveau : le type 0x33 `TObjNpcEnemy` est présent dans toutes les zones ; les PNJ Ep2 (0xF0–0xFD)
  utilisent `TObjNpcNgcBase` et quelques classes nommées (`TObjNpcKenkyu`, `TObjNpcHosa`…).
- Une fabrique type (Moja, 800AF418) fait `new(0x20)` + ctor 800F6254, puis `new(0x40C)` + ctor de
  la classe. La taille 0x40C est celle de `TObjEneMoja` GC.

Table complète (zone, type, fabrique, classe, distance, flags) : `analysis/gc-tables-creation.tsv`.

## 3. Classes communes : même source ? (question 3)

### 3.1 Méthode

`compare.py` joint les vtables GC nommées et `symbols/class-hierarchy.csv` du DC (1 138 classes
nommées). Il compare le parent, le nombre de slots, la taille et, slot par slot, le fait d'être
**surchargé ou hérité** du parent. Le slot 4 du DC (`TObject_log`, 8C033470, virtuel sur DC seulement,
déjà noté dans `symbols/method-names.csv`) est retiré pour aligner les deux tables.

### 3.2 Résultats (vérifié)

| Mesure | Valeur |
|---|---:|
| Classes communes (vtable nommée des deux côtés) | 674 |
| même classe parente | 667 (3 différentes, 4 inconnues) |
| même nombre de slots | 247 ; ±1 ou ±2 : 230 ; DC ≥ 3 de plus : 159 ; GC ≥ 3 de plus : 38 |
| accord surchargé/hérité, slot par slot | **15 018 / 16 091 (93,3 %)** |
| taille d'objet connue des deux côtés | 571 : GC plus petit 476, plus grand 65, égal 30 |
| écart de taille le plus fréquent | −4 (173 classes), −0x38 (116), −0x1C (96) |

Chaîne des personnages, identique des deux côtés :
`TObject < TObjBase < TObjColli < TObjMotion < TObjAction < TObjEnemy / TObjPlayer`.

| Classe | Vtable GC | Slots GC | Taille GC | Vtable DC | Slots DC (sans `log`) | Taille DC |
|---|---|---:|---:|---|---:|---:|
| `TObject` | 804CC480 | 4 | 0x1C | 8C26CAA4 | 4 | 0x20 |
| `TObjBase` | 804B9CF0 | 11 | — | 8C26C7FC | 13 | ≥ 0x88 |
| `TObjColli` | 804AFD20 | 12 | — | 8C26D6EC | 14 | 0xE4 |
| `TObjMotion` | 804A7918 | 12 | — | 8C26C7B8 | 14 | 0x134 |
| `TObjAction` | 80480A08 | 77 | — | 8C26D23C | 85 | ≤ 0x350 |
| `TObjEnemy` | 80497F88 | 81 | — | 8C26C4FC | 88 | 0x390 |
| `TObjPlayer` | 804C403C | 78 | 0xDB8 | 8C26C83C | 86 | 0xC7C |
| `TObjEneBm5Wolf` (Ep1) | 80492608 | 105 | 0x46C | 8C26E120 | 111 | 0x488 |
| `TObjEneSaver` (Ep1) | 80490E80 | 81 | 0x3CC | 8C271854 | 88 | 0x3E8 |
| `TBoss1Dragon` | 804815A0 | 105 | 0x8BC | 8C26E2E8 | 111 | 0x880 |
| `TWindowBase` | 804CE408 | 4 | — | 8C272C30 | 4 | 0x68 |
| `TWindowMenu` | 804D09D0 | 4 | 0x8C | 8C27A088 | 4 | 0x9C |
| `TWindowCtrl` | 804CEE90 | 4 | 0xE8 | 8C272C50 | 4 | 0xB8 |
| `TWindowMainMenu` | 804D06D0 | 8 | — | 8C27DB54 | 4 | 0x9C |
| `TShopWindowBase` | 804CA760 | 10 | — | 8C274D0C | 5 | 0x2C |

Lecture :

- Les écarts de slots naissent à quelques endroits seulement : `TObjBase` (−2), `TObjAction` (−6 de
  plus), `TOKey`, `TOMine`, `TShopWindowBase` (+5), `TWindowMainMenu` (+4). Les filles héritent de
  l'écart. Le DC a donc quelques virtuelles de plus dans le tronc commun, la GC en a ajouté dans
  l'interface.
- Les tailles diffèrent presque toujours. `TObject` fait 0x1C sur GC (allocation `li r3,0x1C`, ctor qui
  écrit jusqu'à +0x18) contre 0x20 sur DC : **tous les champs hérités sont décalés de −4 au moins**.
  Supposé : alignement de 8 sur SH-4, ou champ ajouté côté DC.

### 3.3 Constantes flottantes (vérifié, `floats.py`)

Constantes chargées par les méthodes propres de la classe (slots non hérités). GC : `lfs`/`lfd` via
`r2` ou `lis`. DC : réserves de littéraux (`mov.l`, `mova`).

| Classe | Fonctions propres GC / DC | Octets GC / DC | Constantes communes |
|---|---|---|---|
| `TObjEnemy` | 8 / 6 | 1 548 / 894 | 3 sur 3 (0.1, 30, 40) |
| `TObjEneBm5Wolf` | 27 / 26 | 3 268 / 2 580 | 8 sur 11 (−10, 0.3, 1.2, 3, 10, 20, 50, 400) |
| `TObjEneSaver` | 15 / 16 | 4 484 / 3 282 | 7 sur 8 (0.5, 10, 30, 150, 300, 600, 900) |
| `TBoss1Dragon` | 35 / 33 | 5 368 / 4 172 | 10 sur 11 (−5, 0.001, 2, 8, 12, 20, 25, 30, 400, 1000) |
| `TObjPlayer` | 33 / 32 | 5 788 / 3 922 | 4 sur 5 (0.1, 20, 150, 400) |

Les constantes « GC seulement » sont 1.0 (le DC utilise `fldi1`) et 10430.378 = 65536/2π (conversion
radians → angle 16 bits, faite autrement sur DC). Mêmes nombres de méthodes, mêmes constantes :
**c'est le même source C++, recompilé**. Le code PPC est ~1,57 fois plus gros que le SH-4 (médiane des
1 960 paires de slots ; 10 % < 0,82, 90 % < 2,42).

## 4. Classes propres au GC (question 4)

327 classes ont une vtable nommée sur GC et pas sur DC. `groups.py` les range en groupes. « Octets »
= slots non hérités + ctors + fonctions appelées **seulement** depuis ces fonctions (3 niveaux),
dans le jeu. C'est une borne basse : les aides partagées ne sont pas comptées.

| Groupe | Classes | Fonctions | Octets PPC | ≈ octets SH-4 (÷1,57) | Appels vers le jeu hors groupe | dont reconnus sur DC (prototype) | Appels vers bibliothèques |
|---|---:|---:|---:|---:|---:|---:|---:|
| ennemis Ep2 | 39 | 502 | 87 996 | 56 000 | 318 | 66 | 48 |
| boss 5–8 | 67 | 697 | 110 072 | 70 100 | 382 | 64 | 45 |
| objets de carte (Ep2, salon, fin en ligne) | 73 | 536 | 81 772 | 52 100 | 318 | 71 | 39 |
| interface | 110 | 750 | 111 036 | 70 700 | 383 | 30 | 28 |
| objets, techniques, effets | 5 | 35 | 6 212 | 4 000 | 58 | 16 | 18 |
| autres (fins, défi 4 joueurs, carte mémoire…) | 33 | 253 | 31 388 | 20 000 | 272 | 24 | 34 |

Détail par classe : `analysis/gc-classes-propres.tsv` (parent, taille d'objet, fonctions, octets,
appels, zones où la classe est créée).

**Dépendances (vérifié pour les parents, supposé pour le reste)** :

- Ennemis Ep2 : 33 classes sur 39 ont un parent présent sur DC. Ancêtres : `TObjEneDD_ST` (14),
  `TObjNpcMale` (7), `TObjEnemy`, `TObjEneDD_Damage`, `TObjAction`, `TObjEnePackBase`
  (`TObjEneMerillLia`, `TObjEneDolmOlm`), `TObjEnemyCustom` (`TObjEneMe1GiGue`). `TObjEneEpsilon` est
  une nouvelle base (sous `TObjEneDD_ST`) pour `TObjEneEpsilonBody`/`Guard`.
- Boss 5–8 : 64 sur 67 ont un parent DC (`TObject` 47, `TObjEnemy` 7, `TObjColli` 6,
  `TObjEneDD_ST` 3). Les plus gros : `TBoss6Type2` (12,5 Ko), `TBoss8Dragon` (9,7 Ko),
  `TBoss7DeRolLeC` (9,1 Ko), `TBoss6Type1`, `TBoss5Gryphon`, `TBoss6Mag`.
- Objets de carte : ancêtres `TObjBase`, `TODecorBase`, `TODoorBase`, `TObjColli`, `TOTrap`, `TOKey`,
  `TObjContainerBase`, `TObjAreaWarp`, `TORockCaveBrakable`, tous sur DC.
- Interface : 101 classes sur 110 descendent directement de `TObject` ; la plupart sont les écrans
  `TAd*GC` (titre, carte mémoire, choix du personnage) et `TChCr*` (création de personnage). Ces écrans
  remplacent les `TAd*` du DC (`TAdIspSelect`, `TAdSerialEntry`… n'existent pas sur GC) ; ils sont
  propres à la console et sans intérêt pour un portage.
- Bibliothèques : chaque groupe appelle 18 à 48 fonctions du SDK/Ninja GC (rendu, `memset`, son).
  Elles devront être remplacées par leurs équivalents Ninja/Kamui DC (supposé : surtout `nj*`).
- Les ressources (modèles `.nj`, `.bml`, textures `.gvm`) sont à convertir à part : hors de ce
  document.

## 5. Améliorations d'interface (question 5)

### 5.1 Liste (noms vérifiés ; rôle supposé d'après les noms et la parenté)

| Amélioration GC | Classes GC (vtable) | Ce qui existe sur DC |
|---|---|---|
| Échange entre joueurs | `TWindowSubTrade` 804DF818, `TWindowSubTradeMain` 804EEE68, `TWindowSubTradeMessage` 804F04A0, `TWindowTradeRequest` 804E3E58 | rien (aucune fonction « trade » dans `symbols/`) |
| Statut d'équipe détaillé | `TWindowPartyStatus` 804E8724 (fille de `TWindowSimpleStatus`), `TWindowMenuTeamStatus` (menu renommé) | `TWindowSimpleStatus` 8C272D00 |
| Menu principal refait | `TWindowMainMenu` (8 slots), `TWindowMainMenu1P` 804D3438, `TWindowMainMenu4P` 804D3460, `TWindowMenuMainMenu` 804DF32C | `TWindowMainMenu` 8C27DB54 (4 slots), `TWindowMainMenuCommand` 8C27DB70 ; `TWindowSubStatus`, `TWindowSubCustom`, `TWindowSubOption` absents du GC |
| Boutiques | `TShopDeleteItemWindow` (nouvelle) ; `TShopWindowBase` passe de 5 à 10 slots | 13 classes `TShop*` communes |
| Listes de quêtes | `TQuestListOnline`, `TQuestListChallenge` | `TQuestListOffline` 8C27A170 |
| Messages | `TWindowMessageScroll` (fille de `TWindowMessageQuest`), `TWindowMessageYesNo`, `TWindowCost` (fille de `TWindowMeseta`) | `TWindowMessageQuest` 8C2837F8, `TWindowMeseta` 8C280A00, `TWindowMenu_create_yes_no` 8C157050 |
| Tableau d'informations | `TWindowSubInformationBoard` (objet de 0x914 octets) | rien |
| Carte de visite reçue, photo | `TWindowGetComCard`, `TWindowSnapShot` | `TWindowSubComCard` 8C282330 |
| Écran partagé à 4 joueurs | `TWindowCtrlPlayer`, `TWindowCtrlScreen`, `TWindowCtrlClipOut`, `TWindowCtrlSub`, `TObjBagWarnWin4P`, `TChallenge4P*` | `TWindowCtrl` 8C272C50 (un seul joueur) |
| Fenêtres de mort, d'étage, solo | `TObjDeadListWin`, `TObjNewFloorWin`, `TObjSoloPlayWin` | supposé : déjà sur DC (classes `TObj*Win` communes : 7) |

Le radar (`TRaderMapCore`, 3 méthodes propres des deux côtés) et la fenêtre d'état (`TWindowStatus`)
sont communs ; la GC ajoute seulement une liste de tâches `TL_RADERMAP` (supposé : ordre de rendu).

### 5.2 Coût de portage de cinq améliorations

Taille = fermeture du code propre (`feature.py`, détail `analysis/gc-ui-fonctions.tsv`). C'est une
**borne basse** : les aides partagées, les textes et le réseau ne sont pas comptés.

| Amélioration | Code GC | ≈ SH-4 | Appels externes (jeu) | Classes et adresses DC à toucher |
|---|---:|---:|---:|---|
| Statut d'équipe (`TWindowPartyStatus`) | 6 fonctions, 688 o | ~0,45 Ko | 20 | fille de 8C272D00 `TWindowSimpleStatus` (ctor 8C0E35F8) ; placement par 8C0DD37C `TWindowCtrl_update_simple_status_windows` ; `WindowDef` comme 8C313274 `TWindowSimpleStatus_window_def`. **Le moins cher.** |
| Messages défilants, oui/non, coût | 10 fonctions, 852 o | ~0,55 Ko | 16 | `TWindowMessage` (vtable 8C275440), `TWindowMessageQuest` (vtable 8C2837F8), `TWindowMeseta` (vtable 8C280A00), 8C157050 `TWindowMenu_create_yes_no`. Facile. |
| Carte de visite reçue + photo | 17 fonctions, 2 372 o | ~1,5 Ko | 60 | `TWindowSubComCard` (vtable 8C282330) (ctor 8C1D2A3C) ; 8C0DB938 `TWindowBase_draw_frame`. La photo dépend de la carte mémoire GC : à écarter. |
| Échange (trade) | 33 fonctions, 3 736 o | ~2,4 Ko + réseau | 60 (3 reconnus) | nouvelle commande du menu : pages 8C325BC0/8C325B60, cas dans 8C18C3A0 `TWindowMainMenu_handle_confirm`, grisage 8C18CED4 `TWindowMainMenu_try_create_command` ; listes d'objets comme `TWindowSubItem` (ctor 8C1A331C). Il faut aussi des sous-commandes 6x et le serveur (newserv) : **le plus cher**. |
| Menu principal GC | 57 fonctions, 7 556 o | ~4,8 Ko | 60 | remplace 8C27DB54 `TWindowMainMenu` (unité prouvée 8C18C064–8C18D344) ; 8C4EC8E0 `window_main_menu` ; textes `language_text[11]`. Coût moyen ; intérêt faible si l'on garde le menu DC. |

Pour mémoire : boutiques GC 94 fonctions (14,4 Ko PPC) ; écran partagé 66 fonctions (10,4 Ko), non
portable en pratique (une seule vue sur DC).

## 6. Méthode de portage (question 6)

### 6.1 Options

- **(a) Relire le PPC et réécrire en C++ pour mwshc.** C'est notre méthode de preuve. Elle marche ici :
  même source, mêmes constantes, même ordre des vtables. Mais il faut refaire tous les offsets (−4 dès
  `TObject`, puis d'autres écarts).
- **(b) Partir de la classe sœur DC.** Pour un ennemi Ep2, la base (`TObjEneDD_ST`, `TObjEnemy`…) est
  déjà prouvée sur DC, avec ses champs nommés. On écrit seulement les méthodes propres, en lisant le
  PPC pour la logique et le DC pour les noms de champs et d'aides.
- **(c) Recompiler le PPC tel quel** (émulation, traduction binaire) : exclu, taille et performance.

**Recommandation : (b) guidée par (a).** Ordre : 1) apparier GC↔DC ; 2) traduire les offsets de la
classe de base (table de correspondance des champs, à tirer des accès aux mêmes champs dans des
fonctions appariées) ; 3) réécrire les méthodes propres en C++ mwshc ; 4) vérifier par comportement
(pas d'appariement à l'octet possible, il n'y a pas de binaire DC cible).

### 6.2 Outils manquants

1. **Export Ghidra de PsoV3.dol.** Ghidra 12.1.2 est présent. Il n'a pas été lancé ici (supposé
   faisable : import brut par section, `PowerPC:BE:32:Gekko_Broadway`, `r2`/`r13` fixés). Il donnerait
   des bornes de fonctions fiables, les sauts et un C lisible.
2. **Apparieur de fonctions GC↔DC** (prototype `match.py`, ci-dessous).
3. **Table de correspondance des champs** GC↔DC par classe (offsets), tirée des paires appariées.
4. **Table des aides du SDK GC → Ninja DC** (rendu, son, fichiers), à écrire à la main.

### 6.3 Prototype d'apparieur (vérifié)

`match.py` combine trois sources :

1. **Vtables** des 674 classes communes : slot i GC ↔ slot i DC (sans `TObject_log`), avec vote.
2. **Chaînes uniques** citées par une seule fonction de chaque côté (199 chaînes communes).
3. **Propagation par les appels** : les listes d'appelés de deux fonctions appariées sont alignées
   (`difflib`) ; une paire est retenue si deux appariements la votent ou si la fonction fait ≥ 0x80
   octets, et si le rapport de tailles va de 0,8 à 3.

| Résultat | Valeur |
|---|---:|
| Fonctions appariées | 2 380 (vtables 1 960, chaînes 98, appels 322) |
| Octets GC couverts | 446 676 (10 % du texte) |
| Octets DC couverts | 338 084 (13 %) |
| Contrôle par les noms pso-gc placés en EU (§1.2) | vtables : 381 bonnes, 17 « fausses » qui sont en fait des méthodes héritées nommées d'après la fille ; appels : 7 bonnes, 1 fausse |
| Cohérence des appels (appelés appariés ⊂ appelés DC) | 1 240 / 1 557 |

Table : `analysis/gc-dc-fonctions-correspondance.tsv` (adresse GC, adresse et nom DC, méthode).

Ce qu'un outil complet apporterait (supposé) :

- **Sens DC → GC** : nommer les fonctions GC avec nos 20 087 noms. Avec des bornes Ghidra, les
  références aux tables de données, les constantes flottantes et l'alignement des appels dans les deux
  sens, on peut viser 8 000 à 11 000 des ~13 900 fonctions de jeu DC. C'est 3 à 5 fois les 2 283 noms
  de pso-gc.
- **Sens GC → DC** : pour chaque fonction DC commune, sa version GC montre ce que la GC a corrigé ou
  ajouté. Pour le portage, l'apparieur trie le code GC en trois parts : **déjà sur DC** (rien à
  faire), **modifié** (diff de logique), **nouveau** (à écrire). Les classes propres (§4) n'ont
  aujourd'hui que 8 à 28 % de leurs appels reconnus ; un outil complet ferait monter ce chiffre et
  chiffrerait le portage au plus juste.
- Coût estimé de l'outil : 1 à 2 lots (export Ghidra headless, script d'appariement itératif, contrôle
  par les noms pso-gc).

## 7. Limites

- Bornes de fonctions GC heuristiques (cibles de `bl`, pointeurs, prologues) : tailles approchées.
- Noms de classes GC : 26 vtables abstraites sont nommées par la chaîne de parenté DC, pas par une
  chaîne GC.
- Les tailles de code (§4, §5) sont des bornes basses ; le rapport 1,57 PPC/SH-4 est une médiane.
- Les rôles des fenêtres (§5.1) sont déduits des noms et de la parenté, pas de la lecture du code.

## 8. Fichiers produits

- `analysis/gc-vtables.tsv` : 1 549 vtables GC (nom, source du nom, slots, parent, ctors, dtor, taille,
  présence sur DC).
- `analysis/gc-dc-classes-communes.tsv` : 674 classes communes (slots, tailles, parents, accord des
  surcharges).
- `analysis/gc-classes-propres.tsv` : 327 classes propres au GC (groupe, code, appels, zones).
- `analysis/gc-tables-creation.tsv` : tables de création GC (36 zones, ennemis et objets).
- `analysis/gc-dc-fonctions-correspondance.tsv` : 2 380 fonctions GC appariées à un nom DC.
- `analysis/pso-gc-us-vers-eu.tsv` : 2 271 noms pso-gc avec leur adresse EU.
- `analysis/gc-ui-fonctions.tsv` : fonctions des améliorations d'interface du §5.2.
- Scripts : `pso/scratch/p141/code/` (`dol.py`, `ppc.py`, `gc_classes.py`, `compare.py`, `floats.py`,
  `ctables.py`, `groups.py`, `feature.py`, `match.py`, `evalmatch.py`, `euus.py`, `usmap.py`,
  `usmap2.py`, `gc_cov.py`).
