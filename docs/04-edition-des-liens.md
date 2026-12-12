# 04 — Édition des liens : produire un binaire depuis la décompilation

_Étude de faisabilité, 2026-12-12 (chantier p141). Aucun fichier de `pso-v2-decomp` modifié. Scripts et
résultats : `pso/scratch/p141/link/` (§8). Convention : **mesuré** = compté par un script de ce chantier
ou lu dans l'image ; **supposé** = déduit, pas encore vérifié. Adresses : `8C…… nom`, comme dans
`docs/arch`._

## 0. En bref

- **Le code est presque entièrement en source.** 3 265 444 octets de code (étendues de fonctions,
  pools compris) : 98,45 % identiques à l'octet par une source ou un objet de bibliothèque, 1,54 %
  « near ». Les 965 820 octets de données n'ont **aucune** source fiable (mesuré).
- **La stratégie A marche déjà pour le code mwshc.** Prototype : 13 878 fonctions recompilées,
  réécrites en assembleur GNU avec 68 087 relocations symboliques, liées par `sh-elf-ld` à leur
  adresse, plus 273 blobs de l'image : **sha1 `cf11fa9e…` identique** à `dp_address.dec` (mesuré).
- **Deux pièges mesurés.** 27 noms globaux désignent deux objets différents selon la preuve ; GNU ld
  ignore l'addend RELA des `R_SH_DIR32` de mwshc (4 797 relocations, surtout les tables de saut).
- **Pointeurs.** 135 080 mots alignés de l'image tombent dans 8C010000..8C5DDC20. 121 246 sont déjà
  expliqués (relocations des preuves, vtables, pools, tables de saut). Résidu : 13 834 mots, dont
  ~2 400 vraiment ambigus (mesuré ; §2.4).
- **Place pour du code neuf.** Le tas `malloc9` va de 8C5DDC20 à 8D000000 ; dans les 23 vidages, il
  lui reste entre 1,65 et 2,77 Mio libres (mesuré). Le chargeur lit `DP_ADDRESS.JPN` **à sa taille
  réelle** (mesuré) ; la suite du décodage reste à vérifier.
- **Recommandation.** A complet d'abord (banc d'essai, sha1). Puis B : une **extension** liée à adresse
  fixe en haut de la RAM, prise sur le tas, chargée tôt, branchée par détours, vtables et tables de
  pointeurs. Puis C **ciblé** (déplacer une fonction ou une table précise avec toutes ses références).
  Le C complet (tout déplaçable) n'est utile qu'en dernier, et seulement pour le code.

## 1. État des sources (question 1)

### 1.1 Méthode

- Étendue d'une fonction = de son début au début suivant de `symbols/functions.csv`, bornée par les
  régions de `symbols/memory-map.csv`. Elle compte donc le pool et le bourrage.
- Classe d'une fonction = étiquette `// @addr` d'une preuve qui passe (règles de
  `tools/match_units.py`), sinon `// near`, sinon `symbols/handwritten-asm.csv`.
- `tools/coverage.py --no-append` donne les mêmes comptes de fonctions (13 886 jeu, 1 157 SHC, 4 756
  `sdk_matched`, 137 `sdk_src`, 2 assembleur).
- Script : `bytes_coverage.py` ; sortie `covered.bin` (carte octet par octet).

### 1.2 Résultat (mesuré)

Fichier `DP_ADDRESS.JPN` décodé : 4 231 264 octets, 8C010000..8C419060.

| Classe | Fonctions | Octets | Part du fichier |
|---|---:|---:|---:|
| **Source compilable, identique** | | **2 436 542** | 57,6 % |
| … mwshc / r3 / r3ide, jeu (`matched`) | 13 837 | 2 286 012 | |
| … mwshc, initialiseurs statiques (`sinit_text`) | 41 | 10 144 | |
| … SHC, îlots du jeu (`shc_matched`) | 1 106 | 127 538 | |
| … SHC, sources de `sdk_text` (`sdk_src`) | 137 | 12 848 | |
| **Objet de bibliothèque, identique (pas de source)** | | **778 358** | 18,4 % |
| … Katana SDK (`sdk_matched`, îlots `katana:`) | 4 780 | 761 672 | |
| … NETSDK104 (SYSROF) | 31 | 9 578 | |
| … runtime Metrowerks `MSLRuntimeDC.LIB` | 44 | 7 108 | |
| **« near » (équivalente, pas à l'octet)** | **102** | **50 184** | 1,2 % |
| … jeu mwshc / îlots SHC / `sdk_text` | 40 / 31 / 31 | 26 384 / 12 012 / 11 788 | |
| Assembleur à la main | 2 | 236 | |
| Rien (`FUN_` du jeu) | 5 | 124 | |
| **Total code** | 20 085 | **3 265 444** | 77,2 % |
| **Données hors fonctions** | — | **965 820** | 22,8 % |
| … vtables (8C26C140..8C28D390) | | 135 760 | |
| … `game_data` (8C28FB30..8C34D000) | | 775 376 | |
| … données SDK dans `sdk_text` (8C34D000..8C34D788, 8C404278..8C410F5C, îlots) | | 39 660 | |
| … charge utile 8C407A58 `payload_mainana` | | 15 012 | |
| … fin du fichier (8C418C84..8C419060) | | 12 | |

Notes :

- 8C418C90 `mpvdec_DecBpicMb` (976 octets) est hors de `sdk_text` dans `memory-map.csv`, mais
  `sdk-matches.csv` le donne identique à `sofdec.elf.lib` : il est compté avec les bibliothèques.
- Une bibliothèque identique suffit pour lier : l'original a lié ces mêmes membres. Il n'y a pas de
  source C, mais l'objet est là (`tools/external/`).
- « near » veut dire : même source probable, octets différents. L'équivalence n'est **pas prouvée**.
  Pour un binaire jouable, ces 102 fonctions restent en octets de l'image (§4).

## 2. Données et pointeurs (question 2)

### 2.1 Comment les données sont représentées aujourd'hui (mesuré)

- **Dans l'image seulement.** Aucune source ne produit les vtables, les chaînes, les tables ni le
  `.data`. Les CSV en donnent la structure : `vtables.csv` (1 147 vtables, entrées à +8),
  `data-tables.csv` (77 tables typées), `globals.csv` (6 014 globales, dont 1 425 typées pointeur),
  `jump-tables.csv` (525 tables : 498 de mots absolus mwshc, 27 relatives `braf` SHC).
- **Ce que les preuves émettent.** Un objet mwshc est un ELF32 SH relogeable (mesuré). Une section
  `.text` par fonction (code, pool, bourrage). Une section `.data` par chaîne littérale (`_@676`), une
  `.rodata` par RTTI, une `.vtables` par vtable définie, plus `.ctor`, `.init`, `.bss`.
- **Ces données de preuve ne valent pas l'image.** Adresse déduite des relocations du code, puis
  comparée (mesuré, 1 221 fichiers) : `.data` 42 019 octets identiques sur 49 826 placés ; `.vtables`
  544 identiques sur 83 736 (les preuves déclarent des classes partielles). 75 700 octets de données
  de preuve restent sans adresse connue. Conclusion : les données doivent venir de l'image (blobs) ou
  être générées depuis `symbols/`, pas des preuves.
- **Tables de saut.** Les 498 tables mwshc sont des mots absolus dans la section de la fonction
  (relocation sur la fonction avec addend) : elles suivent la fonction si on la déplace avec son objet.
  Les 27 tables SHC sont relatives : rien à reloger.
- **Pools mwshc.** Chaque appel et chaque globale passe par un mot du pool (`mov.l @(disp,pc)`), avec une
  relocation `R_SH_DIR32`. C'est le seul type émis (mesuré : 71 828 relocations des sections placées).
  SHC appelle souvent par `bsr` : un îlot SHC se déplace en bloc.

### 2.2 Les sections de démarrage (mesuré)

Le démarrage Katana lit deux tables de bornes. Toute édition des liens doit les régénérer.

| Adresse | Nom | Valeur | Rôle |
|---|---|---|---|
| 8C28FBD8 | `_D_ROM` | 8C2EDB10 | source de la copie D (vide ici) |
| 8C28FBF0 | `_B_BGN` | 8C419060 | début du `.bss` du jeu = fin du fichier |
| 8C28FBFC | `_B_END` | 8C5328A0 | fin du `.bss` du jeu |
| 8C400040 | `_BSG_BGN` | 8C5328A0 | début du `.bss` du SDK |
| 8C40004C | `_BSG_END` | 8C5DDC00 | fin du `.bss` du SDK |
| 8C400054.. | `_START_PSGSFD0x`… | 8C412A30… | sections Sofdec placées à part |

- 8C34D7C8 `_INITSCT` met à zéro 8C419060..8C5328A0 et 8C5328A0..8C5DDC00 (pools lus). Le `.bss` est
  donc effacé par le programme lui-même, pas par le chargeur.
- 8C03071C `system_init` appelle 8C379B88 `syMallocInit` avec un début calculé depuis `_BSG_END`
  (arrondi à 32 : 8C5DDC20) et une fin fixe 8D000000 (preuve `tests/mwshc/units/vt8C26C9D0.cpp`).
  Le tas se règle donc par une seule fonction prouvée.

### 2.3 Recensement des mots-pointeurs (mesuré)

Script `census2.py`. Tout mot aligné sur 4 de l'image dont la valeur tombe dans 8C010000..8C5DDC20
(fin du `.bss` du SDK, arrondie au début du tas). Les relocations connues sont celles des **preuves**
(objets mwshc compilés : 71 828 ; preuves SHC, bibliothèques, `sdksrc`, NETSDK : 16 813, lues par le
pilote de `tools/mw_compare.py`).

| Emplacement | Explication | Mots |
|---|---|---:|
| code | relocation d'une preuve (position et symbole exacts) | 88 385 |
| code | mot de pool lu par un `mov.l @(disp,pc)` (code non prouvé) | 957 |
| code | table de saut, vtable, globale | 49 |
| code | **non expliqué** | **348** |
| données | entrée de vtable (`vtables.csv`) | 31 405 |
| données | globale pointeur (`globals.csv`) ou relocation | 450 |
| données | **non expliqué** | **13 486** |
| **Total** | | **135 080** |

Autres comptes :

- 655 mots pointent dans la zone système 8C000000..8C010000. Elle ne bouge jamais : rien à reloger.
- 75 mots alignés sur 2 seulement, dans les données, ont une valeur dans la plage (structures tassées
  possibles).

### 2.4 Le résidu (mesuré, puis estimé)

Les 13 834 mots non expliqués, classés par leur cible :

| Cible | Données | Code | Lecture |
|---|---:|---:|---|
| début de fonction | 5 748 | 231 | tables de rappels, de commandes : pointeur presque sûr |
| début de chaîne (octet précédent nul) | 5 578 | 2 | tables de `char *` : presque sûr |
| globale ou table connue | 137 | 56 | presque sûr |
| début de vtable | 1 | 0 | sûr |
| données sans nom, alignée sur 4 | 1 743 | 8 | **ambigu** : début d'objet ou milieu ? |
| `.bss` sans nom | 173 | 7 | **ambigu** |
| milieu de fonction | 68 | 44 | **ambigu** (tables du SDK, bornes de sections) |
| autre (non aligné) | 38 | 0 | **ambigu** (fin de chaîne, sous-chaîne) |

- **Résidu ambigu estimé : ~2 400 mots** (2 022 dans les données, ~350 dans le code). La question
  n'est pas « pointeur ou pas » : une valeur 8C2…–8C5… qui ne serait pas un pointeur est rare. La
  question est « vers quel objet », quand la cible est au milieu d'un objet ou juste après sa fin.
- **Faux positifs possibles** : 46 mots ont une forme de texte Shift-JIS (`8C4x`, `8C5x` en octet de
  tête). Supposé : quelques dizaines au plus.
- **Faux négatifs** (pointeurs invisibles) : adresses calculées (base + grand décalage), moitiés de
  16 bits, mots non alignés. Non mesurables statiquement. Supposé : rares, mais chacun casse un
  binaire déplacé. Il faudra un contrôle à l'exécution (§4.3).
- Dans le code non prouvé, 348 mots restent : surtout `sdk_text` (table de bornes 8C400018.., tables
  Sofdec) et les 102 « near ».

### 2.5 Peut-on régénérer les données en objets relogeables ?

- **Oui, techniquement** : chaque mot devient `.long symbole+addend` dans un `.s`, le reste en
  `.byte`. Les vtables se génèrent depuis `vtables.csv` (adresses des méthodes) ; les chaînes depuis
  l'image ; les tables typées depuis `data-tables.csv`.
- **Le coût est le résidu de §2.4**, et le découpage en objets (où finit une table, où commence la
  suivante). Pour un déplacement ciblé (une table, une fonction), il suffit de la liste des mots qui
  pointent dans l'objet visé : elle se tire du recensement et se relit à la main.
- Mesure utile pour C (script `movable.py`) : sur 20 085 fonctions, 10 304 ne sont citées que par des
  relocations connues, 4 115 par des relocations et des vtables, 2 803 par au moins un mot non
  expliqué, 342 par un pool de code non prouvé ; 2 521 ne sont jamais citées par un mot absolu
  (appels `bsr` relatifs, SHC et SDK surtout).

## 3. Mini-expérience : prototype de la stratégie A (mesuré)

### 3.1 Ce qui a été fait

1. Compiler les 1 221 preuves mwshc/r3/r3ide (`compile_all.py`, pilote de `tools/mw_compare.py`, objets
   gardés dans `objs/`) : 0 échec, quelques secondes.
2. Placer chaque section `.text` à l'adresse de son `@addr`. Déduire l'adresse de chaque symbole de
   relocation depuis le mot de l'image (`link_exp.py`).
3. Réécrire chaque section placée en assembleur GNU : octets du compilateur, et `.reloc .,
   R_SH_DIR32, symbole` pour chaque relocation (`gen_a.py`). Symboles externes définis dans le script
   de lien. Trous (données, SHC, bibliothèques, near) en blobs `.incbin` de l'image.
4. `sh-elf-as`, `sh-elf-ld -T link.ld` (une section de sortie par fonction et par trou),
   `sh-elf-objcopy -O binary`.

### 3.2 Résultat

| Mesure | Valeur |
|---|---:|
| sections `.text` dans les objets | 14 809 |
| … placées (étiquette `@addr`) | 13 913 ; 13 878 après doublons |
| … non placées (aides `inline` émises, fonctions non étiquetées) | 896 (60 724 octets) |
| octets venant des objets compilés | 2 295 738 (54,3 % du fichier) |
| blobs de l'image | 273 (1 935 526 octets) |
| relocations symboliques écrites | 68 087 |
| symboles globaux distincts | 10 839, dont **27 en conflit** |
| sha1 de la sortie | **`cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19` = `dp_address.dec`** |

Refaire : `pso/scratch/p141/link/rebuild_protoA.sh` (environ 10 s).

### 3.3 Ce que l'expérience apprend

- **Conflits de noms (27).** Le même nom global désigne deux adresses selon la preuve. Exemples :
  `_malloc9` = 8C011ECC `syMalloc_wrap` ou 8C379C56 `syMalloc` ; `_serial_number` = 8C52A7A0 ou
  8C4F3C20 ; `__ct__9ColorFadeFv` = 8C0FC344 ou 8C114B30 (deux classes locales homonymes). Les 56
  sections différentes du premier essai venaient toutes de ces noms. Pour un vrai lien : `static` ou
  renommage dans les preuves. Le prototype les contourne par 42 noms propres à un fichier.
- **GNU ld et les addends mwshc.** mwshc met l'addend dans l'entrée RELA et laisse le mot à zéro.
  `elf32-sh` de binutils traite `R_SH_DIR32` « en place » : l'addend RELA est perdu. Mesuré : 4 767 mots
  faux (tables de saut) au premier essai. Remède : recopier l'addend dans le mot à la conversion (fait
  dans `gen_a.py`), ou lier avec `mwldshx.exe` (présent dans `tools/external/codewarrior-dc`, jamais
  utilisé). Le projet PAL avait noté le même point (docs/09 de la décompilation).
- **Les données des preuves sont jetées** (§2.1) : leurs adresses viennent de l'image.
- **Le découpage en unités ne compte pas** : chaque fonction mwshc est sa propre section, donc elle se
  place seule. Les 1 174 unités complètes ne sont pas nécessaires au lien.

## 4. Trois stratégies (question 3)

### 4.1 Chaîne d'outils commune

| Maillon | Format | Lien possible | État |
|---|---|---|---|
| mwshc, r3, r3ide | ELF32 SH relogeable, une `.text` par fonction, `R_SH_DIR32` seul | `sh-elf-ld` après conversion (addends) ; `mwldshx.exe` | **mesuré** (prototype) |
| Hitachi SHC 5.x | SYSROF (non ELF) ; `elfcnv` ne convertit qu'un module lié | listing `-show=object` → `.s` (octets + relocations, déjà lus par `parse_shc_listing`) ; ou `LNK`/`optlnksh` d'Hitachi à adresse fixe, puis `elfcnv` | supposé (non essayé) |
| Katana SDK (`*.elf.lib`, `.a`) | ELF, addend en place (style GNU) | `sh-elf-ld` direct, ou `.s` | supposé (relocations déjà lues : 10 764) |
| NETSDK104 | bibliothèques SYSROF | `tools/sysrof.py` → `.s` | supposé |
| near, assembleur, `FUN_` | octets de l'image | `.s` : octets + relocations tirées des pools (§2.3) | à écrire |
| données | octets de l'image | A, B : blobs ; C : `.s` avec relocations (§2.5) | à écrire |

**Choix proposé** : tout convertir en assembleur GNU (`.s`), quel que soit l'origine (ELF, listing,
SYSROF, image). Un seul format, lisible, que `sh-elf-as` et `sh-elf-ld` savent lier. Le prototype le fait
déjà pour mwshc.

### 4.2 Comparaison

| | A — à l'identique | B — ajout à côté | C — déplaçable |
|---|---|---|---|
| Ce qu'on peut faire | rien de neuf ; banc d'essai | ajouter du code et des données sans limite de 10 Ko ; brancher par détours, vtables, tables | grossir toute fonction, toute table ; supprimer les détours |
| Données | blobs | blobs + données neuves | objets relogeables (tout ou partie) |
| Table des pointeurs | non | non | oui (C ciblé : par objet ; C complet : toute) |
| Effort | 2 lots | 3 à 4 lots + essais Flycast | C ciblé 2 lots ; C1 (code) 3 à 4 ; C2 (données) 4 et plus |
| Risque | faible (sha1) | moyen : chargement, tas, caches | élevé : un pointeur oublié = plantage tardif |
| Test | sha1 `cf11fa9e…` | démarrage Flycast, fonction neuve active | démarrage Flycast + parcours de jeu |

### 4.3 Détail par stratégie

**(A) Relink à l'identique.**

- Existe : `tools/mw_compare.py` (`compile_source`, `parse_object`, `parse_shc_listing`,
  `library_members`), `tools/make_patch.py`, le prototype `gen_a.py`.
- À écrire : la conversion des preuves SHC, des bibliothèques et NETSDK en `.s` ; les blobs pour le
  reste ; la régénération des tables de §2.2 ; le renommage des 27 conflits ; un outil
  `relink.py` qui sort aussi l'inventaire (adresse, origine, taille).
- Test : sha1 `cf11fa9e…` (exécutable seul), puis CDI identique par `tools/cdi_patch.py --exe`.
- Couverture attendue : 76,0 % du fichier venant d'objets (2 436 542 + 778 358 octets), 24,0 % de blobs.

**(B) Relink avec ajout.** Le binaire principal reste celui de A. Le neuf va dans une **extension**
liée à adresse fixe.

- Où (mesuré) : 8C5DDC20..8D000000 est le tas `malloc9` (10,1 Mio). Il reste 54 043 à 90 741 unités
  de 32 octets libres dans les 23 vidages (parcours de la liste 8C57822C `sygMallocFreep`), soit
  1,65 à 2,77 Mio. Le pire : `pso-ram-nol-dead-plain-patched-no-anim.bin`. Supposé : un pic de
  chargement peut descendre plus bas ; viser une extension de 512 Kio à 1 Mio.
- Comment réserver : recompiler 8C03071C `system_init` (prouvée) pour réduire la taille passée à
  `syMallocInit`, et poser l'extension en haut de la RAM (par exemple 8CF00000..8D000000). Ou relever
  le début du tas. Pas de place hors du tas : le `.bss` va jusqu'à 8C5DDC00 et la zone système est
  réservée.
- Comment charger : trois voies, à départager à l'étape 3 (§6).
  - **B1, ajout au fichier.** L'extension est ajoutée à la fin de `DP_ADDRESS.JPN`. Le chargeur lit le
    fichier entier (§5). Après décodage, ces octets tombent en 8C419060.., dans le `.bss` que
    `_INITSCT` efface. Un talon de quelques dizaines d'octets, en zone libre 8C296D00, appelé depuis
    8C010000 `program_entry_start` avant 8C34D788 `_INIT`, les recopie en haut de la RAM. Dépend du
    décodage du chargeur (non vérifié) et de 169 secteurs libres (§5).
  - **B2, fichier d'extension.** Un fichier lu après `gdFsInit` (dans `system_init`) par le code du
    jeu (`gdFsOpen`/`gdFsRead` du SDK sont dans l'image). Ne dépend pas du chargeur. Il faut une entrée
    dans l'ISO : réécrire l'étendue d'un fichier inutile, ou reconstruire la piste.
  - B3, disque de patch à la façon de Sylverant PSO Patcher (`solo/docs/build-custom-cdi.md`) :
    injecte en RAM après décodage. Moins pratique (changement de disque).
- Comment brancher le neuf : détours (fait en phase 140), remplacement d'entrées de vtable (positions
  connues : 31 405 entrées), de tables de rappels (5 748 mots vers des débuts de fonction) et
  d'entrées de tables typées.
- Lier l'extension : objets mwshc (même ABI et même disposition des classes que le jeu), convertis
  comme en A, plus un script de symboles du jeu `nom = adresse;`. Le prototype en a 10 881 (noms
  décorés lus dans les relocations des preuves), à compléter par `functions.csv` et `globals.csv`.
- Pièges : cohérence des caches après un `gdFsRead` par DMA (vider et invalider, `docs/arch/40-patch-sh4.md` §6.1) ;
  un code ajouté qui écrit MACL ou FPSCR (§2 de `docs/arch/40-patch-sh4.md`) ; jeu en ligne désynchronisé.
- Test : démarrage Flycast, puis une fonction de l'extension active (par exemple un compteur affiché).

**(C) Relink déplaçable.** Trois niveaux.

- **C ciblé** : déplacer **un** objet (une fonction qui grossit, une table qu'on allonge) dans
  l'extension, et réécrire toutes ses références. Références : relocations des preuves (exactes) +
  mots du recensement qui pointent dans l'objet (à relire). Exemple : une table d'objets allongée
  pour du contenu GC. C'est la suite naturelle de B.
- **C1, code déplaçable, données fixes.** Tout le code devient relogeable ; les données ne bougent pas.
  Les pointeurs vers les données restent justes sans rien faire. Il ne faut traiter que les mots qui
  pointent vers du code : vtables (connues), 5 979 débuts de fonction non expliqués (presque sûrs), 112
  milieux de fonction (à relire). Les îlots SHC et les fonctions appelées par `bsr` bougent en bloc.
  Les 102 near et les 7 sans source restent en octets de l'image, avec leurs pools reconstruits.
- **C2, tout déplaçable.** Données découpées en objets. Exige le traitement complet du résidu (§2.4)
  et un contrôle à l'exécution (comparer des vidages Flycast d'un binaire déplacé et de l'original à
  des points fixes). Supposé : rarement utile ; C ciblé couvre la plupart des besoins de contenu.
- Test : démarrage Flycast, parcours d'une partie (menus, ville, une zone, combat, sauvegarde).

## 5. Chargeur et disque (question 4)

### 5.1 Ce que fait `1ST_READ.BIN` (mesuré, lecture rapide de l'exécutable du disque)

- C'est un programme Katana complet (156 976 octets, `syStartCw Ver 1.17`, chargé en 8C010000 par le
  BIOS). Ses chaînes : `iwashi.sea`, `katsuo.sea`, `dp_address.jpn`.
- Une routine de lecture ouvre le fichier par `gdFsOpen`, lit sa taille en secteurs et en octets
  (`gdFsGetFileSctSize`, `gdFsGetFileSize`), lit **tous** ses secteurs (10 essais), et rend la taille.
  Aucune taille fixe : la constante 4 231 264 n'apparaît pas dans le chargeur.
- Elle charge `IWASHI.SEA` en 8C004000, `KATSUO.SEA` en 8C008400, `DP_ADDRESS.JPN` en **8C800000**
  (tampon), puis écrit l'adresse et la taille lue en 8C008300 et 8C008304.
- Place : de 8C800000 à 8D000000, le tampon tient 8 Mio. Un fichier de 4,2 Mio + extension tient.

### 5.2 À vérifier

- **Le décodage.** Où le XOR `0010241C` est-il fait, et sur quelle longueur ? La clé n'est pas un
  littéral du chargeur, et la copie vers 8C010000 n'a pas été trouvée dans cette étude. Supposé : la
  longueur lue en 8C008304. À lire avant B1 ; sinon, essai Flycast avec un fichier allongé et un
  vidage pris à l'entrée 8C010000.
- **Somme de contrôle.** Aucun indice de contrôle du contenu (docs/244). Un CRC16 existe dans le
  chargeur, usage non identifié. À vérifier avec B1.

### 5.3 Le disque (mesuré sur `iso-listing.txt` et `tdata02.iso`)

- `DP_ADDRESS.JPN` occupe les secteurs 356 719..358 785 (2 067). Juste derrière : `1ST_READ.BIN`
  (358 786..358 862, 77 secteurs), le dernier fichier de la piste.
- `tdata02.iso` fait 254 032 secteurs de 2 048 octets (base 105 000) : **169 secteurs libres** après
  `1ST_READ.BIN`, soit 346 112 octets. À vérifier : qu'ils appartiennent bien à la piste du CDI (et ne
  sont pas une zone de fin propre à l'extraction).
- Allonger `DP_ADDRESS.JPN` en place : déplacer `1ST_READ.BIN` au bout de cette marge (le BIOS le
  trouve par le répertoire ISO), corriger les deux entrées de répertoire. Gain maximal : 169 secteurs.
- Au-delà : reconstruire la piste du CDI (longueurs de piste, nouvelle zone). `tools/cdi_patch.py` ne
  réécrit aujourd'hui que des secteurs existants (EDC/ECC recalculés).
- Pour B2 : réutiliser l'étendue d'un fichier inutile. Candidat : `2_DP.BIN` (2 848 196 octets, le
  navigateur Dream Passport 2). À vérifier : le jeu le lance-t-il (`dp_program_launch`) ?

## 6. Plan par étapes (question 5)

Un lot = un sous-agent Opus en une session. Les essais Flycast sont faits par l'utilisateur.

| # | Étape | Livrable | Critère de réussite | Risque | Lots |
|---:|---|---|---|---|---:|
| 1 | A, code mwshc (fait en prototype) | `gen_a.py`, `rebuild_protoA.sh` | sha1 `cf11fa9e…` | — | 0 |
| 2 | A complet | `relink.py` : mwshc + SHC (listing → `.s`) + Katana + NETSDK + MSL en objets ; blobs pour near, asm, `FUN_`, données ; 27 conflits renommés dans des copies | sha1 identique ; inventaire : 76,0 % du fichier venant d'objets | faible : formats SYSROF | 2 |
| 3 | Disque et chargement | lecture du décodage du chargeur ; outil CDI pour allonger `DP_ADDRESS.JPN` (marge de 169 secteurs) ou remplacer l'étendue d'un fichier ; essai « image A + 4 octets ajoutés » | CDI démarré dans Flycast ; octets ajoutés retrouvés en RAM au bon moment | moyen : décodeur non lu, marge de piste | 1 |
| 4 | B : extension | talon de chargement (zone libre), réserve prise au tas (`system_init` recompilée), script de symboles du jeu, lien de l'extension, kit de branchement (détour, vtable, table) ; une fonction de démonstration | Flycast : démarrage, fonction active, tas sain (liste libre parcourue) | moyen : caches, pic du tas | 2 |
| 5 | Table des pointeurs | recensement versionné (dans `pso-v2-ep2/analysis/` ou une phase de la décompilation) ; règles pour 11 464 mots sûrs ; relecture des ~2 400 ambigus | 0 mot non classé ; contre-épreuve sur un vidage | moyen : faux négatifs invisibles | 2 à 3 |
| 6 | C ciblé | outil « déplacer l'objet X dans l'extension et réécrire ses références » ; démonstration : une fonction sans détour, une table allongée | Flycast : jeu normal, table allongée lue | moyen | 2 |
| 7 | C1 (si utile) | tout le code relogeable, données fixes ; near et asm en `.s` avec pools reconstruits ; îlots SHC en bloc | même binaire que A quand rien ne bouge ; Flycast après un mélange de l'ordre des fonctions | élevé : `bsr`, adresses calculées | 3 à 4 |
| 8 | C2 (si vraiment utile) | données en objets | Flycast, parcours complet | élevé | 4 et plus |

Ordre conseillé : 2 → 3 → 4, puis 5 et 6 selon les besoins du portage GC. 7 et 8 seulement si C ciblé
ne suffit plus.

## 7. Inconnus

- Décodeur du chargeur EP (longueur, somme). Lieu exact du XOR non trouvé.
- Marge de 169 secteurs : propre à la piste du CDI ou à l'extraction ?
- Pic réel d'usage du tas `malloc9` : les vidages sont des instants. 22 des 23 viennent d'une partie
  en ligne avec patchs : le tas y est plausible, mais pas vierge.
- Utilisation de `2_DP.BIN` par le jeu.
- Faux négatifs du recensement (adresses calculées) : seul un essai à l'exécution les montre.
- Équivalence des 102 near : non prouvée ; elles restent en octets de l'image.
- `mwldshx.exe` : jamais lancé ; il lierait peut-être les objets mwshc sans conversion.

## 8. Brouillon (`pso/scratch/p141/link/`)

| Fichier | Rôle |
|---|---|
| `bytes_coverage.py` | §1 : octets par classe et par région ; écrit `covered.bin` |
| `compile_all.py`, `mw_files.txt` | compile les 1 221 preuves mwshc, garde les objets dans `objs/` |
| `elf.py` | lecteur ELF32 SH minimal (sections, symboles, RELA) |
| `link_exp.py` | §3 : placement, déduction des symboles, conflits, données des preuves |
| `gen_a.py`, `protoA/` | §3 : assembleur GNU, script de lien, objets |
| `rebuild_protoA.sh` | refait le prototype et compare les sha1 (sortie effacée ensuite) |
| `other_relocs.py`, `other_relocs.txt` | relocations des preuves SHC, bibliothèques, NETSDK, `sdksrc` |
| `census.py`, `census2.py` | §2.3 et §2.4 : recensement des mots-pointeurs |
| `movable.py` | §2.5 : références de chaque fonction |

Rien n'est écrit dans `pso-v2-decomp`. Les binaires produits (sortie du prototype) ne sont pas gardés.
Les sorties désassemblées du chargeur ont été effacées après lecture.
