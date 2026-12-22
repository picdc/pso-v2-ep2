# 410 — Une sauvegarde propre à notre version (phase 295, étude)

_2026-12-22. Coordination. Étude sans code de jeu. Décision de l'utilisateur du jour : on peut changer la sauvegarde,
quitte à ce qu'elle ne marche qu'avec notre version. Cadre : un fichier à part, que le jeu d'origine ne voit pas ;
l'ancien fichier reste intact ; conversion à sens unique au premier lancement._

Sources : symboles et décompilation de pso-v2-decomp (`decomp/symbols/`, `decomp/build/src/game/units/TAdVmuSaveCheck.c`,
`TCheckRoomSequence.c`, `TShopGetItemWindow.c`), docs 263 et 271, `decomp/docs/arch/13-peripheriques.md` §4,
`31-joueurs.md`, `33-objets.md` §5.4. Valeurs mesurées dans `decomp/dumps/pso-ram.bin` (code vierge) et dans
`decomp/build/baserom.bin` (mots littéraux). GC : export Ghidra hors dépôt (`build/decomp/`). newserv : branche locale
`feature/dc-v25` (645f6510), lue seulement. Rien n'a tourné en jeu.

## 1. Le format actuel

### 1.1 Fichiers sur la VMU

| Fichier | Contenu | Données | Fichier VMU | Blocs réservés |
|---|---|---|---|---|
| `PSO______SYS` | personnage (une fiche par VMU) | 0x16FC (5 884 o) | 0x197C (6 524 o) | **15** (`char_file_vmu_blocks`, 8C4EC608) |
| `PSO______2GC` (sinon l'ancien `PSO______GCD`) | 100 cartes de guilde, réglages du son, BGM, UDP | 0x3314 (13 076 o) | 0x3594 | **30** (`guild_card_vmu_blocks`, 8C4EC60C) |
| `PSO______IMG`, `PSO_DEMO.bin`, `PSO______0xx` | capture, démo, quêtes VMU | — | — | à part |

- En-tête VMU : 0x80 octets + une image d'icône de 0x200, soit **0x280**. Commentaires `PSOV2/MAIN_DATA` (deux
  chaînes, 8C3252A5 et 8C3252B7), icône 8C291D38/8C291D58. Écrit par `buMakeBackupFileImage`, qui calcule aussi la
  somme de l'en-tête VMU.
- Les deux tailles sont posées une seule fois, dans 8C17C53C `char_files_init` (`= 0xF`, `= 0x1E`). Tout le reste lit
  les variables (22 mots littéraux pointent sur 8C4EC608).
- Le nom `PSO______SYS` est **une seule chaîne** (8C325298), citée par **32** mots littéraux. La changer change donc le
  nom partout : lecture, écriture, recherche, contrôle de place, « NEW GAME ».
- Tampon du fichier : 8C4EC610, `blocs × 512` octets (`char_file_vmu_buffer_alloc` 8C17E8E0, sur le tas système).

### 1.2 L'image de 0x16FC octets

| Offset | Taille | Contenu |
|---|---|---|
| +0x0000 | 4 | CRC-32 (polynôme 0xEDB88320) de l'image, champ mis à 0 (8C17EB88) |
| +0x0004 | 0x41C | partie 1 = fiche (`char_file_part1`, 8C4EC4E0) : objets, stats, apparence, palettes, techniques |
| +0x0420 | 0x12D8 | partie 2 (`char_file_part2`, 8C4EC4E4) |
| +0x16F8 | 4 | clé aléatoire du second tour (mot 0x5BE) |

Partie 2 (offsets relatifs) : +0x000 drapeaux de validation, +0x004 date de création, +0x008 signature 0xA205B064,
+0x00C temps de jeu, +0x010 options, +0x014 compteur de sauvegardes, +0x018 identifiant et mot de passe PPP,
+0x044 drapeaux de quête (0x200), **+0x244 banque** (nombre u32, meseta u32, puis 60 × 0x18 dès +0x24C, jusqu'à
+0x7EC), +0x7EC carte de guilde du joueur, +0x86C chats symboles (12 × 0x58), +0xC8C raccourcis (20 × 0x40),
+0x118C numéro et clé V1, +0x11AC records de bataille, +0x11C4 records du défi (0xA0), +0x1264 raccourcis de
techniques, +0x128C Choice Search, +0x12B8 numéro et clé V2. Même disposition que `PSODCV2CharacterFile` de newserv.

Entrée de banque (0x18) : `ItemData` 0x14, u16 quantité +0x14, u16 présence +0x16.

### 1.3 Contrôle et chiffrement

- **Chiffrement** (8C17F58C `char_file_encrypt`) : clé tirée au hasard dans le mot 0x5BE, CRC en tête, flux
  `PSOV2Encryption`, puis mélange des octets par blocs de 0x100 (8C0382E8). Clé de base : `flash_reg_get_n2`
  (8C23D660), sinon `flash_reg_get_n1` (8C23D640). Elle vient de la mémoire flash de la console.
- **Lecture** (8C17FBB0 `char_file_decode_loaded_image`) : essaie N2 puis N1 (`char_file_decrypt` + 8C181F50
  `char_file_check_integrity`), puis l'ancien format de 0x1550 octets (Ver.1) avec S2 et S1.
- **Contrôle** : signature 0xA205B064 et bit 0x10 de +0x420 absent, puis CRC. L'en-tête (date de création,
  compteur) décide si un fichier peut être écrasé (8C181ED0, doc 263 §3).
- La constante 0x16FC apparaît **77 fois** dans `TAdVmuSaveCheck.c` (tampons temporaires, boucles, CRC, chiffrement).
  Agrandir l'image en place serait donc lourd.

### 1.4 Fonctions DC

| Rôle | Adresses |
|---|---|
| Tâche de chargement et sauvegarde | 8C17E6FC `vmu_file_task_update` (états 2..9 et 0xC..0xE) |
| Lire / écrire le fichier | 8C1815DC `vmu_load_system_file`, 8C1811B0 `vmu_begin_load_system_file`, 8C181E28 `vmu_save_system_file`, 8C010298 `vmu_save_file` (`buSaveFile`, date RTC) |
| Construire l'image | 8C17FAA0 `vmu_build_main_data_file`, 8C17F434 `main_data_build_vmu_image` (seuls endroits où `save_size = 0x16FC`) |
| Décoder | 8C17FBB0, 8C17F778 `char_file_decrypt`, 8C181F50, 8C182088 (Ver.1) |
| Sauvegardes en jeu | 8C18055C `char_file_save_to_vmu`, 8C181050 `char_file_update_vmu_image`, 8C181708 `char_file_force_save`, 8C17EC58 `char_file_save_reload_check`, 8C182D74 `char_file_save_inventory_only` |
| Contrôle à l'écran | mode 27, 8C1846A0 `game_mode_vmu_save_check_init` (tampon 0x3C00 = 30 blocs) |
| Place sur la VMU | 8C03F818 `frontend_check_vmu_space`, 8C0E9644 `TAdVmuSpace_calc_blocks_needed`, 8C1CBEB4 `vmu_free_blocks_for_system_file` |
| Recherche du fichier | 8C01018C `vmu_find_drive_with_file`, 8C03FA5C `title_check_system_file`, 8C03FC64 `title_poll_system_file`, 8C1CB21C `start_menu_handle_new_game` |
| Banque ↔ fiche | 8C15B640 `bank_load_from_char_file`, 8C15B6C4 `bank_save_to_char_file` |

## 2. Ajouter un fichier à part

**Nom.** Changer la chaîne 8C325298 (12 caractères) suffit à ce que tout le jeu lise et écrive le nouveau fichier.
Proposition : `PSO_V25__SYS`. Commentaires VMU : `PSOV2.5/MAIN` dans les deux chaînes (même place ou moins). Le jeu
d'origine ne cherche que `PSO______SYS` : il ne voit pas le nouveau fichier.

**Contenu.** Ne pas toucher à l'image de 0x16FC : la garder telle quelle, chiffrée comme aujourd'hui, et ajouter
**après elle** un bloc d'extension. Les 77 emplois de 0x16FC restent justes ; les relectures de contrôle (en-tête,
compteur) ne lisent que l'image.

Bloc d'extension proposé (version 1) :

| Offset | Taille | Contenu |
|---|---|---|
| +0x000 | 4 | marque `P25S` |
| +0x004 | 2 + 2 | version (1), taille du bloc |
| +0x008 | 4 | CRC-32 du bloc, champ à 0 |
| +0x00C | 4 | drapeaux (bit 0 : converti depuis `PSO______SYS`) |
| +0x010 | 4 | nombre d'objets en banque (0..200) |
| +0x014 | 140 × 0x18 = 0xD20 | places 61 à 200 de la banque |
| +0xD34 | 8 | compteurs de matériaux : puissance, esprit, esquive, défense, chance, précision ; 2 réservés |
| +0xD3C | 0x148 | réserve (328 octets) |

**Taille.** 0x280 + 0x16FC + 0xE84 = 0x2800 octets = **20 blocs** (0x197C + 0xD3C = 9 912 octets utiles).
21 blocs donneraient 840 octets de réserve. Il faut changer la constante 0xF de 8C17C53C (un octet) ; le tampon du
fichier passe de 7 680 à 10 240 octets sur le tas système (+2 560). Le tampon du mode 27 (30 blocs) suffit.

**Écriture.** Les deux constructeurs (8C17FAA0, 8C17F434) passent `save_size = 0x16FC + 0xE84` et une zone continue
[image | extension]. À vérifier dans la phase : 8C17F434 reçoit-il `char_file_image` ou une image temporaire de 0x16FC ?

**Lecture.** 8C17FBB0 recopie l'image comme avant, puis lit l'extension à +0x280 + 0x16FC : marque, version, CRC.
Extension absente ou fausse : banque réduite aux 60 places de l'image, compteurs selon la règle de conversion.

**Conversion à sens unique.** Au démarrage, si `PSO_V25__SYS` manque et que `PSO______SYS` existe sur la VMU :
lecture de l'ancien fichier sous son nom (seuls points touchés : la recherche 8C01018C et la lecture 8C1815DC, en
lecture seule), décodage normal, extension neuve, drapeau « converti ». La première sauvegarde écrit le nouveau
fichier. L'ancien n'est **jamais** ouvert en écriture. Les chemins de sauvegarde qui relisent le fichier pour en
comparer l'en-tête trouvent le nouveau absent : ils écrivent (comportement d'origine, doc 263 §3).

**Place sur la VMU.** Ancien 15 + cartes 30 + nouveau 20 = **65 blocs** sur 200. Le contrôle de place (8C03F818,
8C0E9644, 8C1CBEB4) suit le nom et la taille : sans 20 blocs libres (plus 30 sans fichier de cartes), le jeu montre
l'écran `TAdVmuSpace` (vt8C273464, blocs manquants) puis revient au titre ou à l'écran d'avant (8C0E9A48). Rien
n'est écrit. On peut libérer de la place depuis le gestionnaire de la console. En ligne, 8C11523C déconnecte toujours si
la VMU disparaît plus de 90 images.

**Cartes de guilde.** `PSO______2GC` reste commun aux deux jeux : même format, mêmes réglages. Aucun changement.

## 3. Ce qui part en ligne

| Commande | Contenu | Banque ? |
|---|---|---|
| 61 / 98 (`C_CharacterData_DCv2_61_98`, 0x4F0) | partie 1 (0x41C : objets et stats), records 0xBC, Choice Search 0x18 | **non** |
| 95 (demande du serveur), 8C018FF4 | même paquet | non |
| 96 (`C_CharSaveInfo`), 8C019164 | date de création + compteur de sauvegardes | non |
| 6x7C, 6x07 | records du défi, chat symbole | non |

Faits newserv (branche `feature/dc-v25`) :

- La banque de la Ver.2 ne part jamais : les sous-commandes de banque 6xBB et 6xBD ne sont servies que pour BB (table
  des sous-commandes, versions DC à `NONE`). Une banque de 200 places ne change **rien** pour newserv.
- `on_96` ne lit pas le contenu : il répond seulement « sauvegarde permise ». Deux fichiers du même personnage
  (ancien et nouveau) avec des compteurs différents ne gênent pas.
- Sauvegarde côté serveur des DC v2 (`auto_save_supported_for_version`) : objets et stats reçus par 61/98, pas de banque.
- Matériaux : pour un client DC v2, newserv ne compte que PV et PT ; il ne borne rien. Il lit 030B06 comme précision
  et 030B07 comme chance (`Items.cc`).
- Compteur de victimes : newserv le lit dans `data1[10..11]` (bit 0x80), quelle que soit la version.
- Classes : la table de niveaux V2 de newserv a 9 classes (`LevelTable.cc`) ; une classe 9 à 11 n'y est pas prévue.

Avec un joueur Ver.2 d'origine : la banque et les compteurs (dans l'extension) ne voyagent pas. Rien à craindre.

## 4. Les quatre buts

Échelle : P = quelques mots, M = une phase, G = plusieurs phases.

### 4.1 Banque à 200 places — M (après le socle)

GC : 200 places (802102AC : nombre < 200), meseta ≤ 999 999 (802102DC). DC : 60 (8C15BE38).

- **Tableau en mémoire** : 8C4EB680 (60 × 0x18), suivi du nombre (8C4EBC20) et du meseta (8C4EBC24) dans le .bss. Il
  faut le déplacer dans l'extension (0x12C8 octets) : **36 mots littéraux** (14 + 12 + 10), tous dans
  `TCheckRoomSequence` (8C15B5E4..8C15C9A8) et la liste de retrait (8C1A7034..8C1A73E0).
- **Bornes 60** : une douzaine de `< 0x3C` et un `0x3B` dans l'unité de la banque (vider, retrait, dépôt, pile,
  capacité, tasser, `bank_take_item_by_code` de la commande de quête DE) ; la liste de retrait crée une liste de **60
  lignes** (`TWindowMenuIconLine_create_list(…, 0x3C)`) et la parcourt deux fois.
- **Copies 0x5A0** : 4 dans l'unité (chargement, sauvegarde, ouverture et fermeture du comptoir) ; effacements dans
  8C17F34C et trois images temporaires de `TAdVmuSaveCheck` (sauvegarde coupée : objets et banque vidés). Ces
  chemins doivent aussi vider ou garder l'extension.
- **Rangement** : places 1 à 60 dans l'image (+0x24C, nombre ≤ 60 en +0x244), 61 à 200 dans l'extension, nombre total
  dans l'extension. `char_file_upgrade_bank` (Ver.1) reste à 60.
- Mémoire : 0x12C8 d'extension pour le tableau ; la liste de 200 lignes est à mesurer (coût par ligne inconnu).
- Risques : liste longue (défilement, mémoire), compte faux connu de `bank_take_item_by_code` (doc 271), tests
  BANQUE-1 à 4 à adapter.
- Compatibilité : rien en ligne ; tri et pile de 10 inchangés.

### 4.2 Limites de matériaux — M ; matériau n° 6 — M à G, déconseillé

GC (faits) : limite 250 pour les classes 0, 3, 6, 10, 11 (humains), 150 pour 1, 2, 4, 5, 7, 8, 9 (newmans et
androïdes) (803368C4). Elle porte sur la **somme de cinq compteurs** : puissance, esprit, esquive, défense, chance
(8033678C et 80336814 ; somme 80336860). PV et PT à part. Le GC range ces compteurs dans l'octet libre +3 des objets
8 à 12 de la fiche (newserv, `PlayerInventory.hh`). La Ver.2 se sert déjà de cet octet pour les objets 0 à 7
(drapeaux et date, 8C02CA48).

DC : seuls PV et PT sont comptés (+1 et +2 de la fiche ; TObjPlayer +0x19C, 8C04AB94). Le matériau s'applique dans
8C258BB0 `TItemObjStatusUp_create`.

À faire : compteurs dans l'extension (6 octets) ; copie en mémoire pour le joueur local ; contrôle avant l'usage
(table par classe comme 803368C4) ; message de refus. **Conversion** : les personnages actuels n'ont pas de compteurs
(décision D2).

**Matériau n° 6.** GC : 030B06 = chance, pas de précision. DC : 030B06 = précision, 030B07 = chance. Les tables de
butin GC sont déjà traduites par nom (doc 320) : chance tombe en 030B07, la classe d'outil 22 (précision) n'existe
que sur DC. Changer le code demanderait : ItemPMT, textes, effet de 8C258BB0, conversion des objets en sac et en
banque, et une règle à part dans newserv (qui lit 06 = précision). La sauvegarde n'y aide pas. **Avis : garder les
codes DC** et compter précision avec les cinq autres (ou la laisser hors limite : décision D3).

### 4.3 HUcaseal, FOmar, RAmarl — G, pour mémoire

La fiche range la classe dans un octet (+0x3A1) : le format ne bloque pas. Le jeu ramène toute classe ≥ 9 à 0
(8C02C30C `char_class_sanitize`) et ses tables ont 9 lignes (stats, niveaux, objets de départ 8C2EF440, apparences
8C3017F0…). Modèles, sons, création de personnage, réseau (newserv V2 : 9 classes). Le fichier à part a un avantage :
un personnage de classe 9 à 11 ne pourra jamais être ouvert par le jeu d'origine. Rien à réserver dans l'extension.

### 4.4 Armes à desceller — G ; c'est le format d'objet qui bloque

GC : le compteur de victimes est dans `data1[10..11]` de l'objet (bit 0x80), à la place du **troisième attribut** ;
déblocage à 23 000 pour l'arme 0x32 (8012D640) ; drapeaux 0x100 et 0x200 dans le mot +4 de l'entrée de sac. La
sauvegarde garde déjà ces 0x14 octets et ce mot : elle ne bloque pas. Ce qui bloque : le sens de ces octets en Ver.2
(attribut 3), l'affichage, le tekker, le contrôle des objets, et les joueurs Ver.2 d'origine. Hors ligne seulement, ou
entre disques V2.5 (newserv lit déjà ce compteur).

## 5. Découpage proposé

| Ordre | Phase | Qui | Contenu | Taille |
|---|---|---|---|---|
| 1 | 296 | Coordination | **socle** : nom `PSO_V25__SYS`, 20 blocs, bloc d'extension vide (marque, CRC), conversion depuis `PSO______SYS`, option de construction (activée par défaut), règles FICHE et SAUVE rendues paramétriques (nom, blocs), nouvelles règles CONV-1 à 3 | M |
| 2 | 297 | Objets | banque à 200 places dans l'extension ; BANQUE-1 à 4 étendues ; ligne dans TODO-essais | M |
| 3 | 298 | Objets | compteurs et limites de matériaux (250 / 150) ; estimation à la conversion selon D2 | M |
| 4 | — | Objets | matériau n° 6 : seulement si l'utilisateur le veut (D3) | M à G |
| 5 | — | Lieux | classes 9 à 11 : grand chantier, si un jour | G |
| 6 | — | Objets | armes à desceller : étude du format d'objet d'abord | G |

Le socle va à la coordination : il touche `TAdVmuSaveCheck`, commun aux deux sessions, et la suite d'invariants.
Docs proposés : 411 (socle), 412 (banque), 413 (matériaux). Essai en jeu nécessaire à chaque phase : la vraie VMU
(pilote, place, coupure) n'est pas couverte par le banc (doc 263 §5).

## 6. Décisions à demander

- **D1** — Nom et commentaires du nouveau fichier : `PSO_V25__SYS`, `PSOV2.5/MAIN` ? 20 blocs ou 21 ?
- **D2** — Compteurs de matériaux d'un personnage converti : 0 (tolérant) ou estimés d'après les stats (un
  personnage qui dépasse déjà la limite ne peut plus en prendre) ?
- **D3** — Matériau n° 6 : garder les codes DC (avis) ; précision comptée dans la limite ou non ?
- **D4** — Extension : CRC seul (avis : plus simple) ou même chiffrement que l'image ?
- **D5** — Conversion une seule fois (avis) : si l'on rejoue ensuite au jeu d'origine, l'ancien fichier évolue seul ;
  faut-il un moyen de reconvertir ?
- **D6** — Fichier de cartes `PSO______2GC` commun aux deux jeux (avis) ?

## 7. Limites de l'étude

- Rien n'a tourné : ni Flycast, ni banc. Les nombres de mots viennent des mots littéraux et de la décompilation.
- Non vérifiés : l'image passée à 8C17F434 ; le coût mémoire d'une liste de 200 lignes ; l'usage par la Ver.2 de
  l'octet +3 des objets 8 à 12 (on ne s'en sert pas dans cette proposition).
