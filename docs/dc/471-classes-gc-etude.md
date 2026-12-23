# 471 — HUcaseal, FOmar, RAmarl (phase 371, étude)

_2026-12-23. Base : master 03ede09. Aucun code de jeu, rien n'a tourné._

Sources : décompilation et `decomp/dumps/pso-ram.bin` (DC) ; `PsoV3.dol`, `PlyLevelTbl.cpt` et fichiers `pl*` (GC) ; newserv local
`feature/dc-v25` (7c0524be), lu seulement. « Mesuré » : lu dans les octets. « Estimé » : calcul à confirmer. Brouillon : `../scratch/p371/`.

## 1. En bref

- **Faisable.** Le moteur raisonne surtout par drapeaux (type, race, sexe), et peu par numéro de classe. Équipement, mags,
  mouvements et facteurs PV/PT suivent donc sans travail.
- Le gros du travail : les tables à 9 lignes, les modèles et textures, l'écran de choix.
- **Piège** : au DC, les modèles 9 à 13 (`PLJ` à `PLN`) sont déjà les apparences spéciales. Les fichiers GC `plJ` à `plL` doivent changer de nom.
- **En ligne** : pas de déconnexion trouvée en jeu normal avec newserv. Il remplace lui-même la classe pour un DC. Il faut le
  modifier pour que deux V2.5 voient la vraie classe, et pour les modes bataille et défi.
- Extension : 30 à 45 Ko estimés, sur 93 056 libres. Tas : 5 Ko en partie, dans la solution simple.

## 2. Les trois classes (GC, mesuré)

| | HUcaseal | FOmar | RAmarl |
|---|---|---|---|
| Numéro | 9 | 10 | 11 |
| Drapeaux | 0x32 (chasseur, androïde, femme) | 0x85 (force, humain, homme) | 0x46 (ranger, humaine, femme) |
| Base ATP, MST, EVP, PV, DFP, ATA, LCK (newserv) | 35, 0, 35, 22, 18, 35, 10 | 13, 53, 35, 20, 10, 15, 10 | 18, 20, 36, 16, 13, 40, 10 |
| Plafonds ATP, MST, EVP, PV, DFP, ATA (80447018) | 1291, 0, 877, 750, 525, 1500 | 999, 1340, 651, 716, 470, 1010 | 1140, 1031, 900, 719, 577, 1730 |
| Attaque min, max, ATA × 10 (80447408) | 5, 10, 680 | 1, 3, 620 | 1, 5, 680 |
| Taille min, max (804D3D4C) | 13,0 / 18,0 | 14,8 / 20,5 | 14,2 / 18,3 |
| Apparences | 25 peaux, 5 têtes | 18 costumes, 4 peaux, 5 visages, 10 coiffures | idem |

- Gains : `PlyLevelTbl.cpt` a 12 classes. La courbe d'EXP finit au même total que les autres. `ply243.py` le lit déjà, mais s'arrête à 9.
- La base est celle de HUcast, FOmarl et RAmar : trois lignes déjà au DC.
- Le DC n'a que 9 costumes ou 9 peaux par classe (table 8C301588).

## 3. Ce qui dépend du numéro de classe au DC

### 3.1 Bornes

| Fonction | Effet pour une classe ≥ 9 |
|---|---|
| 8C02C30C `char_class_sanitize` | rend 0. Lue par 6 mots littéraux : base, plafonds, stats du niveau 100, gains, EXP |
| 8C034E20 `visual_config_validate` | **réécrit la classe à 0** dans l'apparence, et les drapeaux avec. C'est ce que fait un DC d'origine |
| 8C0351C8 `get_default_visual_config` | borne 9, l'entrée 9 étant une ligne de plus |
| 8C096940 (choix de classe) | curseur 0 à 8 |

### 3.2 Tables à étendre

Elles sont suivies d'autres données : il faut les copier dans l'extension et changer les mots littéraux.

| Table | Adresse | Mots |
|---|---|---|
| Plafonds, stats du niveau 100, base, résistances, attaque | 8C2933C8, 8C29350C, 8C32F5A8, 8C2936D0, 8C2937F0 | 2, 1, 1, 1, 1 |
| Gains et EXP (pointeurs) | 8C32F5CC | 3 |
| Modèles (14 lignes de 0x2C) | 8C301588 | 11, plus les mots qui visent un champ (8C301598 à 8C3015A0) |
| Archives de textures et leurs noms | 8C30119C (et +4, +8, +0xC) | 3, plus les champs |
| Modèles du menu : `smp.rel`, `nj.bml` | 8C301164, 8C30D0EC | 1, à compter |
| Petits modèles de proportion : nombre et base | 8C320138, 8C320170 | à compter |
| Drapeaux et tailles | 8C2F7A88, 8C2F7AAC | 1, 1 |
| Costumes ouverts, apparence par défaut | 8C2F7AF4, 8C3017F0 | 1, 2 |
| Objets de départ | 8C2EF440 | 2 |
| Cheveux et parties mobiles (22 entrées ; 36 au GC, dont 14 pour les trois classes) | 8C30A074 | 2 |
| Hexagone des qualités, hauteur de caméra | 8C292D14, 8C30C710 | à compter |

Sons : le bruit de pas dépend de la classe (8C1A79EC, corrigé en phase 372). Rien trouvé pour les voix. À confirmer à l'oreille.

### 3.3 Noms

- Le nom vient de `language_text[6][classe]`. L'entrée 9 vaut « ????????? ». **L'entrée 10 tombe dans les descriptions de
  techniques** (« A fire technique… »). Pas de plantage, mais un texte faux.
- Trois fenêtres le lisent : état (`TWindowSubStatusDisp`), carte de guilde (`TWindowComCard`), choix de la fiche (`TAdVMPlayer`).
  Il faut y passer par une fonction à nous. La confirmation de création a sa propre table (8C30CA98).
- Descriptions de l'écran de choix : `language_text[0xB][0x2B + 4 × classe]`, même problème. Trois fois quatre lignes, cinq langues.

## 4. Création du personnage

- L'écran est en 2D (`TObjCMSprCharSelBG`, prouvé) : 9 bandeaux, 65 pixels chacun, images dans `CCCONSOLE.PVM` (14 textures).
- Le type est calculé par `classe / 3`. Il faut une table d'ordre. **Le GC en a une** (80464BD0) : 0, 1, 2, 9, 3, 11, 4, 5, 10, 6, 7, 8,
  soit quatre par type.
- Les images des trois classes doivent venir de `ccconsole_*.GVM` (20 textures, un fichier par langue). Présence probable, pas encore vue.
- 9 bandeaux restent visibles ; la liste défile sur 12. Mise en page inchangée.
- Les menus suivants (costume, visage, cheveux, proportions, nom) suivent la ligne de la table des modèles.
- Tampon de `smp.rel` : 278 528 octets. HUcaseal en fait 270 048 au GC : ça tient.

## 5. Modèles et textures

**Numéros.** Les apparences spéciales utilisent `9 + extra_model` (8C034C7C, et une copie en ligne dans 8C034D28). Je propose de les
laisser à 9–13 et de ranger les nouvelles classes en lignes 14 à 16. La conversion classe → ligne se fait dans 8C034C7C, et dans les
fonctions qui lisent la table directement (8C034D28, 8C034E20). Fichiers : `PLO*`, `PLP*`, `PLQ*`.

**Convertisseurs.** `nj.py`, `bml.py`, `afs.py`, `rel.py` et `gvm2pvm.py` existent. Contrôle possible : A, C, D, E, F et H ont un
`smp.rel` de même taille des deux côtés. Les index globaux des textures (GBIX) sont à refaire, à cause de `PLJ` à `PLN`.

**Mémoire des modèles.** Chaque joueur a une tranche fixe de 0x9500 octets (38 144), 4 en partie et 8 de plus au salon.
Tailles des fichiers, corps + tête + cheveux + chapeau :

| | Pire cas | |
|---|---|---|
| DC, le plus gros aujourd'hui (FOnewearl) | 37 856 | tient |
| HUcaseal | 33 088 | tient |
| RAmarl | 36 384 | tient |
| FOmar | **39 328** | **dépasse** avec les coiffures 0, 2, 3, 5 et 8 |

- Une réservation refusée rend 0 : la suite n'est pas étudiée. Il faut l'empêcher.
- Remède 1 : tranche à 0x9A00. Coût : **5 120 octets** en partie, 10 240 de plus au salon.
- Remède 2 : alléger le corps de FOmar de 1,2 Ko à la conversion. Coût nul. À essayer d'abord.

**Petits modèles** (proportions, chargés aussi en jeu) : 42 + 14 + 14 = 70 NJ. L'archive passe de 280 à 350 entrées.

**VRAM.** Textures du corps, mesurées sur une apparence : 21 à 24,5 Ko au DC. Au GC, 25 Ko pour chacune des trois ; moins en VQ. Même ordre.

**Tas.** Pire cas actuel : 195 584 octets (q216, Jungle Est). Avec le remède 1 : environ 190 000. Au-dessus de 150 Ko.

**TA.** Corps de 25 à 28 Ko, contre 21 à 25 Ko aujourd'hui : quelques pour cent d'un joueur. Pire vue à 0,90. À mesurer avec quatre FOmar.

**Disque.** GC : 2,9 + 2,3 + 3,1 = 8,4 Mo. Moins avec 9 costumes. Le GDI a 321 Mo libres (doc 252).

## 6. Équipement, techniques, mags

| Sujet | Constat | Travail |
|---|---|---|
| Armes, armures, unités, mags | 8C163760 `player_matches_equip_flags` compare type, race et sexe, jamais le numéro | aucun |
| Évolution du mag | niveau 10 : par type ; ensuite : par stats | aucun |
| Couleur du mag de départ | dépend du costume, par classe | à vérifier avec les objets de départ |
| PV, PT | par type ; androïde sans PT | aucun |
| Corps et mouvements | 8C02656C : HUcaseal et RAmarl « femme », FOmar « homme » | aucun ; à comparer dans Dolphin |
| Techniques, option `gc` | table à 12 classes déjà en place (`eq272`). RAmarl jusqu'à 20 | aucun |
| Techniques, option `ep` | 15 hors force, 30 pour les forces | RAmarl à 15 |
| Bonus et coûts (doc 445) | 12 classes déjà en place | aucun |
| Pièges (règle 2) | HUcaseal déjà prévue | aucun |
| Limite de matériaux | `ext296_limite` donne 250 aux classes 0, 3 et 6 seulement. GC : 250 aussi pour 10 et 11 | ajouter 10 et 11 |
| Plafonds (doc 461), gains (`ply243.py`) | 9 lignes | étendre à 12 |

En `ep`, il n'existe pas de valeurs Ver.2 pour ces classes. On prendrait celles du GC.

## 7. Sauvegarde

- La classe est un octet de la fiche (+0x3A1), avec les drapeaux en +0x3A4. **Le format 296 à 298 ne change pas.**
- `PSO_V25__SYS` (défaut) : le jeu d'origine ne voit pas ce fichier. Aucun risque.
- **`--sauvegarde v2`** : le jeu d'origine lirait la fiche, ramènerait la classe à HUmar (8C034E20) et bornerait les stats. À la
  sauvegarde suivante, le personnage serait perdu comme tel. **Proposition : ne pas offrir les trois classes avec cette option.**
- **Ancienne image V2.5** (avant ce lot) : même fichier, même perte. À écrire dans les notes de version.
- `PSO______2GC` (cartes de guilde) est commun aux deux jeux. Une carte de classe 10 ou 11 y montrerait un texte faux dans le jeu
  d'origine. Sans plantage attendu ; pas essayé.

## 8. Réseau

### 8.1 newserv aujourd'hui

`enforce_lobby_join_limits_for_version` s'applique à chaque joueur envoyé à un client (salon, partie, 6x70 refait par le serveur).
Pour un DC, il remplace : HUcaseal → RAcaseal, FOmar → HUmar, RAmarl → HUnewearl. Il refait les drapeaux et borne l'apparence.

| Cas | Effet |
|---|---|
| DC d'origine voyant une classe 9 à 11 | il reçoit la remplaçante : **pas de déconnexion attendue** |
| V2.5 voyant un autre V2.5 | **même remplacement** : la vraie classe n'apparaît pas |
| Montée de niveau 6x30 | stats recopiées, sans table : sans risque |
| Mode bataille ou défi, `$` de niveau | table de niveaux Ver.2 à 9 lignes lue par `.at(classe)` : **exception** ; déconnexion probable |
| Disque de technique | contrôle déjà levé pour un V2.5 |
| Carte de guilde 6x06 | relayée sans remplacement : texte faux chez un DC d'origine |

Le joueur garde sa vraie classe sur sa propre console : ses dégâts et son équipement sont calculés chez lui.

### 8.2 Autre serveur, ou paquet non traduit

Un DC d'origine passe par 8C034E20 dès la création du joueur : il afficherait un HUmar. Pas de plantage trouvé en lecture. Pas essayé.

### 8.3 À faire dans `feature/dc-v25` (local, jamais poussé)

1. Garder 9 à 11 quand le destinataire est un V2.5 (`is_dc_v25()`), avec les bornes d'apparence de notre disque.
   Ne pas confondre avec les lignes 9 à 13 de la table Ver.2, qui sont les apparences spéciales.
2. Table de niveaux à 12 classes pour un V2.5.
3. Remplacer la classe dans les cartes de guilde envoyées à un DC d'origine.
4. Essai à deux clients Flycast : V2.5 avec V2.5, puis V2.5 avec un DC d'origine.

Chaque joueur en ligne doit avoir la nouvelle image pour voir les classes : une V2.5 plus ancienne se présente au serveur de la même façon.
Il faut donc un moyen de les distinguer, ou accepter que l'ancienne montre un HUmar.

## 9. PNJ équipiers

- `npcplayerchar.dat` (64 modèles) : **aucun** n'est de classe 9 à 11, même au GC (mesuré). Rien à changer dans la phase 317.
- Un joueur des trois classes avec des équipiers : l'IA ne lit pas la classe du meneur dans ce que j'ai lu. À essayer.
- Quête q222 : MARVEL (HUcaseal) et CALUS (FOmar) sont remplacés aujourd'hui (doc 443). On pourrait leur rendre leur classe, mais
  cela change la quête. **Non proposé** : la condition est « quêtes identiques à l'octet ».

## 10. Coût en extension (estimé)

| Poste | Octets |
|---|---|
| Gains et EXP, 3 × 2 400 | 7 200 |
| Autres tables recopiées à 12 lignes | 3 000 |
| Noms des textures, 9 costumes (18 costumes : environ 23 000) | 11 000 |
| Listes de modèles, apparences, objets, cheveux | 4 000 |
| Partitions AFS : 3 archives et les petits modèles | 3 000 |
| Code : écran de choix, validation, noms | 6 000 à 10 000 |
| Textes, cinq langues | 2 500 |
| **Total** | **environ 37 000 à 41 000** ; fourchette prudente 30 à 45 Ko |

Marge après ce lot : 48 à 63 Ko. Avec 18 costumes, retirer encore 12 Ko.

## 11. Lots proposés

| Phase | Contenu | Fini quand |
|---|---|---|
| 372 | Tables à 12 lignes, bornes, règles à nous (plafonds, matériaux, gains). Modèle provisoire d'une classe existante | qemu : stats des 3 classes sur 200 niveaux égales au GC ; 9 anciennes classes inchangées |
| 373 | Modèles, textures, petits modèles, cheveux mobiles, place de FOmar | Flycast : les 3 classes en ville et en combat, contre Dolphin |
| 374 | Écran de choix, menus de création, noms et descriptions en cinq langues | personnage créé, sauvé, rechargé |
| 375 | newserv local, §8.3 | deux clients Flycast |
| 376 | Essais complets : tas, TA, quêtes, conversion, `--sauvegarde v2`, PNJ | doc et liste d'essais |

Une option de construction couperait le lot entier : sans elle, l'image reste identique à l'octet. Chaque phase se fusionne seule ;
l'écran de choix n'offre les classes qu'à la 374.

## 12. Ce qu'on ne pourra pas faire

- Montrer ces classes à un DC d'origine : ses fichiers ne les ont pas.
- Reprendre un tel personnage dans le jeu d'origine ou dans une ancienne V2.5.
- Garantir la bonne classe sur un serveur autre que le newserv modifié.
- Donner des stats « Ver.2 » d'origine : elles n'ont jamais existé.

## 13. Pas vérifié

- L'image exacte des bandeaux du GC ; le contenu des objets de départ GC.
- Que deviennent un modèle refusé par la tranche de 0x9500, et un DC d'origine recevant une classe 9 à 11 en vrai.
- Le mode défi : modèles de personnage par type au serveur, non lus côté jeu.
- Le nombre exact de mots à changer pour les champs des tables.

## 14. Décisions à demander à l'utilisateur

- **D1** — 9 costumes ou peaux, comme les autres classes du DC (avis), ou les 18 et 25 du GC pour ces trois classes seulement ?
- **D2** — Classes montrées aux DC d'origine : garder le choix de newserv, ou plus proche du type : HUcaseal → HUcast, FOmar → FOnewm,
  RAmarl → RAmar ? Avis : garder le type, pour que les autres joueurs comprennent le rôle.
- **D3** — Avec `--sauvegarde v2` : ne pas offrir les trois classes (avis) ?
- **D4** — En option `ep` : valeurs du GC pour ces trois classes (avis), ou classes réservées à `gc` ?
