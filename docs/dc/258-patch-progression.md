# 258 — Progression partagée en patch SH-4 : patch newserv et exécutable patché (phase 156, I6)

_2026-12-13. Spec : `specs/156-patch-progression/`. Plan : `docs/00-plan.md` (I6). Brouillon : `pso/scratch/p156/`._

Demande de l'utilisateur : « Est-ce qu'on serait capables d'en faire un patch sh4 ? », puis « Oui » à deux formes :
un patch client envoyé par newserv, et un patch posé sur l'exécutable sans l'extension.

Légende : **mesuré** = lu dans l'image, dans le code de newserv (faits seulement), ou obtenu par un essai `qemu-sh4`
ou un outil ; **supposé** = déduit, non essayé en jeu.

## En bref

- **Même code, deux formes.** Le code de la phase 155 (`ext/progress155/progress155.cpp`, docs/dc/257), compilé
  sans changement, est lié en **8C296E00..8C297024** (548 octets), dans la zone libre de l'exécutable. Un seul mot
  du jeu change : l'entrée 0x75 de la table des sous-commandes, **8C2F91F0 : 8C1A75E4 → 8C296F94**
  (`ext155_sub6x75`). Les deux formes posent les mêmes octets (mesuré).
- **Patch newserv** : `patches/newserv/ProgressionOnlineToOffline.s`, version **2OEF** seulement (US v2, celle de
  l'Enhancement Pack). Notre chargeur (100 octets) contrôle le jeu, écrit le code, vide le cache de données, puis
  change le mot de table. Idempotent. Assemblé par l'assembleur de newserv : même code B2 que le nôtre (mesuré).
- **Exécutable patché** : `tools/dc/progress156.py build` → GDI `pso/scratch/p156/gdi/disc.gdi`, piste 3
  **`e89cfc906b5b67ce781b3964e38e8645657735e7`**. Exécutable relu = `dp_address.dec` + code + mot de table + mot
  GD-ROM habituel, rien d'autre (mesuré).
- **Essai `qemu-sh4`** : les 15 cas de la phase 155 passent sur le code installé par le patch newserv et sur
  l'exécutable lu dans le GDI : **15/15 et 15/15**. Chargeur : **6/6** cas.
- Essai en jeu (Flycast, serveur, console) : l'utilisateur (§6).

## 1. Emplacement du code (mesuré)

| Plage | Occupant | Source |
|---|---|---|
| 8C296BA0..8C299674 | zone libre de l'exécutable (zéros, bourrage entre deux tables Shift-JIS) | docs/dc/244, decomp/docs/arch/40 §1.3 |
| 8C296BA0..8C296BCB | trampolines des patchs newserv (`ExpShare` en 8C296BA0, 44 octets) | `ExpShare.s` de newserv ; octets non nuls des 13 vidages |
| 8C296D00..8C296DDC | talon de chargement des extensions (`tools/dc/ext_stub.s`, 220 octets) | mesuré par `progress156.py` (`build_stub`) |
| **8C296E00..8C297024** | **ce patch** (548 octets) | |

Contrôles faits par l'outil à chaque construction :

- 8C296E00..8C297024 : zéros dans `dp_address.dec` (disque) et dans `pso-ram.bin` (vidage vierge, jeu lancé) ;
- aucun mot de l'exécutable (aligné sur 2) ne pointe dans cette plage. Dans toute la RAM de `pso-ram.bin`, les seuls
  mots qui pointent dans la zone libre sont en 8C80xxxx : le tampon de lecture de `DP_ADDRESS.JPN` (données encore
  chiffrées, valeurs au hasard), pas des pointeurs ;
- pas de recouvrement avec le talon d'extension ni avec les trampolines newserv ;
- 8C2F91EC = 00070075 (clé de l'entrée 0x75), 8C2F91F0 = 8C1A75E4 (`sub6x75_handler`).

**Patchs DC de newserv et leurs plages** (fait lu dans `system/client-functions/`, versions DC v2) :
`UltimateMapFix` écrit en 8C008100..8C008242 et dans quatre pointeurs de 8C32FExx ; `RareDropNotificationsDC`
réécrit du code en 8C02DB60.. et deux appels ; `FastTekker`, `InvisibleMag`, `RaresInQuests`,
`DisableIdleDisconnect`, `ItemLossPrevention`, `NoWeaponDrop` changent quelques octets de code sur place ;
`ExpShare` met son trampoline en 8C296BA0 ; `GetExtendedPlayerInfoDC`, `SetExtendedPlayerInfoDC` s'exécutent dans
leur tampon B2. **Aucun n'écrit dans 8C296E00..8C297024 ni dans 8C2F91F0.**

**Avec une extension.** Le code ne recouvre pas le talon (8C296D00..8C296DDC). Une extension qui prend aussi
l'entrée 0x75 (celle de la phase 155) et ce patch ne peuvent pas tenir le même mot : le chargeur newserv voit
alors un mot qui n'est ni l'original ni le sien, et n'écrit rien (code 3). `extension.py` part du relink A et
refuse un autre exécutable : pour combiner les deux sur un disque, il faudrait ajouter ce code et ce mot à
l'extension (même source, même branchement) plutôt que d'empiler les deux.

## 2. Patch newserv (T001)

### 2.1 Format (faits lus dans newserv, aucune ligne recopiée)

- Un fichier `.s` dans `system/client-functions/` (sous-dossiers permis ; nom de fichier unique). Le nom du
  fichier sans `.s` est la clé du patch (sauf `.meta key`).
- `.meta visibility="all"` : le patch figure dans le menu **Patches** et peut être lancé par `$patch`.
  `.meta name`, `.meta description` (texte du menu, `\n` pour les retours à la ligne), `.meta show_return_value`
  (affiche la valeur rendue après `$patch`).
- `.versions` : codes de version ; `<VERS a b …>` choisit une valeur par version.
- `entry_ptr:` doit marquer un mot qui pointe vers l'entrée ; les étiquettes `reloc…` marquent les mots que le
  client reloge. `.data` écrit un mot de 32 bits (petit-boutiste sur SH-4), `.binary` des octets en hexadécimal.
- newserv assemble au démarrage (ou par la commande de console `reload functions`), puis envoie le code par la
  commande **B2** (code, relocations, pied : décalage des relocations, nombre, racine). Le client
  (8C02FCF4 `cmd_B2_handler`, prouvé par decomp) reloge, écrit le cache de données du tampon en mémoire
  (`syCacheOCBP`), appelle l'entrée et répond B3 avec r0.
- Envoi : à chaque connexion, avant le salon (`send_auto_patches_if_needed`), pour les patchs de `AutoPatches`
  (config.json, tous les joueurs) et ceux que le compte a cochés dans le menu Patches (`AutoPatchesEnabled` du
  compte). Une fois par objet client, donc **une fois par connexion**, et à nouveau à la connexion suivante.
- **Version de l'utilisateur.** newserv reconnaît la version DC par un mot : `VersionDetect` lit 8C2F3738 et
  attend `Drea` (61657244) pour **2OEF** (v2 USA). L'exécutable de l'EP (`dp_address.dec`) et `pso-ram.bin` ont
  `DreamCast Lobby Server…` en 8C2F3738 (mesuré). L'EP ne change pas le code : les adresses newserv 2OEF
  concordent avec notre image (decomp/docs/01-source-image.md).
- Le DC v2 n'a pas besoin du correctif de cache des GameCube (`CacheClearFix` est PPC seulement) ; les patchs DC de
  newserv écrivent leur code sans vider les caches.

### 2.2 Notre fichier

`patches/newserv/ProgressionOnlineToOffline.s`, écrit par `tools/dc/progress156.py newserv` (ne pas l'éditer).
Il contient : un en-tête de commentaires, quatre `.meta`, `.versions 2OEF`, `entry_ptr:`/`reloc0:` sur
`.data start`, puis tout le code B2 en lignes `.binary` (16 octets par ligne). Aucune instruction écrite dans la
syntaxe de newserv : le code est assemblé par `sh-elf-as` (notre chargeur) et `mwshc` (le code de la phase 155).

Code B2 (684 octets) :

| Partie | Taille | Rôle |
|---|---:|---|
| mot 0 | 4 | `start`, relogé par le client (`entry_ptr`) |
| chargeur (`tools/dc/newserv_patch.py`, `LOADER`) | 100 | voir ci-dessous |
| données | 32 | garde 8C2F91EC = 00070075 ; mot 8C2F91F0 : 8C1A75E4 → 8C296F94 ; destination 8C296E00 ; longueur 548 |
| charge | 548 | le code de la phase 155 lié en 8C296E00 |

Le chargeur, appelé par le jeu, rend r0 :

| r0 | Cas | Effet |
|---|---|---|
| 1 | jeu reconnu, mot d'origine ou déjà le nôtre, zone à zéro ou déjà la nôtre | copie la charge, `ocbwb` sur chaque ligne de 32 octets de la zone, puis écrit le mot de table (en dernier) |
| 2 | mot de garde différent (autre jeu, autre version) | rien |
| 3 | mot de table pris par autre chose (extension 155, autre patch) | rien |
| 4 | zone occupée par d'autres octets | rien |

- **Cache.** La zone n'a jamais été exécutée : le cache d'instructions n'en a rien. Le chargeur écrit les lignes
  du cache de données en mémoire (`ocbwb`) avant de poser le mot de table, qui n'est lu que comme donnée
  (decomp/docs/arch/40 §6.1, règles 1 et 3). **Supposé** suffisant sur console (Flycast n'émule pas ces caches).
- **Idempotence (mesuré, `qemu-sh4`).** Appliqué deux fois : même image, r0 = 1. Sur un exécutable déjà patché
  (GDI de cette phase) : rien ne change, r0 = 1.
- **Atomicité.** Le mot de table s'écrit d'un seul `mov.l`, après le code. Le traitant B2 et le traitant des
  sous-commandes tournent dans la boucle principale du jeu : pas de 6x75 pendant la copie (**supposé**,
  decomp/docs/arch/40 §6.1 règle 4).

### 2.3 Versions

- **2OEF seulement.** Les adresses utilisées (table des sous-commandes, `sub6x75_handler`,
  `get_current_sequence`, `is_battle_mode`, `challenge_mode_ctrl`, `difficulty`, `char_file_part2`,
  `dispatching_local_subcommand`) ne sont connues que pour l'exécutable US. Nous n'avons pas les exécutables
  2OJ5, 2OJF, 2OPF : les décalages des autres patchs newserv varient d'une fonction à l'autre (par exemple
  `RaresInQuests` : même adresse en 2OJ5 et 2OEF, autre en 2OJF et 2OPF), on ne peut pas les déduire sûrement.
- Sur une autre version, newserv ne l'envoie pas (clé absente pour cette version : message dans son journal).
  Si le mot de garde ne correspondait pas, le chargeur ne ferait rien (r0 = 2).

### 2.4 Relecture (mesuré)

`progress156.py newserv` et `selftest` relisent le `.s` :

- charge = code lié en 8C296E00, octet pour octet ;
- ce code = celui de l'extension de la phase 155 (liée en 8CF80000) : 548 octets, **4 mots différents**, tous des
  adresses internes (appels entre fonctions `ext155_*`) décalées de 8C296E00 − 8CF80000 ; adresses des symboles
  décalées de même ;
- garde, mot de table (8C2F91F0 : 8C1A75E4 → 8C296F94 = `_ext155_sub6x75`), destination, longueur, méta, version ;
- **Assembleur de newserv** (`pso/scratch/p156/nscheck.sh`) : l'action en ligne de commande
  `assemble-all-client-functions` du binaire déjà compilé (pas le serveur), lancée dans un dossier de brouillon
  avec notre seul fichier, produit une commande B2 de 736 octets dont le code est **identique à nos 684 octets**,
  avec 1 relocation (mot 0) et la racine en 0.

### 2.5 Mode d'emploi (serveur de l'utilisateur)

1. Copier `patches/newserv/ProgressionOnlineToOffline.s` dans `system/client-functions/` de newserv (par exemple
   dans un sous-dossier `Progression/`).
2. Redémarrer newserv, ou taper `reload functions` dans sa console. Son journal ne doit pas signaler d'échec de
   compilation pour `ProgressionOnlineToOffline`.
3. Activer, au choix :
   - pour tous : ajouter `"ProgressionOnlineToOffline"` à la liste `AutoPatches` de `system/config.json` ;
   - pour un compte : menu principal → **Patches** → « Online progress » (une `*` devant = actif). Le choix est
     gardé dans le compte ; l'envoi se fait en allant au salon, au plus tard à la connexion suivante (**supposé**).
4. Vérifier :
   - `$patch ProgressionOnlineToOffline` dans le salon : newserv affiche « Return value » ; **1** = appliqué (ou
     déjà appliqué), 2/3/4 = refusé (§2.2) ;
   - avec `$debug` : `$readmem 8C2F91F0` doit montrer `94 6F 29 8C` ; `$readmem 8C296F94` le début du gestionnaire,
     `E6 2F D6 2F` (`mov.l r14,@-r15 ; mov.l r13,@-r15`).

## 3. Exécutable patché, GDI (T002)

```sh
CDI=~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi
python3 -I tools/dc/progress156.py build --cdi $CDI --gdi ../scratch/p156/gdi --work ../scratch/p156/work
```

Étapes : lien et contrôles du §1 ; essai `qemu-sh4` sur l'exécutable patché ; `DP_ADDRESS.JPN` = exécutable
réencodé (XOR 0010241C), **taille d'origine** (4 231 264 octets, pas de paquet, pas de talon) ;
`gdi_build.build` (remplace le fichier, corrections GD-ROM habituelles) ; relecture complète du GDI ; exécutable
décodé depuis le GDI et comparé à `dp_address.dec` ; essai `qemu-sh4` sur cet exécutable relu ; `SHA1SUMS`.

Résultat (mesuré) :

| Plage | Octets changés | Quoi |
|---|---:|---|
| 8C296E00..8C297024 | 514 | le code (les 34 autres octets du code sont des zéros) |
| 8C2F91F0..8C2F91F3 | 3 | mot de table 0x75 : 8C1A75E4 → 8C296F94 |
| 8C403CE8..8C403CEB | 3 | mot GD-ROM `gdg_fs_pvd` (`gdi_build`, docs/dc/254 §1.5) |
| ailleurs | 0 | |

- GDI : `pso/scratch/p156/gdi/disc.gdi` ; `disc.gdi` `9d50b816…`, `track01.bin` `12878ce7…`, `track02.raw`
  `aa64beff…`, `track03.bin` **`e89cfc906b5b67ce781b3964e38e8645657735e7`** (`SHA1SUMS` à côté).
- Relecture : 1 845 fichiers identiques à l'attendu, secteurs justes ; code relu = code lié.
- Deux constructions : même sha1 (§5).
- Sans extension, rien n'est chargé au démarrage : le code est dans l'exécutable lui-même.

## 4. Essai `qemu-sh4` (T003, mesuré)

```sh
python3 -I tools/dc/progress156.py selftest --work ../scratch/p156/work --gdi ../scratch/p156/gdi/disc.gdi
python3 -I tools/dc/newserv_patch.py --selftest ../scratch/p156/nsself
```

Image de l'essai : l'exécutable (`dp_address.dec`, ou celui lu dans le GDI) chargé en 8C010000, `.bss` à zéro
jusqu'en 8C530000, dans `qemu-sh4` (mode utilisateur ; les adresses P1 sont simplement des adresses). Le test
de la phase 155 (`ext/progress155/selftest.cpp`, inchangé) tourne en 0x10001000 :

- ses quatre globales (`challenge_mode_ctrl`, `difficulty`, `char_file_part2`, `dispatching_local_subcommand`)
  sont déplacées à leurs adresses du jeu : le code testé, octets figés, les lit là ;
- les trois fonctions du jeu appelées (8C1A75E4, 8C01C25C, 8C02B2A4) sont remplacées dans l'image par des
  trampolines vers celles du test ;
- la 6x75 est envoyée à l'adresse lue dans le mot 8C2F91F0 de l'image.

| Essai | Résultat |
|---|---|
| chargeur newserv, image factice : jeu d'origine, deux fois, autre jeu, mot pris (8CF80194), zone occupée, exécutable déjà patché | 6/6 |
| `.s` relu, chargeur lancé sur `dp_address.dec` + `.bss` : r0 = 1, changements seulement dans le code et le mot | OK |
| même chargeur une deuxième fois : image identique | OK |
| 15 cas de la phase 155 sur le code installé par le patch newserv | **15/15** |
| GDI : code et mot de table identiques à ceux du patch newserv | OK |
| 15 cas sur l'exécutable lu dans le GDI | **15/15** |
| contre-épreuve : code présent mais mot de table d'origine | 10/15 (les cas 0..3 et 14 échouent : l'essai voit bien l'absence du branchement) |

## 5. Mesuré, supposé, limites

| Point | Niveau |
|---|---|
| Zone 8C296E00..8C297024 libre (disque, vidage vierge, aucun pointeur) | mesuré |
| Aucun patch DC de newserv dans cette plage ni sur 8C2F91F0 | mesuré (fichiers de newserv) |
| 2OEF = version de l'EP (mot `Drea` en 8C2F3738) | mesuré |
| Code B2 identique à celui de l'assembleur de newserv | mesuré (`nscheck.sh`) |
| Chargeur idempotent, refus sans écrire | mesuré (`qemu-sh4`) |
| 15 cas de la phase 155 sur les deux formes | mesuré (`qemu-sh4`) |
| GDI : seuls les octets attendus changent ; deux constructions, même sha1 | mesuré |
| `ocbwb` suffit sur console | supposé |
| Envoi du patch coché dès l'entrée au salon | supposé (lu dans newserv, non essayé) |
| Effet en jeu (téléporteur, guichet, difficultés hors ligne) | supposé, comme en phase 155 (docs/dc/257 §5) |

Limites :

- Comme la phase 155 : seule une nouvelle victoire compte ; une progression gagnée en ligne avant le patch est
  perdue. Seules les poses faites par ce client sont recopiées.
- Le patch newserv n'agit que pendant la session en ligne (la RAM est rechargée au démarrage suivant). C'est
  suffisant : la fiche est sauvée sur la VMU en ligne (changement d'étage), puis lue hors ligne par un **disque
  non moddé**.
- Le fork newserv de `pso-solo-enhancement` peut aussi écrire des drapeaux dans la RAM du client par ses propres
  patchs : ce qui ne passe pas par une 6x75 locale n'est pas recopié.
- Une seule version (2OEF).

## 6. Procédure d'essai (T005, utilisateur)

Garder une copie de la carte mémoire avant chaque essai.

**A. Patch newserv, puis disque non moddé.**
1. Installer le patch (§2.5), l'activer, se connecter avec le **disque non moddé** (CDI de l'EP ou GDI de base
   `pso/scratch/p149/base/`).
2. Au salon : `$patch ProgressionOnlineToOffline` → 1 (facultatif ; avec `$debug`, `$readmem 8C2F91F0` →
   `94 6F 29 8C`).
3. Partie **Hard**, descendre en Forêt 1 (pose 0x14 en Hard), revenir à Pioneer 2 par le téléporteur
   (changement d'étage = sauvegarde VMU en ligne), quitter proprement.
4. Vidage RAM conseillé au salon : `*(u32 *)8C4EC4E4` = part2 ; l'octet part2 + 0x44 + 0x80 + 2 a le bit 0x08.
5. Le vrai cas : vaincre le Dragon en ligne (Normal ou plus), revenir, quitter. Puis **hors ligne, même disque non
   moddé**, même personnage, même difficulté : le téléporteur principal propose les **Grottes** sans passer par
   le Principal. Suite (De Rol Le, Vol Opt, Dark Falz, guichet) : docs/dc/257 §4 B.
6. Non-régression : docs/dc/257 §4 C (hors ligne pur, partie d'un joueur plus avancé, `$qset`, bataille, défi).

**B. GDI patché, sans newserv.**
1. Flycast avec `pso/scratch/p156/gdi/disc.gdi` (ou console, comme docs/dc/254 §5).
2. Démarrage, écran titre, hors ligne : rien ne change (le code ne fait rien en séquence 0xF).
3. En ligne sur n'importe quel serveur (sans le patch newserv, ou avec : il rend alors 1 sans rien changer) :
   mêmes étapes A.3 à A.5.

**Adresses de vidage** :

- mot de table 8C2F91F0 (= 8C296F94) ;
- code 8C296E00..8C297024 : identique aux lignes `.binary` du `.s` à partir de leur 133e octet (100 octets de
  chargeur et 32 de données avant) ;
- `char_file_part2` 8C4EC4E4 (pointeur) ; drapeaux sauvés en part2 + 0x44 + d·0x80 ; `quest_flags` 8C4EC1E0 ;
  `difficulty` 8C480EC0.

## 7. Outils et fichiers

- `tools/dc/newserv_patch.py` : chargeur (`LOADER`), code B2, écriture et lecture du `.s`, essai du chargeur
  sous `qemu-sh4` (`--selftest`), décodage (`--read`).
- `tools/dc/progress156.py` : `newserv`, `build`, `selftest`. Lit `ext/progress155/` sans le changer.
- `patches/newserv/ProgressionOnlineToOffline.s` : le patch (texte à nous, produit par l'outil).
- Aucun outil partagé modifié (pas de `verify.sh`).
- Brouillon `pso/scratch/p156/` : `gdi/` (le seul GDI gardé), `work/` (lien, essais, `REPORT.txt`),
  `build.log`, `selftest.log`, `nscheck.sh`.
