# 645 — PNJ du guichet : équipement et techniques selon le niveau, douze PNJ (phase 499)

Spec : [`specs/499-pnj-equipement/spec.md`](../../specs/499-pnj-equipement/spec.md). Code : `ext/guichet406/guichet406.cpp`,
`tools/dc/guichet406.py`, `tools/dc/pnj492.py` (modèles des quêtes), `tools/dc/classes372.py` (`apparence`).
Tests : `tests/test_guichet499.py` ; banc : `tests/jeu/guichet499.py`.

## 1. Ce que fait le jeu

- 8C10C04C `npc_prepare_template` : apparence lue dans `npcplayerchar.dat`, cinq objets d'une des quatre tables de l'exécutable
  (par difficulté), niveau = base + 0 / 25 / 50, ou + 150 en Ultimate. Les stats suivent le niveau ; **l'équipement non** : de Hard à
  Ultimate, la même arme. Aucun contrôle d'exigence à la création (8C023E44).
- Techniques : le constructeur de `TNpcPlayer` (à la création, puis à chaque étage) lit `attack_tech_level` et `support_tech_level`
  dans `npc_ai_params_table` (8C317898, +0x20 et +0x21) et les pose sur le joueur (vtable +0x12C) : deux techniques de la famille
  (Foie/Gifoie, Barta/Gibarta, Zonde/Razonde), Resta et Anti.
- Mates : la règle 22 (phase 288, doc 400) fait déjà soigner les mates selon la difficulté, comme sur GC. Rien à faire.

## 2. Équipement selon le niveau

Au recrutement (`ext407_modele`, après `char_file_set_level`), pour chaque objet des cinq :

| Objet | Candidats | Portable si | Force |
|---|---|---|---|
| arme | `00 XX 00` à `00 XX 04` de la famille du PNJ | classe (8C163760), ATP, MST et ATA de ses stats au niveau | ATP max |
| armure | toutes les armures de l'ItemPMT (`01 01 YY`) | classe, niveau requis | DFP + EVP |
| bouclier | tous les boucliers (`01 02 YY`) | classe, niveau requis | DFP + EVP |

- Candidats rares exclus (8C1C8564 `item_is_rare`, 9 étoiles ou plus). Tout est lu dans l'ItemPMT chargé (8C4EB5A4) : celui de l'image,
  donc l'équilibrage GC en `--equilibrage gc`. Rien n'est recopié.
- Le plus fort gagne (à égalité : le cran le plus haut). Si l'objet de la table est rare et au moins aussi fort, il reste.
  Rien de portable : l'objet de la table reste.
- Stats : 8C025178 `class_stats_add_level_gains` (base de la classe + gains), les mêmes que le PNJ reçoit. Sans mag ni bonus d'objet.
- Mates, fluids : ceux de la table. La recharge en ville (doc 290) ne touche que les outils (type 3) : l'arme reste.
- La fiche du guichet montre l'arme choisie au niveau affiché.

### Familles

| PNJ | Classe | Arme de la table | Famille | Note |
|---|---|---|---|---|
| ASH | HUmar | Saber, Brand | 01 Saber | |
| SUE | HUnewearl | Nei's Claw (rare) | 03 Dagger | la griffe reste (ATP 400) |
| KIREEK | HUcast | Soul Eater (rare) | 02 Sword | l'épée la remplace quand elle est plus forte |
| BERNIE | RAmar | Flame Visit (rare) | 06 Handgun | le pistolet rare reste (ATP 450) |
| GILLIAM | RAcast | Inferno Bazooka (rare) | 09 Shot | le bazooka reste (ATP 410) |
| ELENOR | RAcaseal | Cannon, Launcher | 09 Shot | |
| ALICIA | FOmarl | Stick, Mace | 0A Cane | |
| MONTAGUE | FOnewm | C-Bringer's Rifle (rare) | 06 Handgun | les fusils (Rifle) sont réservés aux rôdeurs ; le fusil rare reste (ATP 689) |
| KAREN | FOnewearl | Mace | 0A Cane | |
| CASEAL | HUcaseal | Dagger (table de 46) | 04 Partisan | |
| MARL | RAmarl | Handgun (table de 58) | 07 Rifle | |
| FOMAR | FOmar | Mace (table de 42) | 0B Rod | |

Cane, Rod et Wand : le cran 04 a 9 étoiles dans l'ItemPMT de l'image, donc rare : exclu (quatre crans, comme demandé).

## 3. Techniques selon le niveau

Niveau de technique = niveau affiché du PNJ / 6 (forces, plafond 30) ou / 12 (chasseurs et rôdeurs, plafond 15), arrondi au-dessus,
au moins 1. Les plafonds sont ceux de la Ver.2 (8C02CBB0 `player_set_technique_level_cap`). Le même niveau pour l'attaque, Resta et
Anti. Exemples : niveau 20 → force 4, autre 2 ; 77 → 13 et 7 ; 200 → 30 et 15.

- Seulement pour les modèles qui ont des techniques (sans le bit 0x40) ; les androïdes et ASH n'en ont pas.
- Mise en œuvre : la recrue écrit ses niveaux dans `npc_ai_params_table[modèle]` (table en RAM), relus par le constructeur à chaque
  étage. Toute autre création du même modèle (PNJ de quête, `$npc` au clavier) remet ceux du modèle, gardés à la première lecture.
- Écart possible : avec `--equilibrage gc`, le jeu permet au joueur HUnewearl et RAmarl jusqu'à 20 (doc 392) ; ici, 15.

## 4. Douze PNJ

Avec les classes GC (doc 472 ; `--classes-gc`, présentes par défaut en `gc` avec la sauvegarde v25), trois modèles de plus.

| Classe | Modèle réécrit (d'origine) | Objets | Réglage d'IA | Section | Nom provisoire |
|---|---|---|---|---|---|
| HUcaseal (9) | 46 (HOUND, HUcast) | les siens | inchangé : sans technique, contact | 5 | CASEAL |
| RAmarl (11) | 55 (VIVIENNE, FOnewearl) | ceux de 58 KEN | Barta, 25 % de techniques (au lieu de 80), portée 120 | 2 | MARL |
| FOmar (10) | 57 (SHINTARO, FOnewm) | ceux de 42 KAREN | inchangé : Foie | 6 | FOMAR |

- Choix des numéros : modèles 0..63 (newserv refuse au-delà), employés par aucun script. Libres : 35, 40, 44, 46, 51, 55, 56, 57, 58, 62
  (`python3 -I tools/dc/pnj492.py modeles --gdi … --quetes …` : créations npc_crt…, et `npc_param`). La construction refuse
  l'image si une quête du disque construit ou une quête servie (`--quetes-servies`, sinon `pnj492.SERVIES_MODELES`) emploie 46, 55 ou 57.
- Apparence : celle par défaut de la classe au GC (`classes372.apparence`, la même que l'écran de création), nom, section ; ni apparence
  spéciale ni marque (+0x32, +0x33 à 0). Écrite dans `PSO/NPCPLAYERCHAR.DAT` de l'image (`zone154.PATCH_FILES`).
- Tables d'objets et réglages : mots posés par l'extension (valeurs attendues contrôlées).
- Noms : table `NOMS` de `tools/dc/guichet406.py`, ou `--guichet-noms A,B,C` (HUcaseal, RAmarl, FOmar ; ASCII, 12 caractères). Le menu
  les montre en minuscules (« Caseal »), comme les autres.
- Sans les classes GC : neuf PNJ, aucun modèle réécrit (`ext406_nombre` = 9).
- `$npc 46`, `$npc 55`, `$npc 57` au clavier donnent aussi ces PNJ (au niveau du modèle, avec les objets des tables).
- En ligne : newserv accepte `$npc N` pour N ≤ 63 sans autre contrôle (ChatCommands.cc) ; rien à changer dans newserv.

## 5. Coût

Extension : 507 904 octets sur 523 264, marge 15 360 (avant : 16 768 ; + 1 408).

## 6. Résultats

- Suite complète : 1 585 tests, 0 échec, 19 sautés. Tests lents concernés (guichet406, guichet499, pnj492, code_pnj, classes372) :
  70 tests, 0 échec, 1 sauté (newserv absent). `test_guichet499` compare, dans qemu, le choix du jeu à la référence Python
  (9 PNJ × Normal/Ultimate × niveaux 0, 40, 198), et les techniques recréées à l'étage puis rendues.
- Banc Flycast strict (`tests/jeu/guichet499.py`, image i10 = même track03 que i10-final) : 92 contrôles OK, 0 faute.
  Attendu calculé avec l'ItemPMT et les tables relus en mémoire.

Index en hexadécimal (`01 01 YY`, `01 02 YY`) ; « table » = objet rare de la table gardé, plus fort.

| PNJ | Normal, niveau 5 : arme / armure / bouclier | Ultimate, niveau 200 : arme / armure / bouclier | Tech. 200 |
|---|---|---|---|
| ASH | Saber 01 00 / 01 / 01 | Gladius 01 04 / 13 / 10 | — |
| SUE | Nei's Claw (table) / 01 / 01 | Nei's Claw (table) / 13 / 10 | 15 |
| KIREEK | Soul Eater (table) / table / 01 | Sword 02 04 (remplace Soul Eater) / 13 / 10 | — |
| BERNIE | Flame Visit (table) / 01 / 01 | Flame Visit (table) / 13 / 10 | 15 |
| GILLIAM | Inferno Bazooka (table) / 01 / 01 | Inferno Bazooka (table) / table / table | — |
| ELENOR | Shot 09 02 / table / table | Shot 09 04 / 13 / table | — |
| ALICIA | Cane 0A 00 / 00 / 00 | Cane 0A 03 / 11 / 0F | 30 |
| MONTAGUE | C-Bringer's Rifle (table) / table / table | C-Bringer's Rifle (table) / table / table | 30 |
| KAREN | Cane 0A 00 (MST trop faible pour mieux) / table / table | Cane 0A 03 / table / table | 30 |
| CASEAL | Partisan 04 02 / table / 01 | Partisan 04 04 / 13 / 10 | — |
| MARL | Rifle 07 00 / 01 / 01 | Rifle 07 04 / table / table | 15 |
| FOMAR | Rod 0B 02 / table / table | Rod 0B 03 / table / table | 30 |

- Combat court en Forêt 1 avec CASEAL, MARL, FOMAR au niveau 200 : 14 monstres vaincus ; équipement inchangé après le combat et après
  le retour en ville (recharge du doc 290).
- Mémoire, 1 joueur + 3 PNJ : tas le plus bas 1 578 432, 0 refus ; TA pire 0,327.
- Captures : menu des 12 (liste défilée jusqu'à « Fomar »), fiches, les trois nouveaux en ville et en forêt (`scratch/p499/photos`,
  copie partagée `499-pnj`).
- Banc : la table des étoiles de l'image dépasse 0x214 (objets GC, ext/items176) ; le premier passage lisait trop court et jugeait
  rare un bouclier GC. Corrigé dans le banc ; le jeu, lui, lit la vraie table.
- Image finale i10 (`zone249.py build`, options d'i9-final) : « contrôle : OK », 0 matériau mal aligné, extension marge 15 360,
  track03 `fbe37dfe56c5ad33085a7444ea68055871e6c4e1`.
