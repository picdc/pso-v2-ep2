# 259 — Connexion rapide : écrans d'accord validés et FAI choisi d'office (phase 157, I7)

_2026-12-13. Spec : `specs/157-connexion-rapide/`. Plan : `docs/00-plan.md` (I7). Brouillon : `pso/scratch/p157/`._

Demande de l'utilisateur : « permettre de passer l'écran de sélection de connexion. En gros une fois qu'on
sélectionne le multijoueur, les deux écrans suivants sont acceptés tout de suite et ça utilise une des deux
connexions par défaut. »

Légende : **mesuré** = lu dans le code (preuves `decomp/tests/mwshc/units/`), dans un vidage, ou obtenu par un
essai `qemu-sh4` ou un outil ; **supposé** = déduit, non essayé en jeu.

Depuis la phase 495, ce patch est dans l'image commune, lié dans l'extension : [641](641-connexion-image-commune.md).

## En bref

- Après « en ligne », le jeu montre **deux écrans d'accord**, puis le **choix du FAI** (deux connexions, puis
  une confirmation), puis les règles du serveur (mesuré, §1).
- Le patch valide d'office, par défaut : l'avis des frais (« Oui »), l'avis du serveur PSO (bouton A), le choix
  du FAI (connexion **1** ou **2**, réglable à la construction), sa confirmation (« Oui ») et les règles du
  serveur (« Oui »). Décision de l'utilisateur (2026-12-13) : « on lance la connexion dès qu'on choisit le
  multijoueur » ; les règles sont donc dans les écrans par défaut (`tout`). `--ecrans` garde les autres choix.
- Les deux connexions sont les **réglages FAI de la flash** de la Dreamcast (navigateur), lus au démarrage
  (mesuré, §2).
- **Repli** : connexion choisie absente ou incomplète → l'écran de choix normal s'affiche. Aucune connexion
  réglée → l'avis des frais normal s'affiche (mesuré sous `qemu-sh4`).
- **Forme** : 336 octets de code en **8C297040..8C297190** (zone libre, après la phase 156), et **un mot de pool**
  changé par écran. Sans extension. Compatible avec la phase 156 (`--with-156`).
- GDI `pso/scratch/p157/gdi/disc.gdi` (connexion 1, écrans par défaut, phase 156 incluse) : piste 3
  **`ce69dc150e3cfde5d8790132344441f86b42f722`** (avant l'ajout des règles au défaut : `d6eab4bc…`). `qemu-sh4` : 18/18 sur l'exécutable lu dans le GDI, et 15/15 pour
  la phase 156.

## 1. Les écrans après « en ligne » (mesuré)

Machine des écrans du frontend : `decomp/docs/arch/37-menus.md` §11. Un `frontend_screen_goto_*` appelé dans un
constructeur fait passer l'écran sans l'afficher (8C1CC1F0 `frontend_mode_run` remet la demande à 0 avant de
créer l'écran ; prouvé, `unit_8C1CC0B0.cpp`).

| # | Écran (indice) | Ce qu'on voit (texte anglais, `language_text`) | Validation → suite |
|---|---|---|---|
| 0 | `TAdNetModeSelect` (4) | « Connect to the network to participate in online network play. » / « Play the game offline » ([14][0..3]) | curseur 0 → 1 |
| 1 | `TAdOnlineFeeNotice` (7) | « In addition to purchasing a HUNTERS LICENSE, … Connect to the network now? » ([20][4] ; [20][5] avec l'adaptateur haut débit) + Oui/Non | Oui → si `isp_config_any_enabled` : `TAdLoginPassword`, sinon `TAdIspNotFound` ; Non → 0 |
| – | `TAdLoginPassword` (9), `TAdIspPassword` (8) | rien : leur constructeur passe à l'écran suivant ; `TAdIspPassword` pose 8C527C80 `server_notice_mode` = 1 | → `TAdServerNotice` |
| 2 | `TAdServerNotice` (12), mode 1 | « The PSO servers are an extension of the game. … » ([27][5]+[27][4]) ou « In order to identify your character, … » ([27][3]) selon `flash_reg_get_s2` ; bouton A | → `TAdHunLicence` |
| – | `TAdHunLicence` (20), `TAdSerialEntry` (10) | rien si le numéro de série et la clé sont sauvés (sinon leurs écrans de saisie) | → `TAdIspSelect` |
| 3 | `TAdIspSelect` (14) | « Select an ISP. » ; « < ISP1 > », « Dial Up Number:… », « User ID:… » ; « < ISP2 > » … ([28][0..4]) ; puis « Is this ISP OK? » YES/NO ([28][5..7]) | ligne 1 ou 5 → confirmation ; YES → `TAdServerRules` |
| 4 | `TAdServerRules` (13) | « Sonic Team maintains the servers for PSO Ver.2. … » ([28][9]) + Oui/Non | Oui → `change_sequence(31)` (numérotation, `TAdDialing`) |

- Textes lus dans `pso-ram.bin` (langue 1, anglais) par `language_text` (8C477C80) : mesuré.
- Avec l'**adaptateur haut débit** (8C472700 `network_config_ready` = 1), `TAdIspSelect` passe tout de suite à
  `TAdServerRules` (son constructeur) : pas de choix de FAI. Les vidages de Flycast ont `network_config_ready` = 1
  et deux FAI `flycast1` / `1234567` (mesuré) ; en mode modem, Flycast montre donc deux connexions identiques.
- **Les « deux écrans suivants »** de la demande : 1 et 2 (les deux écrans qui suivent « en ligne »), puis « une
  des deux connexions par défaut » : l'écran 3 (choix et confirmation). Le défaut du patch couvre les deux
  lectures possibles (écrans 1, 2 et 3). `--ecrans fai` ne passe que le choix du FAI et sa confirmation.
- Appelants (mesuré, mots de l'exécutable) : `frontend_screen_goto` de l'avis des frais (8C1CCAA8) n'est
  appelé que par `TAdNetModeSelect` ; celui du choix du FAI (8C1CCB50) par `TAdSerialEntry` seulement ; celui des
  règles (8C1CCB38) par `TAdIspSelect` seulement. `TAdServerNotice` sert aussi en mode 0 (menu titre,
  `TAdTitleMenu` pose le mode 0) : le patch ne touche pas ce mode.

## 2. Les deux connexions (mesuré, `str_0.cpp`)

- Au démarrage, 8C03570C `network_config_init` lit les réglages réseau de la **flash système** (bibliothèque
  `ntInf`, réglages du navigateur Dreamcast) :
  - 8C035C44 `isp_config_load` : trois entrées de 0x124 octets en 8C472704 `isp_entries` (entrée 0 = réglage 1,
    entrée 1 = réglage 2, entrée 2 = réglage courant), plus la configuration LAN 8C472A70 (si adaptateur) ;
  - 8C0367D4 `isp_config_load_dialup_entries` : numéros (3 par FAI) en 8C472B0C `dialup_phone` et identifiants
    en 8C472BBA `dialup_user`, par `ntinf_get_dial_info(0 ou 1)`.
- Rien ne vient de la VMU ni d'un fichier du disque.
- `TAdIspSelect` affiche les deux FAI. Une ligne n'est acceptée que si l'identifiant est non vide **et**
  8C0369D8 `isp_config_has_phone_number` = 1 (un des trois numéros, premier octet ni 0 ni 0xFF). Sinon : son
  0x50006 et la validation est annulée. La ligne d'un FAI sans numéro affiche « Phone number is not registered ».
- Validation : 8C03648C `isp_config_select_entry(e)` écrit 8C472B00 `isp_config_selected_entry` = e, recopie
  `isp_entries[e]` dans `isp_entries[2]` et son mot de passe dans 8C472CE9 `login_password`. C'est tout ce que
  l'écran écrit. La numérotation (8C0357EC `ppp_dial_phone_numbers`) lit ensuite `isp_entries[2]`.
- Rien n'est sauvé : le choix vaut pour la session (la RAM est rechargée au démarrage).
- Cas d'erreur du jeu : aucune connexion réglée (ni FAI, ni LAN) → après « Oui » de l'avis des frais,
  `TAdIspNotFound` (« Network settings on the Dreamcast have not been set up yet. … », [20][7]). Une seule
  connexion : la ligne de l'autre est refusée (son d'erreur).

## 3. Le patch (mesuré)

### 3.1 Principe

Chaque constructeur appelle sa fonction de création (message ou menu) par `mov.l @(pool),r0 ; jsr @r0 ;
mov.l @r15,r4` (`this` dans r4). On remplace **le mot du pool** par l'adresse d'une de nos fonctions
(`ext/connect157/connect157.cpp`, mwshc, `-O4`). Elle met l'écran dans l'état où le jeu le met après la
validation (mêmes champs, même attente de 5,5 ou 4,5 images, même `TAdTitle_begin_transition`) et ne crée
pas la fenêtre ; ou bien elle appelle la fonction d'origine (écran normal). Le `run_task` du jeu fait la suite.

| Écran | Mot de pool | Origine → nous | Notre fonction | Effet |
|---|---|---|---|---|
| `frais` | 8C1E5E58 | 8C1E600C → 8C297080 | `conn157_fee_notice` | si `isp_config_any_enabled` : choix 0 (Oui), état 2 ; sinon écran normal |
| `avis` | 8C23D304 | 8C23D49C → 8C2970BC | `conn157_server_notice` | mode 1 : état 2 (bouton A) ; mode 0 : écran normal |
| `fai` | 8C23DDB4 | 8C23E120 → 8C2970E0 | `conn157_isp_select` | FAI N complet : `isp_config_select_entry(N-1)`, ligne 1 ou 5, Oui, état 2 ; sinon écran normal |
| `regles` | 8C260FA0 | 8C26112C → (lié) | `conn157_server_rules` | choix 0 (Oui), état 2 |

- `--connexion N` écrit le mot 8C29718C `conn157_connexion` (1 ou 2). Une autre valeur donne l'écran normal.
- Le test du FAI est celui du jeu (identifiant non vide, un numéro) : il appelle les fonctions du jeu.
- Pas de repli sur l'autre FAI : si le FAI choisi manque, l'écran de choix normal s'affiche.
- Les rendus de ces quatre écrans sont vides (`rts`) et les destructeurs testent les pointeurs : sans message ni
  menu, rien n'est lu (mesuré).
- Pendant les 5 ou 6 images d'attente, le fond et le bandeau titre s'affichent, comme après une validation.

### 3.2 Contrôles de l'outil (à chaque construction)

- Chaque mot de pool vaut la fonction attendue ; il n'est lu que par **une** instruction (balayage des
  `mov.l @(disp,PC)` et `mova` du kilo-octet précédent), suivie de `jsr @r0 ; mov.l @r15,r4` ; aucun mot de
  l'exécutable ne pointe vers lui.
- Zone 8C297040..8C297190 : zéros dans `dp_address.dec` et `pso-ram.bin` (et dans les 12 autres vidages) ;
  aucun mot (aligné sur 2) de l'exécutable n'y pointe ; hors de 8C296BA0..8C296BCB (trampolines newserv),
  8C296D00..8C296DDC (talon d'extension) et 8C296E00..8C296FF0 (phase 156).
- Mots de branchement intacts dans les 13 vidages (y compris ceux pris en ligne avec patchs newserv).
- Patchs DC de newserv : aucune adresse dans nos mots ni dans notre zone (lu dans `system/client-functions/`).

### 3.3 Octets changés (GDI, connexion 1, écrans par défaut, avec la phase 156)

| Plage | Octets changés | Quoi |
|---|---:|---|
| 8C1E5E58..8C1E5E5B | 3 | mot « frais » : 8C1E600C → 8C297080 |
| 8C23D304..8C23D307 | 3 | mot « avis » : 8C23D49C → 8C2970BC |
| 8C23DDB4..8C23DDB7 | 3 | mot « fai » : 8C23E120 → 8C2970E0 |
| 8C296E00..8C296FF0 | 464 | code de la phase 156 |
| 8C297040..8C29718D | 303 | code de la phase 157 (336 octets, dont 33 nuls ; mot de connexion 8C29718C = 1) |
| 8C2F91F0..8C2F91F3 | 3 | mot de table 0x75 (phase 156) |
| 8C403CE8..8C403CEB | 3 | mot GD-ROM `gdg_fs_pvd` (`gdi_build`) |
| ailleurs | 0 | |

Total : 832 octets en 63 plages, égal à l'attendu (mesuré). Sans `--with-156`, les lignes de la phase 156
disparaissent. Avec `--connexion 2`, l'octet 8C29718C vaut 2.

## 4. Construction

```sh
CDI=~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi
python3 -I tools/dc/connect157.py build --cdi $CDI --gdi ../scratch/p157/gdi --work ../scratch/p157/work --with-156
# options : --connexion 2 ; --ecrans fai | frais,avis | tout (avec les règles)
python3 -I tools/dc/connect157.py selftest --work ../scratch/p157/selfwork --gdi ../scratch/p157/gdi/disc.gdi
```

Étapes de `build` : lien et contrôles (§3.2) ; avec `--with-156`, code et contrôles de `progress156.py`
(inchangé) ; essai `qemu-sh4` ; `DP_ADDRESS.JPN` réencodé, taille d'origine ; `gdi_build.build` ; relecture
complète ; exécutable décodé du GDI comparé à `dp_address.dec` ; essai `qemu-sh4` sur l'exécutable relu ;
`SHA1SUMS`.

GDI gardé : `pso/scratch/p157/gdi/` (connexion 1, `tout` = `frais,avis,fai,regles`, phase 156 incluse). `disc.gdi` `9d50b816…`,
`track01.bin` `12878ce7…`, `track02.raw` `aa64beff…`, `track03.bin` **`ce69dc150e3cfde5d8790132344441f86b42f722`** (avant l'ajout des règles au défaut : `d6eab4bc…`).
Deux constructions : même sha1 (mesuré).

## 5. Essai `qemu-sh4` (mesuré)

Image : l'exécutable chargé en 8C010000, `.bss` à zéro jusqu'en 8C530000. Le test (`ext/connect157/selftest.cpp`)
appelle **par les mots de pool de l'image**. Les fonctions de réglage du jeu (`isp_config_*`, `memset`,
`strncpy`) et `TAdTitle_begin_transition` sont les vraies ; les quatre fonctions de création sont remplacées par
des trampolines vers des talons qui comptent les appels. Le test écrit les réglages FAI dans les globales du jeu.

| Cas | Attendu |
|---|---|
| 1 | aucune connexion → avis des frais normal |
| 2, 3, 4 | FAI 1 seul, LAN seul, FAI 2 seul → « Oui » (état 2, choix 0, titre en transition) |
| 5, 6 | avis mode 1 → validé ; mode 0 → normal |
| 7, 8 | connexion 1, FAI 1 complet (numéro en case 1, ou en case 3 seulement) → FAI 1 choisi, `isp_entries[2]` et mot de passe recopiés, ligne 1, Oui |
| 9, 10, 11, 12 | identifiant vide ; pas de numéro ; FAI 1 absent mais FAI 2 complet ; numéro 0xFF → écran normal |
| 13, 14 | connexion 2 : FAI 2 complet → choisi (ligne 5) ; FAI 2 absent → normal |
| 15, 16 | mot de connexion 3 ou 0 → normal |
| 17 | règles → « Oui » (si branché) |
| 20..23 | écran non branché → fonction d'origine |
| 30 | mot de connexion rendu |

| Essai | Résultat |
|---|---|
| connexion 1 et 2 × écrans (défaut, tout, `fai`, `frais,avis`) × avec et sans 156 | 16 essais, tous OK (18, 18, 14, 9 cas) |
| phase 156 dans l'exécutable 156 + 157 | 15/15 |
| contre-épreuve : code présent, aucun mot changé | 5/5 (cas 20..23, 30) |
| contre-épreuve : mêmes mots d'origine, cas des écrans branchés | échecs exactement sur 2, 3, 4, 5, 7, 8, 13, 17 |
| exécutable lu dans le GDI | 18/18 ; phase 156 15/15 |

## 6. Procédure d'essai (T005, utilisateur)

Garder une copie de la carte mémoire. Personnage avec numéro de série et clé déjà sauvés.

**A. Flycast, modem** (BBA désactivé : deux FAI `flycast1` dans la flash de Flycast).
1. `pso/scratch/p157/gdi/disc.gdi`. Titre, choisir « en ligne ».
2. Attendu : ni l'avis des frais, ni l'avis du serveur, ni « Select an ISP. » ; un bref fond titre (≈ 0,1 s
   par écran), ni les règles du serveur : la **numérotation** commence.
3. Hors ligne : rien ne change. Menu titre → écrans de licence (mode 0 de l'avis) : inchangés.
4. Après une déconnexion ou un échec de numérotation, revenir au titre, refaire « en ligne » : même parcours
   (supposé : le jeu repasse par les mêmes constructeurs).
5. Option : GDI fait avec `--connexion 2` ; avec `$debug` sur newserv, `$readmem 8C472B00` → 1.

**B. Flycast, adaptateur haut débit.** Avis des frais et avis du serveur passés ; le choix du FAI était déjà
sauté par le jeu ; règles passées : la connexion commence.

**C. Console.**
1. **Deux connexions réglées** (navigateur, ou DreamPi) : comme A.
2. **Une seule connexion** (FAI 1) : avec `--connexion 1`, comme A ; avec un GDI `--connexion 2`, l'écran
   « Select an ISP. » s'affiche normalement (repli), avec le curseur habituel.
3. **Aucune connexion réglée** : l'avis des frais s'affiche normalement ; « Oui » → écran « Network settings …
   have not been set up yet » (comportement du jeu).
4. Phase 156 incluse : procédure de docs/dc/258 §6 B.

**Adresses de vidage** : mots 8C1E5E58, 8C23D304, 8C23DDB4 (= 8C297080, 8C2970BC, 8C2970E0) ; code
8C297040..8C297190 ; mot de connexion 8C29718C ; `isp_config_selected_entry` 8C472B00 ; `isp_entries`
8C472704 (entrée 2 en 8C47294C) ; `dialup_user` 8C472BBA.

## 7. Mesuré, supposé, limites

| Point | Niveau |
|---|---|
| Suite des écrans, textes, conditions | mesuré (preuves, `pso-ram.bin`) |
| Connexions = réglages FAI de la flash (`ntInf`) | mesuré (`str_0.cpp`) |
| Mots de pool lus une seule fois, zone libre, aucun pointeur | mesuré |
| Choix, repli, états posés | mesuré (`qemu-sh4`, fonctions du jeu réelles) |
| GDI : seuls les octets attendus changent ; deux constructions, même sha1 | mesuré |
| Enchaînement en jeu (états 2, attentes, transition du titre) sans fenêtre créée | supposé (mêmes chemins que le jeu ; non essayé en jeu) |
| Les « deux écrans » de la demande = avis des frais et avis du serveur | supposé (le défaut couvre aussi la lecture « choix + confirmation ») |

Limites :

- Pas de choix du FAI en jeu : changer de FAI demande un autre GDI (`--connexion`), ou de vider le FAI choisi
  (repli sur l'écran normal).
- Plus de « Non » possible sur l'avis des frais : B pendant la numérotation l'interrompt (code 12 de
  `ppp_dial_isp_number`, mesuré dans la preuve).
- Version US (2OEF, exécutable de l'EP) seulement. Pas de patch newserv : ces écrans précèdent la connexion.

## 8. Outils et fichiers

- `tools/dc/connect157.py` : `build`, `selftest`. Lit `ext/connect157/` et, avec `--with-156`, `progress156.py`
  (inchangé).
- `ext/connect157/connect157.cpp` (le patch), `ext/connect157/selftest.cpp` (l'essai).
- Aucun outil partagé modifié (pas de `verify.sh`).
- Brouillon `pso/scratch/p157/` : `gdi/` (le seul GDI gardé), `work/` (`REPORT.txt`), `selfwork/`, `build.log`,
  `build-2.log`, `selftest.log`, `dis.sh`, `txt.py`.
