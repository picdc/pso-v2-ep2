# 257 — Progression partagée : ce qui est gagné en ligne vaut hors ligne (phase 155, I6)

_2026-12-13. Spec : `specs/155-progression-1/`. Plan : `docs/00-plan.md` (I6). Brouillon : `pso/scratch/p155/`._

Demande de l'utilisateur : « regarde comment faire en sorte que ce qui est débloqué en multijoueur (quêtes et
accès aux zones supérieures, donc les flags de quête je suppose) s'applique également au solo. »

Légende : **mesuré** = lu dans le code (preuve à l'octet ou pseudo-C de `decomp/build/src/`), dans l'image ou sur le
disque ; **supposé** = déduit, non essayé en jeu. Les vidages `decomp/dumps/` (22 sur 23 pris en ligne avec des patchs
client) ne servent qu'à illustrer, jamais de preuve.

## En bref

- **Un seul jeu de drapeaux (mesuré).** `quest_flags` (8C4EC1E0) : 4 difficultés × 0x80 octets, 1 024 drapeaux par
  difficulté. Sauvegardés dans la fiche du personnage, `char_file_part2` + 0x44 (0x200 octets ; fichier VMU
  `PSOV2_MAIN_DATA`). Le même tableau sert hors ligne et en ligne.
- **Cause (mesuré).** En ligne (séquence 16), 8C177E6C `quest_flags_save_to_char_file` ne recopie rien, la sauvegarde
  en ligne (8C18055C) écrit la fiche telle quelle, et 8C115DB8 `lobby_enter_from_game` recharge `quest_flags`
  depuis la fiche au retour au salon. **Rien de ce qui est posé en partie en ligne n'est jamais sauvé.**
- **Deuxième cause (mesuré).** Le téléporteur principal (8C1BE398) lit d'autres drapeaux selon le mode : en ligne
  0x17, 0x20, 0x2A (boss vaincus), hors ligne 0x18, 0x21, 0x30 (posés par le Principal après le compte rendu, et
  à l'entrée des Ruines). Les quêtes hors ligne (8C22F250) dépendent aussi de 0x18, 0x21, 0x30.
- **Solution retenue.** Extension `ext/progress155/` (512 octets, un seul mot changé dans le jeu : l'entrée 0x75
  de la table des sous-commandes). À chaque pose de drapeau faite par ce client en ligne, hors défi et hors
  bataille, les drapeaux de progression (boss, zones, Dark Falz ; 19 drapeaux) sont aussi écrits dans la fiche,
  avec leur équivalent hors ligne (0x17→0x18, 0x20→0x21, 0x2A→0x30). Format de la sauvegarde inchangé.
- **GDI (hors dépôt).** `pso/scratch/p155/gdi/disc.gdi`, piste 3 sha1 `717f013efcf13f0920ac3b19a6851d75fc8a2885`
  (`SHA1SUMS` à côté). Essai `qemu-sh4` du code : 15/15 cas. Essai Flycast et console : l'utilisateur (§4).

## 1. Où vivent les drapeaux (T001)

### 1.1 Drapeaux de quête (mesuré, preuve `decomp/tests/mwshc/units/quest.cpp`)

| Adresse | Nom | Rôle |
|---|---|---|
| 8C4EC1E0 | `quest_flags` | u8[4][0x80] ; drapeau n de la difficulté d = bit (7 − n % 8) de l'octet d·0x80 + n / 8 |
| 8C480EC0 | `difficulty` | 0 Normal, 1 Hard, 2 Very Hard, 3 Ultime ; en ligne : celle de la partie (commande 64) |
| 8C4EC4E4 | `char_file_part2` | pointeur ; + 0x44 : copie sauvegardée des 0x200 octets (+ 0x244 : banque) |
| 8C177AF8 | `quest_flags_load_from_char_file` | `quest_flags` ← part2 + 0x44 |
| 8C177E6C | `quest_flags_save_to_char_file` | **sort en séquence 16** ; sinon fil de sortie de quête, puis part2 + 0x44 ← `quest_flags` |
| 8C177B24 | `quest_flag_set_or_send` | séquence 16 : 6x75 (8C1A7614) ; sinon pose locale (8C177B58) |
| 8C177C24 / 8C177DDC | `…_for_difficulty` | pose / lecture pour une difficulté donnée |
| 8C1A75E4 | `sub6x75_handler` | 6x75 reçu : action 0 pose, 1 efface (difficulté courante) |
| 8C01B16C | `sub6x6F_handler` | 6x6F : copie **entière** des 0x200 octets (envoyés par le meneur, 8C01AE00) |

- `get_current_sequence()` (8C01C25C) vaut 0xF hors ligne et 0x10 (16) en ligne (8C05BE44 `is_online_game`).
- **Par difficulté** : oui, partout. **Par mode** : non, un seul tableau. Le mode change seulement qui écrit et
  ce qui est sauvé.
- **Pose en ligne** : 8C036BEC `send_subcommand` envoie la 6x75 **et** la rejoue localement
  (`dispatching_local_subcommand` 8C4732C8 = 1 pendant l'appel) : le drapeau est posé chez soi par le même
  gestionnaire que celui des 6x75 reçues (mesuré). La table des sous-commandes a l'entrée {0x00070075, 8C1A75E4}
  en 8C2F91EC (mesuré dans l'image).
- **Arrivée dans une partie** : le meneur envoie 6x6F (8C01AE00, appelé avec les autres états du jeu), qui écrase
  les 4 difficultés. newserv peut aussi rejouer des 6x75 de synchronisation (fait lu dans newserv).
- **Drapeaux d'événement** (256 octets en `guild_card_file` + 0x3214, fichier des cartes de guilde) : autre
  chose, propres aux quêtes (doc `decomp/docs/arch/36-quetes.md` §10). Non concernés ici.

### 1.2 Ce que veulent dire les drapeaux de progression (mesuré, sites d'écriture)

| Drapeau | Posé par | Sens |
|---|---|---|
| 0x0B | `map_city_off` (Principal, intro) | premier entretien ; lu par 8C0206C4 (point d'apparition en ville) |
| 0x14 | 8C09D38C `area_forest01_init` | Forêt atteinte |
| 0x16, 0x17 | `TBoss1Dragon` (création, mort) | Dragon rencontré, vaincu |
| 0x18 | `map_city_off`, label 7 (Principal) | **compte rendu du Dragon** → Grottes hors ligne |
| 0x1E | init des Grottes (8C1C5604) | Grottes atteintes |
| 0x20 | `TBoss2DeRolLe` (mort) | De Rol Le vaincu |
| 0x21 | `map_city_off`, label 9 (Principal) | **compte rendu de De Rol Le** → Mines hors ligne |
| 0x28 | 8C1887FC `area_machine1_init` | Mines atteintes (recopié depuis la phase 158) |
| 0x29, 0x2A | `TBoss3VoloptCore` | Vol Opt rencontré, vaincu |
| 0x2C..0x2E, 0x2F | `TOMonumentAncient02` | les trois monuments, puis les trois ensemble (lus par la porte `TODoorVoShip`) |
| 0x30 | 8C1BE444 `mainwarp_unlock(8)` | Ruines atteintes (posé aux deux modes à l'arrivée en zone 8) |
| 0x32..0x37 | `TBoss4Type3` | phases de Dark Falz ; 0x35 fin en Normal, 0x37 fin au-delà |
| 0x65.., 0x100.. | quêtes hors ligne, 8C22F250 | quêtes faites et débloquées (guichet hors ligne) |

Script de la ville hors ligne `map_city_off_e.bin` (dans `GSL_CITY.GSL`, désassemblé par l'outil de la phase 144) :
le Principal (orateur 1001) lit les drapeaux 11..48 (décimal) et prend la branche du plus avancé :
0x30 → label 14, 0x2B → 13, 0x2A → 12, 0x28 → 11, 0x21 → 10, 0x20 → 9 (pose 0x21), 0x18 → 8, 0x17 → 7 (pose 0x18),
0x16 → 6, 0x15 → 5, 0x14 → 4, 0x0C → 3, 0x0B → 2, sinon intro (pose 0x0B). **Conséquence (mesuré)** : si 0x20 est
posé, le Principal ne passe plus par le label 7 ; 0x18 ne serait jamais posé par lui.

### 1.3 Accès aux zones (mesuré)

8C1BE398 `main_warp_unlock_from_story_flags` (appelée par 8C1BE564 `TObjCityMainWarp_open_prompt` hors quête) :
bit 0 (Forêt) toujours ; bit 2 (Grottes), bit 5 (Mines), bit 7 (Ruines) selon :

| Mode | Grottes | Mines | Ruines |
|---|---|---|---|
| hors ligne | 0x18 | 0x21 | 0x30 |
| en ligne | 0x17 | 0x20 | 0x2A |

`mainwarp_unlock(zone)` ajoute la zone où l'on arrive (8C0E7FE4 hors ligne, 8C115660 en ligne) ; pour la zone 8
il pose aussi 0x30. Lecture par `quest_flag_get` : **difficulté courante**.

### 1.4 Quêtes débloquées (mesuré)

- **Hors ligne** : 8C22F230 `offline_quest_refresh_unlocks`, à chaque ouverture de la liste du guichet
  (`THunterGuildSeqOffline`), efface 21 drapeaux de déblocage (table 8C2ED088) puis 8C22F250 les recalcule :
  0x64, 0x66, 0x6A toujours ; puis selon les quêtes faites (0x65, 0x67, 0x6B…) **et** 0x18, 0x21, 0x30.
  Une entrée de `QTOFFTITLELIST_*.REL` est listée si son drapeau +0x1D0 est posé (+0x1D2 : faite).
- **En ligne** : la liste vient du serveur. Le client lui envoie seulement, au choix d'une entrée, le nombre de
  boss vaincus (8C21E054 `story_get_cleared_boss_count` : 0x33, 0x2A, 0x20, 0x17) par `TProtocol_send_action_flags`.

### 1.5 Difficultés et Ultime (mesuré)

Hors ligne, 8C0EC750 `TAdDifficultySelect_ctor` : Hard si (Normal, 0x35), Very Hard si (Hard, 0x37), Ultime si
(Very Hard, 0x37) ; aucun choix si la somme vaut 0. En ligne, le choix est fait à la création de la partie
(serveur et niveau), pas par ces drapeaux.

### 1.6 Modes de jeu

- Hors ligne : séquence 0xF, un joueur. **Supposé** : pas de multijoueur hors ligne (écran partagé) sur DC v2 ;
  aucun chemin de code vu pour cela.
- En ligne : séquence 16, salon et partie. Bataille (8C02B2A4 `is_battle_mode`) et défi
  (`challenge_mode_ctrl` 8C527F40) ont leurs propres règles ; la sauvegarde 8C18055C ne sauve pas en bataille ni
  en défi de type 2.

### 1.7 Ce qui est sauvé et quand (mesuré)

| Moment | Fonction | Drapeaux |
|---|---|---|
| chargement de la fiche | 8C17FBB0 `char_file_decode_loaded_image` | part2 → `quest_flags` |
| sauvegarde hors ligne | 8C18055C (séquence ≠ 16) | `quest_flags` → part2 → VMU |
| sauvegarde en ligne, à chaque changement d'étage en partie | 8C18055C via `game_mode_online_change_floor` | part2 **tel quel** → VMU (bit 0 de part2 posé) |
| image envoyée / mise à jour en ligne | 8C181050 `char_file_update_vmu_image` | `quest_flags_save` sort ; part2 tel quel |
| retour au salon | 8C115DB8 `lobby_enter_from_game` | part2 → `quest_flags` (perte de ce qui a été gagné) |

- Le serveur ne reçoit pas les drapeaux : la commande 61/98 du DC v2 porte inventaire, apparence, records et
  recherche (0x4F0 octets ; fait lu dans newserv). Le serveur ne voit que les 6x75 et 6x6F de la partie.
- Le fork newserv de `pso-solo-enhancement` (faits seulement) garde un double des drapeaux côté serveur et les
  relit ou les réécrit dans la RAM du client par des patchs ; ce n'est pas le jeu d'origine.
- Vidage `pso-ram-nol-dead-plain.bin` (en ligne, patché ; illustration seulement) : la RAM a 0x1E (Grottes
  atteintes) que la fiche n'a pas. Cohérent avec la cause.

## 2. Cause et solutions (T002)

### 2.1 Cause exacte

1. **Rien n'est sauvé en ligne** : `quest_flags_save_to_char_file` teste `get_current_sequence() == 16` et sort ;
   la sauvegarde en ligne n'appelle même pas cette fonction. Le retour au salon recharge l'ancienne copie.
   Ce n'est pas un stockage distinct : c'est la même fiche, jamais mise à jour en ligne.
2. **Drapeaux d'accès différents** : même sauvés, 0x17/0x20/0x2A n'ouvriraient pas le téléporteur hors ligne, qui
   attend 0x18/0x21/0x30 (comptes rendus au Principal). Et le Principal saute le label 7 dès que 0x20 est posé.
3. Ce que l'on reçoit d'un autre joueur (6x6F du meneur) écrase tout le tableau en RAM ; le sauver tel quel
   importerait la progression du meneur.

Hors ligne → en ligne marche déjà : la fiche chargée alimente `quest_flags` dans le salon et dans les parties que
l'on crée.

### 2.2 Solutions comparées

| Solution | Principe | Pour | Contre |
|---|---|---|---|
| A. Sauver `quest_flags` en ligne | enlever la sortie en séquence 16 | 1 instruction | sauve les drapeaux du meneur (6x6F) et ceux des scripts de quêtes en ligne ; effacements compris ; ne règle pas 0x17/0x18 |
| B. Fusion au chargement | OU d'une copie « en ligne » au chargement de la fiche | | il faut d'abord une copie sauvée : même problème que A, plus un format |
| C. Lecture commune | téléporteur, quêtes hors ligne et difficultés lisent aussi les drapeaux en ligne | rien dans la sauvegarde | trois fonctions à changer ; ne règle pas la cause 1 (rien n'est sauvé) |
| **D. Recopie à la pose (retenue)** | sur chaque 6x75 posée par ce client : drapeaux de progression → part2, avec l'équivalent hors ligne | sauvegarde au format d'origine ; seulement ce que l'on a fait ; seulement la progression | une liste de drapeaux à tenir |

### 2.3 Risques

- **Fiche refusée ou marquée par un serveur.** Le DC v2 n'envoie pas la fiche (61/98 sans drapeaux) : rien à
  refuser (fait newserv). Le bit serveur 0x40 de l'octet 7 de la fiche (`docs/dc/252-place-cdr.md`) n'a rien à voir
  ici : l'extension n'écrit que dans part2 + 0x44..+0x243. **Supposé** : aucun serveur ne contrôle ces bits.
- **Sauvegarde VMU.** Format, taille, somme et clés inchangés (seuls des bits du champ existant). Un jeu non
  moddé lit la fiche normalement ; il garde ces bits (hors ligne il recharge et resauve le même tableau).
- **Accès à Ultime trop tôt.** Ultime hors ligne demande (Very Hard, 0x37) : avoir vu mourir Dark Falz en Very Hard,
  en ligne, sur son propre client. C'est voulu (« débloqué en multijoueur »). Un joueur de bas niveau emmené par une
  équipe y accède aussi ; c'est le même cas qu'en ligne.
- **Récit sauté.** Les équivalents posent 0x18/0x21 sans compte rendu au Principal ; ses dialogues des labels 7 et
  9 ne seront pas vus. Ruines : 0x30 sans les trois monuments (règle en ligne).
- **Quêtes en double.** Aucun drapeau de quête hors ligne (0x64.., table 8C2ED088) n'est recopié. Les quêtes hors
  ligne débloquées par 0x18/0x21/0x30 apparaissent si leurs quêtes préalables sont faites, comme hors ligne.
- **Effet en ligne (supposé, sans danger).** Les boss vaincus restent dans la fiche : la session suivante, une
  partie créée par ce joueur a ces drapeaux (téléporteur, nombre de boss envoyé au serveur pour les quêtes).
  C'est déjà le cas pour une progression faite hors ligne.
- **Boss vaincu par un équipier.** Seules les poses faites par ce client comptent. **Supposé** : chaque client
  présent dans la salle exécute la mort du boss et pose lui-même le drapeau (indice : newserv traite la 6x75 de
  fin de Dark Falz client par client). Un joueur resté ailleurs ne reçoit rien : comme hors ligne.

### 2.4 Recommandation

D, petite et sûre : un mot de table changé, 512 octets en 8CF80000, aucun format nouveau, rien d'envoyé au
serveur. Faite (§3).

## 3. Extension (T003)

### 3.1 Code (`ext/progress155/progress155.cpp`, mwshc)

`ext155_sub6x75(cmd)` remplace le gestionnaire de la 6x75 dans la table (mot 8C2F91F0 : 8C1A75E4 → 8CF80160) :

1. appelle 8C1A75E4 `sub6x75_handler(cmd)` (comportement d'origine, inchangé) ;
2. si `action == 0`, `ext155_record(flag)` : rien si la pose vient du réseau (`dispatching_local_subcommand` = 0),
   hors séquence 16, en défi ou en bataille, ou si le drapeau n'est pas dans la liste ; sinon pose le bit dans
   part2 + 0x44 pour `difficulty`, puis son équivalent hors ligne.

Liste (18) : 0x14, 0x16, 0x17, 0x1E, 0x20, 0x29, 0x2A, 0x2C..0x30, 0x32..0x37. Équivalents : 0x17→0x18,
0x20→0x21, 0x2A→0x30. Les effacements ne sont jamais recopiés.

| Symbole | Adresse |
|---|---|
| `_ext155_is_progress_flag` | 8CF80000 |
| `_ext155_offline_flag` | 8CF80050 |
| `_ext155_set_saved` | 8CF80070 |
| `_ext155_record` | 8CF800D8 |
| `_ext155_sub6x75` | 8CF80160 |

### 3.2 Outil (`tools/dc/progress155.py`)

```sh
CDI=~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi
python3 -I tools/dc/progress155.py build --cdi $CDI --gdi ../scratch/p155/gdi --work ../scratch/p155/work
python3 -I tools/dc/progress155.py --selftest ../scratch/p155/selftest-work
```

`build` : contrôles de l'image d'origine (entrée 0x75 de la table, littéral de `get_current_sequence` dans
8C177E6C), essai `qemu-sh4`, `tools/dc/extension.py` avec `--gdi` (lien, branchement, talon sous `qemu-sh4`,
GDI relu fichier par fichier), puis relecture du paquet dans le GDI et `SHA1SUMS`. Aucun outil partagé modifié.

### 3.3 Résultats (mesuré)

- Essai `qemu-sh4` (`ext/progress155/selftest.cpp`, sans le jeu) : **15/15** — Dragon en Normal (0x17 + 0x18),
  De Rol Le en Hard (0x20 + 0x21, autres difficultés intactes), Vol Opt en Very Hard (0x2A + 0x30), Dark Falz en
  Ultime, drapeau hors liste, effacement, hors ligne, défi, bataille, fiche absente, difficulté hors bornes, pose
  venue du réseau, liste exacte (18 sur 1 024), position du bit pour les 1 024 drapeaux (formule indépendante),
  balayage complet.
- Exécutable = relink A + 198 octets (réserve, talon, mot d'entrée) ; paquet 552 octets ; extension
  8CF80000..8CF80200, hors du tas ; talon sous `qemu-sh4` : valide, somme fausse, magie fausse OK.
- GDI `pso/scratch/p155/gdi/` : `disc.gdi` `9d50b816…`, `track01.bin` `12878ce7…`, `track02.raw` `aa64beff…`,
  `track03.bin` **`717f013efcf13f0920ac3b19a6851d75fc8a2885`** ; relu : 1 845 fichiers identiques à l'attendu,
  secteurs justes, paquet valide, branchement 8C2F91F0 → 8CF80160.

## 4. Procédure d'essai (T005, utilisateur)

Flycast avec `pso/scratch/p155/gdi/disc.gdi`, une carte mémoire dont on garde une copie. Serveur newserv.

**A. Vérification rapide (sans boss).**
1. Hors ligne : charger un personnage qui n'a jamais été en Forêt **en Hard** (ou un nouveau personnage).
2. En ligne : créer une partie **Hard**, descendre en Forêt 1 (pose 0x14 en Hard), reprendre le téléporteur vers
   Pioneer 2 (changement d'étage = sauvegarde VMU en ligne), puis quitter proprement.
3. Vidage RAM conseillé au salon après le retour : `*(u32 *)8C4EC4E4` = part2 ; l'octet part2 + 0x44 + 0x80 + 2
   doit avoir le bit 0x08 (drapeau 0x14 en Hard : octet 0x14/8 = 2, bit 7 − 4 = 3). Sans l'extension, il resterait
   à 0. Contrôle de l'extension : 8CF80000 commence par le code de `_ext155_is_progress_flag`, mot 8C2F91F0 =
   8CF80160.

**B. Boss (le vrai cas).**
1. En ligne, partie Normal (ou plus) : vaincre le Dragon dans la salle, revenir à Pioneer 2 par le téléporteur.
2. Hors ligne, même personnage, même difficulté : le téléporteur principal propose les **Grottes** sans passer
   par le Principal. Vidage : part2 + 0x44 + d·0x80 + 2 bit 0x01 (0x17) et + 3 bit 0x80 (0x18).
3. Même chose pour De Rol Le (Mines : +4 bit 0x80 pour 0x20, bit 0x40 pour 0x21) et Vol Opt (Ruines : +5 bit
   0x20 pour 0x2A, +6 bit 0x80 pour 0x30).
4. Dark Falz en Normal en ligne → hors ligne, le choix Hard apparaît (0x35 : +6 bit 0x04 en Normal).
5. Guichet hors ligne : si les trois premières quêtes hors ligne sont faites (0x65, 0x67, 0x6B), les quêtes qui
   demandent les Grottes apparaissent.

**C. Non-régression.**
- Hors ligne pur : Dragon vaincu → Principal → Grottes, comme avant (l'extension ne fait rien en séquence 0xF).
- En ligne : rejoindre la partie d'un joueur plus avancé ne doit rien ajouter à sa fiche hors ligne (6x6F ignoré).
- `$qset` (newserv, débogage) n'est pas recopié : c'est une pose venue du réseau.
- Bataille et défi : rien de recopié.

Console : graver comme les GDI précédents (`docs/dc/254-gdi-1.md`).

## 5. Mesuré, supposé, limites

| Point | Niveau |
|---|---|
| Un tableau pour les deux modes, 4 difficultés, fiche + 0x44 | mesuré (preuve `quest.cpp`) |
| Rien de sauvé en ligne ; rechargement au salon | mesuré (preuve et pseudo-C) |
| Drapeaux du téléporteur par mode ; Principal 0x17→0x18, 0x20→0x21 | mesuré (preuve `unit_8C1BE36C.cpp`, script du disque) |
| Pose en ligne rejouée localement, `dispatching_local_subcommand` | mesuré (pseudo-C `gap_8C036B84.c`, preuve) |
| Le DC v2 n'envoie pas les drapeaux au serveur | fait newserv (format 61/98) |
| Chaque client présent pose lui-même le drapeau de boss | supposé |
| Pas de multijoueur hors ligne sur DC v2 | supposé |
| Aucun serveur ne contrôle ces bits | supposé |
| Comportement en jeu (téléporteur, guichet, difficultés) | supposé, à essayer (§4) |

Limites : une progression gagnée en ligne **avant** cette extension est perdue (jamais sauvée) ; seule une
nouvelle victoire compte. Les drapeaux propres aux quêtes en ligne ne sont pas recopiés (ils n'ont pas de sens hors
ligne et pourraient heurter les numéros des quêtes hors ligne).

## 6. À reverser à decomp

- `docs/arch/36-quetes.md` §10 : préciser que la sauvegarde en ligne (8C18055C, séquence 16) n'appelle pas
  `quest_flags_save_to_char_file` et que 8C115DB8 recharge les drapeaux au retour au salon.
- Sens des drapeaux de progression (tableau §1.2), dont 0x18/0x21 posés par le Principal (`map_city_off`,
  labels 7 et 9), 0x30 par `mainwarp_unlock(8)`, 0x2C..0x2F par `TOMonumentAncient02`.
- Conditions de 8C0EC750 `TAdDifficultySelect_ctor` (§1.5).
- Rôle de `dispatching_local_subcommand` pour distinguer une 6x75 à soi d'une 6x75 reçue.

## 7. Brouillon

`pso/scratch/p155/` : `tools/cityscr.py` (désassemblage des scripts de zone du disque), `city_off_e.txt`,
`build.log`, `work/` (rapport, extension, essai), `selftest-work/`, `gdi/`.
