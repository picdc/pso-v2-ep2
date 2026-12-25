# 388 — Caisses à contenu fixe de l'Ep2, butin tiré par newserv (phase 269)

_2026-12-22. Décision de l'utilisateur (2026-12-22) : donner au serveur les cartes de l'épisode 2 de notre image, comme
newserv le fait pour l'épisode 1 (décision 6 du doc 381). Spec : `specs/269-caisses-ep2-serveur/`. newserv local
`7c0524be` (branche `feature/dc-v25`, jamais poussée). Faits seulement sur newserv._

## 1. Étude

### 1.1 Comment newserv sert les cartes Ep1 au DC v2

| Étape | Lieu (newserv) | Fait |
|---|---|---|
| Fichiers | `system/maps/dc-v2/` (suivis dans le dépôt newserv) | `SetDataTableOn.rel`, `SetDataTableOnUlti.rel`, puis `map_*o.dat`, `map_*e.dat`, `map_*.evt` |
| Table | `DataIndex.cc` `load_set_data_tables` (1681), `Map.cc` `SetDataTable::load_table_t` (108) | REL : pied de 0x20 octets, racine à +0x10 ; [étage][variante 1][variante 2] → (objets, ennemis, carte) |
| Fichiers par variante | `DataIndex.cc` `load_maps` (1406), `load_map_file` (432) | `<objets>o.dat` : entrées de 0x44 octets (`MapFile::ObjectSetEntry`, `Map.hh`) |
| Variante | `Map.cc` `SetDataTableBase::generate_variations` (44) ; `Lobby.cc` `load_maps` (275) | **tirée par le serveur**, envoyée au jeu (commande 64, `SendCommands.cc` 2030…) |
| Index d'entité | `Map.cc` `MapState::MapState` (6538), `object_state_for_index` | index global : base de l'étage = somme des objets des étages d'avant |
| Caisse fixe | `ReceiveSubcommands.cc` `reconcile_drop_request_with_map` (2929) | types 0x0092, 0x0161, 0x0203 : fixe si `param1 <= 0` ; 0x038D si `param1 == 2` |
| Contenu | `ItemCreator.cc` `on_specialized_box_item_drop` (1551) | `param4` = classe, type ; `param5`, `param6` = reste ; `param3 == 0` : variances de la zone |

Le jeu DC fait pareil (decomp) : `drop_box_defined_item_6x5F` (8C195884) lit l'entrée de la caisse
(`find_object_set_by_index`, 8C09EC28), puis `item_data_from_set_entry` (8C1CA244) : `param4`, `param5`, `param6` ;
`param3 == 0` : `item_drop_common_variances_in_area`. « Au hasard » : `param1 > 0` (`TObjContainerBase`, 8C084208).

### 1.2 Les fichiers Ep2 de notre image

| Fichier de l'image | Rôle |
|---|---|
| `/PSO/EP2/SETDATAE2.REL` | table du jeu libre de l'épisode 2 (phase 190) : même format que `SetDataTableOn.rel` |
| `/PSO/SET/MAP_*_OFFO.DAT` | objets de chaque jeu de placements (format DAT de newserv), étages 1 à 16 |
| `/PSO/EP2/MAP_*N.REL` | salles de chaque carte : id, position, angles (blocs de 0x3C octets) |

Étages 1 à 16 : 32 jeux de placements, 22 cartes. Les positions des objets sont **relatives à la salle**. Le jeu les passe en
coordonnées monde à l'arrivée sur l'étage (`object_sets_to_world_coords`, 8C09DD58).

Quêtes Ep2 : `/PSO/EP2/LABO421_J.DAT` à `LABO438_J.DAT` (Labo) et `EVENT201_J.DAT` (q201, Côte de nuit), DAT de quête non
compressés. Hors ligne seulement : newserv ne propose pas de quête à une partie `V25_EP2_SOLO`. Une quête servie par newserv
a sa propre carte (chemin d'origine, doc 385). Rien n'est fait pour elles ici.

### 1.3 La variante en cours

Le serveur ne la connaît pas. En partie « Ver.2 Episode 2 », le jeu tire ses variantes lui-même (`floors_apply`,
`ext/zone190`), après avoir copié celles du serveur (doc 316, lot 2). Celles du serveur sont pour l'épisode 1.

Retrouver la caisse par son index seul ne marche pas : l'index est global, sa base dépend des variantes des étages d'avant.
Mesuré : 1 à 337 bases possibles selon l'étage ; sur 10 203 cas (caisse fixe × base), 7 574 donnent un contenu faux ou
incertain. Par l'étage et la salle seuls : 17 salles sur 23 mêlent caisses d'armes et d'armures.

La 6x60 du DC porte aussi la salle et la **position monde** de la caisse (`box_request_item_drop`, 8C163278). Par l'étage,
la salle et la position monde, chaque caisse fixe est unique parmi toutes les variantes de son étage : la plus proche d'une
autre variante, même salle, est à 7,3 unités. C'est la voie retenue. Elle ne touche pas au jeu.

Autre voie, non prise : le jeu suit les variantes du serveur (comme l'épisode 1) ; il faudrait changer `ext/zone190`.

### 1.4 Combien de caisses fixes

Jeu libre de l'épisode 2, toutes variantes : **138 caisses à contenu fixe** sur 302 caisses (32 jeux de placements).

| Étage | Caisses fixes par jeu |
|---|---|
| 1, 2 Temple | 13 à 14 (toutes) |
| 3, 4 Vaisseau | 0 (40 à 42 caisses, toutes au hasard) |
| 5 à 9 Jungles, Montagne, Côte | 2 à 8 (toutes) |
| 10, 11 Fonds marins ; 0xC à 0xE, 0x10 arènes | 0 caisse |

Contenu : 87 caisses d'armes (`param4` 0) et 51 d'armures (`param4` 0x01000000), `param3` 0 : le type est fixé, les
variances viennent de la zone. Ce sont les paramètres que nos outils écrivent (`zone152.convert_sets`, règle « box »).

Quêtes du Labo et q201 : 168 caisses fixes (dont 4 outils : `param4` 0x0303…, 0x0305…).

## 2. L'export (`tools/dc/newserv_export.py --maps`)

_Depuis la phase 359, l'export contient aussi les ennemis, les vagues et le Labo (doc [549](549-temple-libre-a-deux.md) §2)._

`--maps DOSSIER` écrit, tels quels : `setdatae2.rel`, les 32 `<objets>o.dat` et les 22 `<carte>n.rel` des étages 1 à 17
(l'étage 0, ville et Labo, n'a pas de butin), et `v25-ep2-maps.json` : source, taille, sha1 de chaque fichier ; par jeu,
étage, variante, entrées, caisses, caisses fixes. `v25-tables.json` cite le dossier. Mêmes refus que pour les tables
(doc 383) ; dans un dépôt tiers, aucun des noms ne doit être suivi.

Installation : dans `system/maps/dc-v25-ep2/` du dossier de lancement de newserv (`../scratch/p269/ns`), non suivi.

## 3. newserv (`7c0524be`)

| Lot | Fichier, fonction | Effet |
|---|---|---|
| Chargement | `DataIndex.cc` `load_v25_ep2_maps` (fin de `load_maps`), `parse_v25_ep2_rooms` ; `DataIndex.hh` `V25Ep2Box`, `v25_ep2_boxes` | `system/maps/dc-v25-ep2/` lu s'il existe ; chaque caisse gardée avec sa position monde (rotation Y de la salle, puis son décalage). Journal : « Loaded Episode 2 maps … 64 files, 302 boxes (138 with fixed contents) » |
| Table | `Map.hh` `SetDataTable::all_entries` | accès aux entrées lues |
| Salle | `ReceiveSubcommands.cc` `normalize_drop_request` | la salle de la 6x60 est gardée |
| Recherche | `reconcile_v25_ep2_drop_request` | caisse la plus proche à moins de 2 unités, même étage, même salle, toutes variantes ; `ignore_def` par la règle de newserv |
| Contenu | `on_entity_drop_item_request` | caisse fixe : `on_specialized_box_item_drop` ; sinon le chemin de la 266 |
| Sans carte | idem | « No Episode 2 maps … gives a random item » ; caisse introuvable : « is not in the Episode 2 maps; random item » |

Ennemis, zone, « déjà tiré », index renvoyé : inchangés (phase 266).

## 4. Essais (`tests/jeu/caisses_ep2.py`, Flycast isolé, newserv local)

Image gc de master da90929 (`../scratch/p269/gdi`), écran :151, `unshare -rn`, console inventée. La demande reprend une
caisse lue dans `map_object_sets` du jeu après l'arrivée (positions monde du jeu) ; elle part par le chemin du jeu
(`send_to_leader_or_dispatch_offline`). Après chaque demande, les objets apparus au sol chez le client sont relus
(`floor_items_table0`, 8C4ECDC4).

| Cas | Serveur | Au sol chez le client |
|---|---|---|
| Temple Alpha, variante 9, caisse d'armes 0xA7 | « object 08F of floor 01 variation 9-0 … ignore_def=false » ; Stick | `000A01…` (arme) |
| idem, caisse d'armures 0xA5 | « specialized with 0 01000000 … » ; Soul Frame +1DEF +1EVP | `010104…` (armure) |
| Vaisseau Alpha, variante 14, six caisses ordinaires | « ignore_def=true » ; au hasard : Solid Shield, 37, 58, 62, 33 mesetas, rien | un objet par caisse, sauf la vide |
| Autre partie, Temple variante 10, caisses 0x77 et 0x7B | variation 10-0 ; Pole, Cross Armor (puis Brand, Soul Frame) | arme, armure |
| Témoin sans `dc-v25-ep2` (écran :152) | « not present » au démarrage ; « No Episode 2 maps … random item » | 40 et 47 mesetas |

Aucune erreur du serveur, client connecté. Commandes :

```
PSO_NEWSERV=../scratch/p269/ns python3 tests/jeu/caisses_ep2.py ../scratch/p269/gdi/disc.gdi/disc.gdi p269-caisses4 --ecran 151
PSO_NEWSERV=../scratch/p269/ns-sans-cartes python3 tests/jeu/caisses_ep2.py … p269-sans-cartes --ecran 152 --sans-cartes
```

Résultats : `../scratch/p160/flycast/parties/p269-*`. Un essai (`p269-caisses3`) a calé pendant le voyage vers le Vaisseau
(« plus de réponse », machine chargée) ; refait sans changement.

newserv : `ctest -j 3`, 17 sur 19, comme avant (mêmes 15 relectures en échec). Fichiers non suivis du dépôt newserv : sommes
inchangées.

## 5. Non vu

- Une vraie caisse cassée à l'arme : la demande est fabriquée depuis la mémoire du jeu (mêmes champs que
  `box_request_item_drop`).
- Les étages 2 et 5 à 9 en jeu : seuls le Temple Alpha (variantes 9 et 10) et le Vaisseau Alpha ont été essayés.
- Les quêtes du Labo et q201 en ligne (§1.2).
- Une caisse dont l'objet tombé serait loin de la caisse : la position de l'objet est celle de la demande.
