# 381 — Butin tiré par le serveur et objets portés en ligne : étude (phase 262)

_2026-12-22. Étude seule : ni code de jeu ni code serveur. Domaine : coordination (doc 21 §6). Suite du doc 22 §8._

Sources :
- newserv local, branche `feature/dc-v25` (commit `88e387b5`, jamais poussée), `../scratch/p181/newserv`. Faits seulement :
  fichiers, fonctions, lignes. Aucune ligne recopiée.
- Le jeu DC : decomp `tests/mwshc/units/areas_8C1630BC.cpp` (`enemy_request_item_drop` 8C1633A0, `box_request_item_drop` 8C163278).
- Deux images : ep `../scratch/p262/m614/gdi-ep` (master 5a62922), gc `../scratch/p262/z249/gdi-gc` (piste 3 `af78bcd8…`).
  Tables tirées de la piste 3 par `../scratch/p262s/outils/gdi_extract.py` (hors dépôt).
- Mesures : le binaire `../scratch/p181/build-newserv/newserv`, lancé dans `unshare -rn`, sur des copies de `system/`
  (`../scratch/p262s/run`, `run-v25`). Rien n'a été écrit dans le dépôt newserv.

## 1. Le butin en mode serveur

### 1.1 Ce que le jeu envoie

`enemy_request_item_drop` envoie la demande 6x60 au format long (0x18 octets, doc decomp 08 §1.2) :

| Octet | Champ | Valeur DC |
|---|---|---|
| +4 | étage | `current_floor` |
| +5 | `rt_index` | celui du monstre (+0x38C) ; 0x30 pour une caisse |
| +6 | index d'entité | rang dans `map_enemy_states` ou `map_object_states` |
| +8, +0xC | position x, z | |
| +0x10 | salle | |
| +0x12 | `ignore_def` (caisses) | |
| +0x14 | zone | `get_current_map_area()` : **0x12 pour tout étage de l'épisode 2** |

Les ennemis portés envoient les `rt_index` du GC (doc 320 §5). La zone de butin GC (1 à 10) n'est pas envoyée :
le jeu la calcule à part, d'après l'étage (doc 310 §3).

### 1.2 Ce que newserv en fait

| Étape | Lieu | Fait |
|---|---|---|
| Format | `ReceiveSubcommands.cc` 2859–2885 `normalize_drop_request` | 0x14, 0x18 et 6xA2 admis ; la zone +0x14 est lue |
| Carte | 2887–3014 `reconcile_drop_request_with_map` | type d'ennemi, zone et « déjà tiré » viennent de **la carte serveur** ; le `rt_index` du jeu ne sert qu'à avertir ; la zone du jeu est remplacée |
| Appel | 3016–3160 `on_entity_drop_item_request` | la carte est lue même en mode CLIENT ; en mode serveur, `ItemCreator::on_monster_item_drop(type, zone)` ou `on_box_item_drop(zone)` |
| Boss de fin | 3218–3283 (`on_set_quest_flag`) | drapeaux 0x35/0x37 à la zone 0x0E (Dark Falz), 0x57 à la zone 0x1F (Olga Flow) : une demande 6x60 fabriquée |
| Tables | `Lobby.cc` 195–235 `create_item_creator` | tables choisies par la version du chef de partie : `DataIndex.cc` 315–350 |
| Rares | `ItemCreator.cc` 117–124 | interdits en défi seulement ; ni quête, ni réseau |
| Zone → table | `ItemCreator.cc` 126–187 | zones 0x13 à 0x23 (Ep2) → rangs 0 à 9 ; `episode_for_area` : 0x12 à 0x23 = Ep2 |

Pour un DC v2, les tables par défaut sont `common-table-v1-v2.json` (Ep1 seulement : 160 tables, 4 modes × 40),
`rare-table-v2.json` et `item-parameter-table-dc-v2.json`. Ce sont celles de la Ver.2 d'origine : ni l'Enhancement Pack,
ni le GC, ni nos objets.

### 1.3 Les modes permis aujourd'hui

- Partie Ep1 d'un V2.5 : c'est une partie DC v2 comme une autre. Par défaut CLIENT, mais **`$dropmode shared|private|dup`
  est permis** (`AllowedDropModesV1V2Normal` = 0x1F, `DataIndex.cc` 637). Le serveur tire alors dans les tables de la
  Ver.2 d'origine : aucun objet porté, pas l'équilibrage GC. Pas de plantage.
- Partie `V25_EP2_SOLO` : CLIENT ou rien (`ReceiveCommands.cc` 5089–5099). Bien, car la carte serveur est celle de l'Ep1.

### 1.4 Ce qui manque pour l'épisode 2

1. **Pas de carte.** Sans carte Ep2, `reconcile_drop_request_with_map` échoue, ou trouve un ennemi Ep1 au même index
   (doc 22 §7). Il faut, pour `V25_EP2_SOLO` seulement :
   - le type depuis le `rt_index` du jeu : le premier `EnemyType` valide en Ep2 de même `rt_index` (`EnemyType.hh` 154–190).
     Les rangs d'un même `rt_index` ont les mêmes taux : le choix est sans effet ;
   - la zone depuis l'étage, par la table du doc 310 §1 (12 étages) : 1→0x13, 2→0x14, 3→0x15, 4→0x16, 5→0x17,
     6→0x18, 7→0x19, 8→0x1A, 9→0x1B, 0xC→0x1E, 0xE→0x20, 0x10→0x21. Vérifié sur les 12 étages : `table_index_for_area`
     rend alors la colonne « Butin » du doc 310, moins 1, donc la même table que notre jeu. La Côte de nuit de q201
     (étage 0x10 aussi, doc 364) est une quête : sa zone viendrait de la quête, pas de cette table ;
   - « déjà tiré » : un ensemble (étage, index) dans la partie ;
   - l'index d'entité renvoyé dans 6x5F : celui de la demande.
   Caisses à contenu fixe : la 6x60 du DC n'a pas les paramètres de la caisse. En mode serveur, elles donneraient un
   objet au hasard. Limite à accepter, ou rester en CLIENT.
2. **Pas de tables Ep2.** Notre `ITEMPT.AFS` a 80 entrées (40 Ep1, 40 Ep2, doc 320). newserv les lit
   (`AFSV2CommonItemSet`, `CommonItemSet.cc` 800–850 ; `RareItemSet(AFSArchive)`, `RareItemSet.cc` 229–243) mais **ne prend
   que les 40 premières, en Ep1**. Mesuré : `convert-common-item-set` sur notre AFS sort 40 tables par mode, aucune Ep2.
   Le lecteur de table (`CommonItemSet.cc` 677–713) va jusqu'à 0x64 `rt_index` : nos tables V2 étendues passent.
3. **Pas d'ItemPMT.** Voir §2.1.
4. **Le choix des tables.** `DataIndex::common_item_set` et `rare_item_set` choisissent par version. Une partie V2.5 n'a
   pas de marque (seul `V25_EP2_SOLO` en a une). Il faut une marque « V2.5 » sur toute partie créée par un client 0x2A,
   et un nom de jeu de tables pour elle.

### 1.5 L'équilibrage

- `--equilibrage gc` change les 40 entrées Ep1 de l'ItemPT et de l'ItemRT, et l'ItemPMT. Les 40 entrées Ep2 sont les
  mêmes en ep et en gc (mesuré : 40 sur 40, ItemPT et ItemRT).
- Le serveur ne sait pas si un client a une image ep ou gc : même sous-version 0x2A. **Un serveur = un jeu de tables.**
  On exporte celui de l'image servie (gc, la cible).

### 1.6 D'où viennent les tables

Des fichiers de l'image, tels quels : newserv sait lire leurs formats.

| Fichier de l'image | Nom proposé dans `system/tables/` | Lecteur newserv | Mesure |
|---|---|---|---|
| `PSO/ITEMPT.AFS` (80 entrées) | `ItemPT-dc-v25.afs` | `AFSV2CommonItemSet` | lu ; 40 entrées seulement |
| `PSO/ITEMCT.AFS` (défi) | `ItemCT-dc-v25.afs` | même (nom tiré de celui de l'ItemPT) | lu |
| `PSO/ITEMRT.AFS` (80 entrées) | `ItemRT-dc-v25.afs` | `RareItemSet(AFSArchive)` | lu ; 40 entrées seulement |
| `PSO/ITEMPMT.PRS` | `ItemPMT-dc-v25.prs` | `ItemParameterTable::from_binary(…, DC_V2)` | lu sans erreur, ep et gc |

`load_drop_tables` (`DataIndex.cc` 1759–1881) charge déjà tout fichier `ItemPT-*.afs` et `ItemRT-*.afs` sous son nom.
Pas de conversion : seulement une copie, avec un manifeste (sommes, option d'équilibrage, piste 3).

Ce sont des données du disque : jamais dans un dépôt. Ni dans pso-v2-ep2, ni dans newserv (fichiers locaux non suivis).

### 1.7 Le travail

**pso-v2-ep2** : `tools/dc/newserv_export.py` (environ 120 lignes) : lit la piste 3 d'un GDI construit, écrit les
quatre fichiers et `v25-tables.json` (sha1, `equilibrage.json`, piste 3) dans un dossier donné hors dépôt. Test : quatre
fichiers, 80 entrées, sommes égales à celles de l'ISO, refus d'un dossier dans un dépôt.

**newserv** (branche locale, environ 150 lignes en tout) :

| Lot | Où | Lignes |
|---|---|---|
| AFS de 80 entrées : 40 à 79 en Ep2 | `CommonItemSet.cc` 800–826, `RareItemSet.cc` 229–243 | ~20 |
| ItemPMT V2.5 à part (pas dans la table de traduction, voir §2.1) | `DataIndex.cc` 1888–1926, `DataIndex.hh` | ~20 |
| Marque « V2.5 » sur toute partie d'un client 0x2A ; tables V2.5 choisies | `Lobby.hh`, `ReceiveCommands.cc` ~5044, `DataIndex.cc` 315–350, `Lobby.cc` 195–235 | ~20 |
| Demande 6x60 sans carte en `V25_EP2_SOLO` : type, zone, « déjà tiré », index | `ReceiveSubcommands.cc` 3016–3160 | ~50 |
| Modes serveur permis en `V25_EP2_SOLO` (après les lots ci-dessus) | `ReceiveCommands.cc` 5094 | ~3 |
| Tolérance des objets portés (§2.3) | `Items.cc`, `ReceiveSubcommands.cc` | ~40 |

## 2. Objets portés en ligne

### 2.1 Ce que newserv connaît

| | Ver.2 de newserv | Notre image (ep ou gc) |
|---|---|---|
| Codes d'objets (ItemPMT décodée par newserv) | 570 | **804** |
| Groupes d'armes | 0 à 0x89 (« ???? ») | 0 à 0x8E (rang S 0x89 à 0x8D, « ???? » 0x8E) |
| Codes nouveaux | — | 234 : 68 armes, 75 boucliers, 6 unités, 9 mags (023A–0242), 76 outils (030D09–030D10, 030E25–030E68) |
| Combinaisons, cadeaux dans l'ItemPMT | 0 | 0 (les nôtres sont dans l'extension, `combi179`) |
| Niveaux max de technique | règle Ver.2 (15 hors force) | même table ; la règle GC est dans l'extension (doc 392) |

- Mettre notre ItemPMT à la place de celle de la Ver.2 ne marche pas : **newserv refuse de démarrer**. La table de
  traduction (`ItemTranslationTable.cc` 37–60) veut chaque code de chaque version ; il en manque 368.
- Nom d'un objet inconnu (`ItemNameIndex.cc` 100–190) : « !ID:… », sans exception.
- Rang S : pour newserv, `is_s_rank_weapon` ne vaut que pour 0x70–0x88 et 0xA5–0xA9 (`ItemData.cc` 701–711).
  0x89 à 0x8D n'en sont pas : simple nom « !ID ». Le décodage v2 (`ItemData.cc` 421–431) suit le jeu (doc 395).
- Toute exception d'une commande : **déconnexion** (`GameServer.cc` 141–149). Sauf en `V25_EP2_SOLO` : erreur notée et
  sous-commande relayée (`ReceiveSubcommands.cc` 5964–5985).

### 2.2 Les commandes, par gravité

« Partie V2.5 » = toute partie d'un V2.5, épisode 1 compris. Lu dans le code, **non essayé**.

| Gravité | Commande | Lieu | Objet porté | Effet (partie V2.5 Ep1) |
|---|---|---|---|---|
| 1 | 6x27 Grinder | `Items.cc` 40–50 : `get_weapon` sur l'arme équipée | toute arme nouvelle : 63 variantes dans les groupes de la Ver.2, rang S 0x8A–0x8D (0x89 passe, variante 0) | exception, **déconnexion** |
| 1 | 6x27 outil « Use » | `Items.cc` 229–285 : aucune branche, puis « no combinations apply » | AddSlot 030E2A, Easter Egg 030E2B, Jack-O'-Lantern 030E2C, Christmas Present 030E67, Moola 030E25, pièces 030E26, amplificateurs, Photon Booster, Iritista, Syncesta, Star Amplifier… | **déconnexion** |
| 1 | 6x28 nourrir un mag | `Items.cc` 317 (`get_mag`), appelé de 511–521 | les 9 mags portés | **déconnexion** |
| 1 | 6x5E achat en boutique | `ReceiveSubcommands.cc` 2196 : `price_for_item` | armes de la boutique (54 portées, doc 330), Iritista, Syncesta, Star Amplifier (doc 308) | objet ajouté, puis **déconnexion** |
| 2 | 6x27 disque de technique | `Items.cc` 28–36 | aucun ; mais en gc, HUnewearl et RAmarl vont jusqu'au niveau 20 (doc 392) | niveaux 16 à 20 : **déconnexion** |
| 2 | 6x5F (et notifications) | `ReceiveSubcommands.cc` 2209–2236, appelé en 2310 : `is_item_rare` | tout objet porté lâché | seulement si un joueur a mis `$itemnotifs` sur les rares : **déconnexion du chef** |
| 3 | 6x5E, prix | 2196 | outils de prix GC (disques 1000 → 5000) | mesetas du serveur faux ; découvert permis hors BB : sans exception |
| 3 | 6x27, 6x28 réussis | `Items.cc` | mag évolué, arme combinée | copie serveur de l'inventaire différente du jeu ; sans effet seul |
| 3 | mode serveur Ep1 | §1.3 | — | tables de la Ver.2 d'origine |
| 4 | 6x25, 6x26, 6x2A, 6x2B, 6x29, 6x59, 6x5A, 6x5D, 6x63 | `ReceiveSubcommands.cc` 2014–2135, 2323–2479 ; `PlayerInventory.hh` 186–206 | tous | aucun contrôle de table ; noms « !ID » ; piles d'outils bornées par classe (≥ 9 : 1), sans exception |
| — | échange D0–D2 | `ReceiveCommands.cc` 6099–6101 | — | V3 et BB seulement |
| — | banque 6xBD, tekker 6xB8, boutiques 6xB5 | `ReceiveSubcommands.cc` | — | BB seulement ; sur DC, le jeu les fait seul |

En `V25_EP2_SOLO`, les lignes 1 et 2 ne déconnectent pas : « Ignored error in subcommand ». Mais la copie serveur de
l'inventaire n'est pas mise à jour.

Corrections du doc 395 §En ligne : le Grinder ne touche pas que 0x8A–0x8D, mais toute arme ajoutée. Et ce n'est pas le
seul appel : objets « Use », mags, boutique.

### 2.3 Réponse proposée

Pour toute partie V2.5 (marque du §1.7), utiliser l'ItemPMT V2.5 dans les six appels de gravité 1 et 2, et ne plus
lever d'exception là où le serveur ne fait que suivre le jeu :
- Grinder : `get_weapon` de la table V2.5 (les 804 codes y sont) ;
- outil « Use » sans branche connue : noter et laisser le 6x29 qui suit supprimer l'objet ;
- technique : pas de borne par classe (le jeu applique la sienne, ep ou gc) ;
- mag : table V2.5 ;
- boutique, notifications : table V2.5.

Cela se fait **avant** le butin serveur : c'est un risque d'aujourd'hui, en partie Ep1 et en mode CLIENT.

## 3. Rares en quête en ligne

- Règle 16 (doc 371) : le jeu tire les rares en quête **hors ligne seulement** (`ext251_rare_in_quest`). En ligne, mode
  CLIENT, le jeu garde l'interdit de la Ver.2.
- En mode serveur, le jeu ne tire plus rien. newserv n'interdit les rares qu'en défi (`ItemCreator.cc` 117–124) : **les
  rares tomberaient en quête en ligne**, comme sur GC. Une quête peut nommer ses propres tables (`QuestMetadata`,
  `DataIndex.cc` 315–350).
- Donc oui, le mode serveur change la règle. Deux choix (décision de l'utilisateur) :
  - suivre le GC : rien à coder ;
  - garder la règle 16 : `are_rare_drops_allowed` refuse en quête pour une partie V2.5 (~5 lignes).

## 4. Découpage proposé

| Phase | Où | Contenu | Taille |
|---|---|---|---|
| 263 | newserv | Marque « V2.5 » ; ItemPMT V2.5 chargée à part ; tolérance du §2.3 (Grinder, « Use », mags, techniques, boutique, notifications). Tests de newserv | moyenne |
| 264 | pso-v2-ep2 | `tools/dc/newserv_export.py` + test ; doc d'installation locale | petite |
| 265 | newserv | AFS de 80 entrées (Ep2) ; tables V2.5 choisies pour les parties V2.5 ; modes serveur des parties V2.5 Ep1 sur ces tables | petite |
| 266 | newserv | 6x60 sans carte en `V25_EP2_SOLO` (type, zone, « déjà tiré ») ; modes serveur permis | moyenne |
| 267 | newserv | Règle 16 en mode serveur, selon la décision | petite |
| 268 | essais | Flycast isolé + newserv local : Grinder, « Use », mag, boutique, disque 16+ en Ep1 ; butin serveur Ep2 (zones, boss, caisse) | moyenne |
| 269 | réserve | Corrections des essais ; caisses à contenu fixe si on les veut | — |

Ordre : 263 d'abord (risque actuel), puis 264 et 265 (indépendants), 266, 267, 268. 263 et 268 suffisent si l'on garde
le butin du jeu.

## 5. Décisions pour l'utilisateur

1. **Pousser la branche `feature/dc-v25`** : jamais sans son accord. Rien de ce plan ne l'exige (serveur local).
2. Fichiers de l'image dans `system/tables/` du newserv local (non suivis) : d'accord ?
3. Un serveur, un équilibrage : gc (la cible). Une image ep sur ce serveur aurait le butin serveur gc.
4. Règle 16 en mode serveur : suivre le GC, ou garder l'interdit.
5. En attendant la phase 263 : interdire les modes serveur aux parties V2.5 (2 lignes), ou seulement le noter.
6. Caisses à contenu fixe de l'épisode 2 en mode serveur : objet au hasard, ou rester en CLIENT pour elles.

## 6. Non vérifié

- Aucune commande n'a été essayée contre un vrai client : tout le §2.2 est lu.
- Que nos objets « Use » envoient bien 6x27 (le chemin du jeu le fait pour les outils de la Ver.2).
- Les boss Ep2 : aucun ne pose 0x35, 0x37 ni 0x57 à notre connaissance (Olga Flow pose 0x56, doc 313) ; sinon le
  §1.2 « Boss de fin » fabriquerait une demande à tort.
- Les quêtes Ep2 du disque jouées en ligne : zone de butin par quête (newserv `floor_assignments`) non étudiée.

## 7. Suite (phases 263 à 268)

Docs 382 à 387. Le §2.2, gravités 1 et 2, est confirmé par un témoin (newserv d'avant 263 : cinq déconnexions) et
corrigé (aucune déconnexion après 263). Butin Ep2 tiré par newserv vu dans Flycast (doc 387).

Phase 269 (doc 388) : caisses à contenu fixe de l'Ep2 retrouvées par newserv dans nos cartes (décision 6 : contenu fixe).
