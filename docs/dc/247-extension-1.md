# 247 — Chargeur, disque et extension de code (phase 142)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

_2026-12-12. Spec : `specs/141-extension-1/`. Étude : `docs/04-edition-des-liens.md` §4–7 (stratégie
B, étapes 3 et 4 du plan). Brouillon : `pso/scratch/p142/ext/`._

## En bref

- **Chargeur (mesuré).** `1ST_READ.BIN` lit `DP_ADDRESS.JPN` **entier** en 8C800000. Le décodage n'est pas
  dans `1ST_READ.BIN` : il est dans `IWASHI.SEA`, qui est du **code**. Il décode **0x0010241C mots fixes**
  (4 235 376 octets) vers 8C010000, la clé servant aussi de compteur. `KATSUO.SEA` (code aussi) efface
  8C004000..8C008000, vide le cache de données et saute à l'adresse lue en **8C01002C**. Aucune somme.
- **Disque (mesuré).** La piste du jeu a **167 secteurs libres** (342 016 octets) après `1ST_READ.BIN`.
  L'étude en comptait 169 : les 2 derniers sont des secteurs de fin de piste (forme 2), pas des données.
- **Outil disque.** `tools/dc/cdi_iso.py` lit l'ISO9660 dans le CDI, extrait, remplace et **allonge** un
  fichier. `1ST_READ.BIN` glisse juste derrière ; la piste ne grandit pas. Aller-retour à vide identique
  (même sha1 que le CDI d'origine).
- **Extension (B1).** Le paquet de l'extension est ajouté à la fin de `DP_ADDRESS.JPN`, après l'exécutable.
  Le chargeur le lit mais ne le décode pas. Un talon de 220 octets en zone libre (8C296D00) le recopie en
  8CF80000, pose les branchements, nettoie les caches, puis saute à `_INIT`. La mémoire 8CF80000..8D000000
  est retirée du tas par 8C03071C `system_init` **recompilée** depuis sa preuve.
- **Outil d'extension.** `tools/dc/extension.py` compile les sources (mwshc), recompile des fonctions de preuve
  modifiées, lie le tout par `sh-elf-ld` contre les symboles du jeu, construit le talon, le paquet et le CDI.
- **Démonstration.** `ext/demo142/` : un texte jaune avec un compteur d'images à l'écran titre (slot de vtable),
  et l'expérience ×10 de la phase 140 (détour en 8C012884). CDI : `pso/scratch/p142/PSOV2_EP_ext_demo.cdi`,
  sha1 `698825e8c675f872dbbcdbd21834b02003c0888f`. Essai Flycast et console : l'utilisateur (T006).

## 1. Le chargeur de l'Enhancement Pack (T001)

Lu par `sh-elf-objdump` sur les fichiers de `decomp/build/disc/files/` (désassemblage complet dans le brouillon,
pas dans le dépôt). `1ST_READ.BIN` est chargé en 8C010000 par le BIOS, `IWASHI.SEA` et `KATSUO.SEA` par
`1ST_READ.BIN`.

### 1.1 Chemin d'exécution (mesuré)

| Étape | Adresse | Ce qui se passe |
|---|---|---|
| Entrée | 8C010000 | invalide le cache d'instructions (CCR), saute à 8C013380 (`_INIT` du chargeur) |
| Principal | 8C012DC0 | mode vidéo (selon le câble), puis 8C012E78 (lecture), puis 8C0101E0, puis `jsr` vers le mot +4 de la structure pointée par 8C004010 |
| Lecture | 8C012E78 | trois fois 8C012F50 (ouvrir, taille, lire), puis 8C016B5E (`ocbp` sur le tampon) |
| Fichiers | | `iwashi.sea` → 8C004000 ; `katsuo.sea` → 8C008400 ; `dp_address.jpn` → **8C800000** |
| Mémos | 8C008300.. | 8C008300 = 8C800000, 8C008304 = taille en octets, 8C008308 = mot +4 de la structure de 8C008410 (8C008428), 8C008310/14 = tailles des deux `.SEA` |
| Décodage | 8C00427A (`IWASHI.SEA`) | voir 1.2 ; puis `jmp` 8C008428 |
| Fin | 8C008428 (`KATSUO.SEA`) | met à zéro 0x1000 mots en 8C004000, `ocbp` de 8C004000 (0x4000) et de 8C010000 (taille lue en 8C00830C) ; saute à `*(8C01002C)` |

- 8C012F50 ouvre le fichier par son nom, lit sa taille en secteurs et en octets, puis lit **tous** les
  secteurs (jusqu'à 10 essais). La taille n'est pas fixe : un fichier plus long est lu en entier.
- `IWASHI.SEA` et `KATSUO.SEA` contiennent du **code** sur ce disque (en-tête de 0x20 octets, pointeur
  d'entrée en +0x10). `decomp/docs/15-disc-image.md` les décrit comme des tables de fixups : c'est leur rôle dans
  le schéma d'origine de Sega, pas sur le disque de l'EP.
- La garde 8C004000 `low_ram_guard` (`decomp/docs/arch/40-patch-sh4.md` §1.1) est la zone où `IWASHI.SEA` a été
  chargé. `KATSUO.SEA` l'efface avant de lancer le jeu.
- 8C00830C n'est écrit par personne : il garde l'octet d'`IP.BIN` (0x402B412A dans `pso-ram.bin`). Le vidage
  du cache couvre donc toute la RAM (chemin par le tableau d'adresses du cache, 8C0087B6).
- Le jeu ne lit pas 8C008304 (aucun mot de l'image ne vaut 8C008304). 8C008300 n'est lu que par le
  lancement d'un autre programme (8C17BCC8 `dp_program_launch` et voisins).

### 1.2 Le décodage (mesuré, 8C00427A)

```text
mov #-116,r0 ; shll8 r0 ; or #128,r0 ...      r2 = 8C800000 (tampon), r1 = r4 = 0010241C
mov.l @r2+,r3 ; xor r4,r3 ; mov.l r3,@r0 ; add #4,r0 ; dt r1 ; bf ...     vers 8C010000
...  jmp @r0 (8C008428)
```

- **Longueur** : 0x0010241C mots = 0x409070 octets, fixe. Le fichier du jeu fait 0x409060 octets : les
  16 octets suivants (bourrage nul du dernier secteur) deviennent la clé en 8C419060..8C419070, dans le
  `.bss`, effacé ensuite par 8C34D7C8 `_INITSCT`.
- **Somme** : aucune, ni dans `1ST_READ.BIN` (chemin 8C012DC0), ni dans `IWASHI.SEA`, ni dans `KATSUO.SEA`.
  Le CRC16 que l'étude signalait n'est pas sur ce chemin.
- **Copie et saut** : le décodage écrit directement en 8C010000 (pas de copie séparée). Le saut final lit le
  mot 8C01002C de l'image décodée (le littéral de 8C010000 `program_entry_start`, qui vaut 8C34D788
  `_INIT`). `program_entry_start` lui-même n'est pas exécuté.

Conséquence : tout ce qui suit l'exécutable dans `DP_ADDRESS.JPN` est lu en 8C800000 + position, mais n'est
ni décodé ni copié. Il y reste jusqu'à ce que le tas réutilise la zone.

## 2. Le disque (T001, T002)

### 2.1 Pistes du CDI (mesuré, `tools/dc/cdi_iso.py --list`)

| Session | Piste | LBA | Secteurs | Prégap | Position dans le CDI |
|---|---|---|---:|---:|---|
| 1 | Mode 2, 2 336 octets | 0..93 599 | 93 600 | 150 | +0x558C0 |
| 2 | Mode 2, 2 336 octets | 105 000..359 031 | 254 032 | 150 | +0xD130580 |

- CDI DiscJuggler 3.5 (mot de version 0x80000006, en-tête de 0x2D9 octets à la fin). La piste du jeu
  a exactement la taille de `tdata02.iso` : pas de zone propre à l'extraction.
- Après `1ST_READ.BIN` (358 786..358 862) : 358 863..359 029, **167 secteurs** de forme 1, données nulles ;
  puis 359 030..359 031, **2 secteurs de forme 2** (sous-en-tête `00002000`), fin de piste écrite par le
  graveur logiciel. La marge utile est donc 167 secteurs = **342 016 octets**.
- Le PVD déclare un volume de 253 880 secteurs (fin 358 880).
- Agrandir la piste : non fait. Elle finit en LBA 359 032, soit 79 min 47 s. Supposé : sur un CD-R de
  80 minutes (360 000 secteurs), il resterait moins de 1 000 secteurs, et il faudrait réécrire la queue
  du CDI. La marge de 167 secteurs suffit à l'extension.

### 2.2 `tools/dc/cdi_iso.py` (mesuré)

- Lit la table des pistes du CDI, puis l'ISO9660 de la dernière piste (base 105 000 = `start_lba`).
- `--extract NOM SORTIE` : `DP_ADDRESS.JPN` extrait = `decomp/build/disc/files/DP_ADDRESS.JPN`.
- `--replace NOM=FICHIER --out X.cdi` : sur place si le fichier ne grossit pas ; sinon, les fichiers qui
  gênent (`1ST_READ.BIN`) glissent juste après la nouvelle fin, dans la marge. Les entrées de répertoire
  (étendue, taille, deux ordres d'octets) sont réécrites ; la taille du volume du PVD aussi si un fichier
  finit au-delà. Chaque secteur écrit reçoit le sous-en-tête de forme 1 et son EDC/ECC (`cdi_patch.seal`).
- Relecture : l'ISO est reparcourue depuis le CDI produit ; chaque fichier remplacé ou déplacé est relu et
  comparé ; l'EDC/ECC de chaque secteur écrit est recalculé.
- Essais : remplacement par le même fichier → **CDI identique** (sha1 `a1169516…`) ; fichier de 4 575 224
  octets (+167 secteurs) → relu identique, `1ST_READ.BIN` relu identique, PVD 253 880 → 254 030 ; un
  secteur de plus → refus (« place 4 575 232 octets au plus »).
- La piste et la queue du CDI ne changent pas de taille.

Le DC lit `1ST_READ.BIN` par son nom dans le répertoire ISO (nom donné par `IP.BIN`). Le déplacer ne
change rien pour le BIOS (**supposé**, standard du format ; à confirmer par l'essai).

Option écartée : remplacer l'étendue d'un fichier inutile (`2_DP.BIN`, 1 391 secteurs) par un fichier
d'extension lu par gdFs. Elle demande du code de lecture dans le jeu et un nom de fichier ; l'ajout à
`DP_ADDRESS.JPN` n'en demande pas.

## 3. Mécanisme de l'extension (T003)

### 3.1 Mémoire

| Zone | Rôle | Niveau |
|---|---|---|
| 8C296D00..8C296DDC | talon de chargement (zone libre de `decomp/docs/arch/40-patch-sh4.md` §1.3, après les patchs de newserv) | mesuré (zéros dans le relink A) |
| 8C01002C | mot d'entrée lu par `KATSUO.SEA` : 8C34D788 → 8C296D00 | mesuré |
| 8C030820 | littéral de `system_init` : 0x0D000000 → 0x0CF80000 (fin du tas) | mesuré |
| 8C800000..8CC0A000 | tampon du chargeur ; le paquet est en 8CC09800 | mesuré |
| **8CF80000..8CFFFC00** | extension (code, données, `.bss`) ; 511 Kio | mesuré (hors du tas recompilé) |
| 8CFFFC00 | `host_file_regs` (E/S fichier de la machine de développement) : laissé hors de l'extension | probable (fonctions de débogage) |

- **Réserve** : 8C03071C `system_init` est recompilée depuis `decomp/tests/mwshc/units/vt8C26C9D0.cpp` avec
  `& 0xe0000000 | 0x0cf80000` au lieu de `0x0d000000`. Même taille ; un seul mot change (8C030820). Le tas
  `malloc9` devient `_BSG_END..8CF80000` : il ne rend jamais la réserve.
- Taille de la réserve : 512 Kio. L'étude mesurait 1,65 à 2,77 Mio libres dans le tas des 23 vidages.
  Supposé : le pic d'usage reste sous la nouvelle taille (vidages = instants, 22 sur 23 en ligne).
- Entre le talon et `system_init`, rien n'écrit dans 8CF80000.. (le tas n'existe pas encore ; seuls mots
  de l'image dans cette zone : 8CFFFC00, et 8CE0xxxx du lanceur MAINANA, utilisé à la sortie du jeu).
  Supposé : aucun accès par adresse calculée.

### 3.2 Paquet et talon

Paquet, ajouté à `DP_ADDRESS.JPN` en +0x409800 (premier secteur après l'exécutable) :

| Position | Contenu |
|---|---|
| +0 | `PSOX` (0x584F5350), version 1 |
| +8 | adresse de chargement, taille chargée (multiple de 32), taille du `.bss` (multiple de 32) |
| +20 | somme des mots des branchements et de la charge |
| +24 | nombre N de branchements |
| +32 | N paires {adresse, valeur} : mots écrits dans l'image |
| ensuite | la charge (code et données liés en 8CF80000) |

Talon (`tools/dc/ext_stub.s`, appelé à la place de `_INIT`, r0–r7 seulement, ni pile ni PR) :

1. contrôle la magie, la version et la somme ; en cas d'échec, saute à `_INIT` sans rien écrire (le jeu
   démarre sans extension, avec la réserve) ;
2. copie la charge en 8CF80000, met le `.bss` à zéro ;
3. `ocbp` sur toutes les lignes écrites (écriture en RAM et invalidation du cache de données) ;
4. écrit les branchements (`ocbp` après chaque mot) ;
5. remet 8C34D788 dans 8C01002C (un saut ultérieur par 8C010000 démarre `_INIT` comme avant) ;
6. passe en P2 (`mova` + `or 0xA0000000`), pose CCR.ICI (invalidation du cache d'instructions) comme
   8C010000 `program_entry_start`, huit `nop`, puis saute à 8C34D788 `_INIT`.

Les branchements sont posés **au démarrage par le talon** et non dans le fichier : un paquet absent ou
abîmé laisse le jeu intact. Ils précèdent toute exécution du code du jeu ; l'invalidation finale couvre le
cas d'une ligne de cache d'instructions laissée par le chargeur (il occupait 8C010000..8C036530).

### 3.3 Lien (`tools/dc/extension.py`)

- **Sources** (`ext/<nom>/*.cpp`) : compilées par `mw_compare.compile_source` (mwshc, mêmes options et
  `@flags` que les preuves). L'objet ELF devient de l'assembleur GNU : une section par section d'entrée,
  `R_SH_DIR32` en `.reloc` avec l'addend écrit dans le mot (piège de decomp/docs/246). Lien par `sh-elf-ld` en
  8CF80000 (`.text`, `.rodata`, `.data`, puis `.bss` non chargé).
- **Symboles du jeu** : lignes `// @sym ADRESSE NOM` de la source, puis `decomp/symbols/functions.csv` et
  `decomp/symbols/globals.csv` (nom C préfixé de `_`, noms à adresse unique). Seuls les symboles manquants sont
  définis dans le script de lien. Un nom inconnu arrête l'outil.
- **Fonctions de preuve** : copie d'une preuve, modifiée par des remplacements de texte du manifeste. La
  copie non modifiée doit égaler l'image ; les adresses de ses symboles sont lues dans l'image (mot −
  addend), comme `tools/dc/make_patch.py`. La fonction modifiée est liée dans l'extension sous une étiquette.
- **Branchements** : `detour` (12 octets `01d02b40 09000900 <cible>` en tête de fonction, début de
  `functions.csv`, au moins 12 octets) ; `word` (un mot : slot de vtable, littéral d'appel, entrée de table ;
  valeur attendue contrôlée).
- **Base** : le relink A (`decomp/build/relink/dp_address.relink.bin`, sha1 `cf11fa9e…` contrôlé). L'outil refuse
  une autre base.
- Non pris en charge : sources SHC, constructeurs statiques C++ dans l'extension, relocations autres que
  `R_SH_DIR32`. `mwldshx` n'a pas servi : la conversion en assembleur de decomp/docs/246 suffit et garde un seul
  éditeur de liens.

## 4. Démonstration (T004)

```text
decomp/tools/relink.sh
python3 tools/dc/extension.py ext/demo142/ext.json --out pso/scratch/p142/ext/build \
    --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
    --cdi-out pso/scratch/p142/PSOV2_EP_ext_demo.cdi
```

Contenu (`ext/demo142/ext.json`) :

| Élément | Où | Branchement |
|---|---|---|
| `ext_title_render` (`title_text.cpp`, 84 octets) | 8CF80000 | mot 8C26D0EC (slot 2 `render` de la vtable de `TAdTitleMenu`, 8C26D0DC) : 8C03F718 → 8CF80000 |
| `enemy_award_experience` ×10 (preuve `TObjAction_8C012008.cpp` + `exp = exp * 10;`) | 8CF80054, 364 octets | détour en 8C012884 |
| chaîne de format, compteur, tampon de 64 octets | 8CF801C0.., `.bss` 8CF80200..8CF80260 | — |

`ext_title_render` appelle le rendu d'origine, ajoute 1 au compteur, écrit
`"\tEPSO EXT 142 : extension OK  %lu"` par 8C12B410 `sprintf`, puis l'affiche par 8C04B58C `draw_text_at`
en (24, 24), couleur 0xFFFFFF00 (jaune).

Résultats (mesurés, `report.txt` du brouillon) :

- Exécutable = relink A + 198 octets changés, tous dans 8C03071C..8C030864 (un mot), 8C296D00..8C296DDC
  (talon) et 8C01002C (mot d'entrée).
- Décodage rejoué comme `IWASHI.SEA` sur le fichier produit : exécutable identique au patché ; 8C419060..70
  = clé, comme sur le disque d'origine.
- Paquet relu : valide ; extension 8CF80000..8CF80260, hors du tas (fin du tas lue dans `system_init`
  recompilée : 8CF80000), sous 8CFFFC00.
- Désassemblage après le talon : 8C012884 `mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long 8CF80054` ; mot
  8C26D0EC = 8CF80000.
- La fonction ×10 liée dans l'extension a les mêmes 364 octets que le patch de la phase 140 (mêmes
  adresses de symboles, même code).
- Talon essayé sous `qemu-sh4` (mode utilisateur : le processeur seul, sans Dreamcast ; adresses basses,
  pas de P2 ni de CCR réels) : paquet valide → copie, `.bss` à zéro, branchements, mot d'entrée rendu, bit
  ICI posé ; somme fausse ou magie fausse → rien d'écrit, saut à `_INIT`.
- CDI : `DP_ADDRESS.JPN` 4 233 792 octets (2 068 secteurs, +1) ; `1ST_READ.BIN` 358 786 → 358 787 ; PVD
  inchangé ; 2 146 secteurs réécrits, 82 différents du CDI d'origine ; relecture identique, EDC/ECC justes.
- Sortie : `pso/scratch/p142/PSOV2_EP_ext_demo.cdi`, sha1 `698825e8c675f872dbbcdbd21834b02003c0888f`
  (somme aussi dans `PSOV2_EP_ext_demo.cdi.sha1`). Hors dépôt.

## 5. Procédure d'essai (T006, utilisateur)

Flycast, hors ligne (l'expérience ×10 désynchronise une partie en ligne) :

1. Charger `pso/scratch/p142/PSOV2_EP_ext_demo.cdi`.
2. **Démarrage** : logos et film comme d'habitude. Un écran noir figé ici veut dire que le talon ou
   `1ST_READ.BIN` déplacé pose problème : noter à quel moment.
3. **Écran titre** (« PRESS START », puis le menu) : en haut à gauche, en jaune,
   `PSO EXT 142 : extension OK  N`, N augmente à chaque image. C'est la preuve que l'extension est
   chargée en 8CF80000 et branchée.
   - Titre sans texte : le paquet n'a pas été accepté (le jeu démarre sans extension) ou le texte est
     caché derrière le fond. Un vidage RAM pris au titre dira lequel : 8CF80000 doit commencer par
     `22 4f 0c d0`, et le mot 8C26D0EC valoir 8CF80000.
4. **Jeu hors ligne** : créer ou charger un personnage, descendre en Forêt 1, tuer un ennemi. Le nombre
   d'expérience affiché au-dessus de l'ennemi et le gain réel valent **10 fois** la valeur habituelle
   (même effet que le CDI de la phase 140).
5. **Tas** : jouer quelques minutes (ville, zone, menus). Facultatif : poser l'octet 8C428AF8
   `debug_show_heap` à 1 (débogueur ou triche) affiche la mémoire libre ; elle doit rester positive.
6. Si possible, un vidage RAM au titre et un en zone (comme `decomp/dumps/`), hors ligne, pour la suite.

Console : graver le CDI comme un CDI ordinaire (CD-R de 80 minutes ; la piste n'a pas grandi).

## 6. Mesuré, supposé, limites

| Point | Niveau |
|---|---|
| Chargeur : lecture entière, décodage de 0x0010241C mots, aucune somme, saut par 8C01002C | mesuré (désassemblage) |
| Marge de 167 secteurs, piste inchangée, relecture du CDI | mesuré |
| Exécutable = relink A + talon + 2 mots ; branchements ; réserve hors du tas | mesuré (outil) |
| Talon : copie, branchements, refus d'un paquet faux | mesuré sous `qemu-sh4` (processeur seul) |
| Le BIOS trouve `1ST_READ.BIN` déplacé | supposé (lecture par le répertoire ISO) |
| Caches et CCR en P2 sur la vraie machine | supposé (règles SH-4, comme `program_entry_start`) |
| Pic du tas sous 8CF80000 ; rien n'écrit 8CF80000.. avant `system_init` | supposé |
| Texte visible au titre (ordre de dessin, police chargée au démarrage) | supposé |

- Taille maximale d'un paquet : 167 secteurs = 342 016 octets (le paquet commence au premier secteur
  libre après l'exécutable). Le `.bss` peut aller jusqu'à 8CFFFC00.
- Le CDI de la phase 140 (`cdi_patch.py`) cherche le fichier d'origine : il ne s'applique pas à un CDI
  déjà étendu. Un patch en place passe désormais par `tools/dc/extension.py` (ou par `make_patch` sur la base).
- En ligne : branchements et extension changent le jeu ; un serveur qui envoie du code (commande B2) le met
  dans le tas, qui ne touche pas l'extension.

## 7. Brouillon

`pso/scratch/p142/ext/` : désassemblages `loader.dis`, `iwashi.dis`, `katsuo.dis` ; `cdi_tracks.py` ;
`decomp/build/` (sortie de l'outil : `report.txt`, `exe.bin`, `ext.bin`, `ext.map`, `package.bin`,
`DP_ADDRESS.JPN`, `main.patch`, `work/`) ; `qemu/` (premier essai du talon).
