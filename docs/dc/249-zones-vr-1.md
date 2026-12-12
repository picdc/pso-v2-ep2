# 249 — Temple et Vaisseau en aventure (phase 144, étape Z1)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

Spec : `specs/143-zone-1/`. But : jouer le Vaisseau (zone 0x10, VERSUS1) et le Temple (zone 0x11,
VERSUS2, « PALACE » dans le jeu) hors combat, avec des ennemis de l'épisode I.
Résultat : une quête hors ligne générée à la construction, `tools/dc/zone144.py`, et un CDI de démonstration
hors dépôt. Essai Flycast et console : l'utilisateur (T006, §6).

Légende : **mesuré** = lu dans l'image, le disque ou le code ; **supposé** = déduit, non essayé en jeu.

## 1. Ce que le DC sait déjà (T001)

### 1.1 Étage et zone

- **Mesuré.** 8C032B10 `get_current_map_area` rend `quest_floor_maps[étage][0]` seulement si
  `quest_floor_maps_active` (8C527F44) vaut 1. Seul le mode défi le pose ; le titre (8C03F490) et le hall le
  remettent à 0. Hors défi, **zone = étage**.
- **Conséquence.** Une quête atteint le Vaisseau et le Temple en allant aux étages 0x10 et 0x11 eux-mêmes.

### 1.2 Cartes, placements, fichiers

- **Mesuré.** Variantes de carte : 0x10 → `map_vs01_00/01/02`, 0x11 → `map_vs02_00/01/02` (normal et ultime).
- **Mesuré.** Le disque n'a ni `o.dat` ni `e.dat` pour ces cartes. Seuls les objets directs
  `MAP_VS0x_0yD.DAT` existent (combat). Pas de porte.
- **Mesuré.** Hors quête, 8C186614 `map_load_all_object_set_files` et la boucle des ennemis ne lisent que les
  zones 0 à 15.
- **Mesuré.** En quête, 8C1501D4 `quest_dat_load_floor_sets` parcourt les étages **0 à 0x11**.
  Désignation 0 : blocs du `.dat` (type 1 objets 0x44, type 2 ennemis 0x48, type 3 événements).
  Désignation 1 ou 2 : fichiers de set standard de l'étage.
- **Mesuré.** 8C1503D4 `quest_map_designate` (qop C4, R[r] = étage, R[r+1] = mode, R[r+2] = variante) accepte
  un étage < 0x12. Les quêtes du disque l'appellent au label 0 (vu dans `QUEST01_E.BIN`).
- **Mesuré.** Aucune quête hors ligne du disque (QUEST01 à QUEST25) n'utilise les étages 0x10 ou 0x11 :
  leurs `.dat` couvrent les étages 0 à 12.

### 1.3 Ennemis et objets par zone

Tables de création relues dans `decomp/build/baserom.bin` :

| Zone | Ennemis (8C2FA228 / 8C2FA298) | Ressources chargées (8C2FA854 / 8C2FA8A4) |
|---|---|---|
| 0x10 | 0x40 Hildebear, 0x60 Grass Assassin, 0x63 Evil Shark, 0x82 Sinow Beat, 0xA0 Delsaber, 0xA4 Chaos Bringer | les mêmes six (avec CGrass) |
| 0x11 | les six + 0x41 Rappy, 0x42 Monest, 0x43 Savage Wolf, 0x44 Booma, 0x45 Rappy PNJ | les six seulement |

- **Mesuré.** En zone 0x11, Rappy, Monest, Wolf et Booma ont une entrée de création mais pas de ressources.
  **Supposé** : les créer planterait ou afficherait un modèle vide. La quête ne les utilise pas.
- **Mesuré.** Objets (8C2F73A0, 8C2F7630) : 0x0000 `TObjPlayerSet`, 0x0003 `TObjMapWarpForest`,
  0x0008 `EvtCollision`, 0x0161–0x0165 coffres, 0x01A0 porte VS2, murs et épaves VS. **Pas de 0x0002**
  (téléporteur de zone) : on ne peut pas poser de sortie visible dans ces zones.
- **Mesuré.** La ville (table de zone 0) a 0x0002 `TObjAreaWarpForest` et ses ressources
  (`obj_warp_load_assets`). Son constructeur prend la zone d'arrivée dans param4 ; la fenêtre affiche le nom
  de la zone. Aucun verrou.

### 1.4 Objets tombés, nom, musique

- **Mesuré.** 8C164104 `area_allows_item_drops` accepte les zones 0–14 et 16–17. En quête, 8C1642C4
  `item_drop_resolve_area` remplace la zone 0x10/0x11 par la zone de `TItemDropSub` (+0x20, 10 par défaut),
  posée par qop F86B `ba_set_box_drop_area`.
- **Mesuré.** Noms : table 8C290048, zone 0x10 → « SPACESHIP », 0x11 → « PALACE ».
- **Mesuré.** 8C256AA8 `area_versus1_init` et 8C256A18 `area_versus2_init` chargent sons, ressources,
  lumières, mais **aucune musique**.
- **Mesuré.** `quest_bgm_name_table` (8C336844), lue par `TQuestBgmCtrl_run_task` (qop ED puis EB n) :
  indices 1 à 12. L'indice 7 (mot 8C336860, « mambo ») et l'indice 12 (mot 8C336874, « chu_f ») ne sont
  utilisés par aucune quête du disque (désassemblage de tous les `QUEST*.BIN`). « duel1.adx » et
  « duel2.adx » sont en 8C347D48 et 8C347D52 ; les fichiers `DUEL1.ADX` et `DUEL2.ADX` sont sur le disque.

## 2. Zones VR de la GC (T002, faits seulement)

- **Mesuré.** Temple : `map_ruins01/02`. Vaisseau : `map_space01/02`. Placements dans `gsl_set_*`, format
  des entrées identique au DC (petit-boutiste, 0x44 et 0x48 octets).
- **Mesuré.** Ennemis (numéros de l'épisode I) : Temple 0x40, 0x41, 0x42, 0x60, 0x61, 0xA5, 0xA6 ;
  Vaisseau 0x43, 0x65, 0x80, 0x81, 0x85, 0xA0, 0xA1. Présents dans les tables DC 0x10/0x11 : 0x40, 0x60,
  0xA0 seulement (et 0x41/0x42/0x43 sans ressources).
- **Mesuré.** Objets GC : poses de joueur, 0x2 et 0x3 (téléporteurs), 0x8, coffres 0x161/0x162/0x167,
  portes 0x1A0, 0x1A7, 0x1A9–0x1AB, 0x229.
- **Mesuré.** Salles (`n.rel` GC, format gros-boutiste, pas 0x34) : `vs01_00`/`vs02_00` GC = DC.
  `ruins02_00` GC partage 46 salles sur 49 (même numéro, même position) avec `map_vs02_02` DC ;
  les 107 ennemis de `ruins02_00` tombent sur le sol DC. Les cartes `space01/02` ne partagent qu'une
  salle avec `map_vs01_*` : **le Vaisseau du DC n'est que l'arène de combat**.
- **Mesuré.** `map_vs02_02` DC est découpé en 30 morceaux de sol non jointifs. Sur la GC, les
  téléporteurs 0x3 (salles 3 et 80) relient ces morceaux.
- Choix : la quête n'utilise pas les placements GC. Le build ne dépend que du CDI DC.

## 3. Voie retenue (T003) : une quête hors ligne

`tools/dc/zone144.py build` lit le CDI et produit tout à la construction. Rien du disque n'est versionné.

### 3.1 Placements générés

- Sol : triangles de sol de `c.rel` (drapeau 1, normale y > 0, test de 8C011B94 `csn_under_test_cell_polys`).
  Salles : `n.rel` (bloc 0x3C : id, x, y, z, rotations). Les entrées sont relatives à la salle
  (`set_entry_to_world_coords`).
- Morceaux de sol : triangles joints par des sommets à moins de 3 unités. Seul le morceau de la salle de
  départ sert.
- Une salle sert si son centre et au moins deux points d'essai sont sur un sol plat (±3) du morceau.
- Vaisseau (`map_vs01_00`, variante 0) : 1 morceau, 22 salles retenues sur 42. Départ salle 10, fin salle 120.
- Temple (`map_vs02_02`, variante 2) : le plus grand morceau, 11 salles sur 49. Départ salle 80, fin salle 110.
- 10 salles par étage, 3 ennemis par salle, **vague 0** (créés avec l'étage, 8C09E20C
  `floor_create_enemy_sets`). Un Chaos Bringer dans la salle de fin. 30 ennemis par étage.
- 8 `TObjPlayerSet` dans la salle de départ (joueurs 0 à 3, sortes 0 et 1, voir 8C01E888
  `player_find_spawn_set`).
- Étage 0 : objets de `map_city00_00o.dat` sans le 0x44 (comme toutes les quêtes du disque), plus un 0x0002
  vers l'étage 0x10, salle 10 en (97, 0, −220), à 57 unités du téléporteur principal (132, 1, −265). PNJ de
  `map_city00_00e.dat`.

### 3.2 Script

Assembleur et désassembleur dans l'outil. Formats d'argument relus dans la table 8C3235C8 ; l'outil
refuse un opcode dont le décodeur ou le gestionnaire diffère.

| Label | Rôle |
|---|---|
| 0 | `map_designate` étages 0 (variante 0), 0x10 (variante 0), 0x11 (variante 2) ; `set_floor_handler` 0x10 → 10, 0x11 → 11 ; `set_qt_success` 30 |
| 10 | Vaisseau : musique 7, zone d'objets 8, sphère `at_coords_call` (rayon 40) au centre de la salle de fin → 20 |
| 11 | Temple : musique 12, zone d'objets 10, sphère → 21 |
| 20 | `go_floor` 0x11 |
| 21 | R255 = 1 (réussite), `go_floor` 0 |
| 30 | au guichet : message, 1 000 mésètes |

### 3.3 Menu hors ligne

- **Mesuré.** `QtOffTitleList_<l>.rel` : 25 entrées de 0x1D8 octets (+0 titre, +0x20 résumé, +0xA0 texte,
  +0x1C0 nom de fichier, +0x1D0/+0x1D2 drapeaux requis/propre, +0x1D4 drapeaux). +0x1D2 = −1 : entrée
  toujours affichée (`THunterGuildSeqOffline`).
- **Mesuré.** L'entrée `quest15` n'a aucun fichier sur le disque et ses drapeaux (0x80, 0x81) ne sont jamais
  posés par 8C22F250 `offline_quest_apply_unlock_rules` : elle n'apparaît jamais.
- La quête prend cette entrée **en place** (même taille) dans les 5 langues : rang 14, nom `zone144`,
  drapeaux −1/−1. Fichiers ajoutés : `PSO/QUEST/ZONE144_<J,E,G,F,S>.BIN` et `PSO/ZONE144_J.DAT`.

### 3.4 Patchs

- Aucun patch de code. Pas d'extension (`tools/dc/extension.py` inutile ici).
- Musique (option, `--no-music` pour l'enlever) : deux mots de données dans `DP_ADDRESS.JPN`, même taille :
  8C336860 → 8C347D48 (« duel1.adx »), 8C336874 → 8C347D52 (« duel2.adx »). L'outil vérifie l'ancienne
  valeur et la chaîne visée.
- `tools/dc/cdi_iso.py` gagne `--add` (compatible) : enregistrement en fin de répertoire, dans l'octet libre
  de ses secteurs (le nom doit se ranger en dernier), données dans la marge de la piste.
  La démonstration `ext/demo142` se lie toujours : même sha1 `698825e8…`.

## 4. CDI de démonstration (T004)

- Entrée : `~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi` (lu seulement).
- Sortie : `pso/scratch/p144/PSOV2_EP_zone144.cdi`, sha1 `61f58180609bb0402e396b7eaa388ec611a0f8d8`
  (fichier `.sha1` à côté). Construction déterministe (deux builds, même sha1).
- Commande :
  `python3 -I tools/dc/zone144.py build --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi --out ../scratch/p144/PSOV2_EP_zone144.cdi`
- Disque : 6 fichiers modifiés en place (`DP_ADDRESS.JPN`, 5 `QTOFFTITLELIST`), 6 ajoutés (secteurs
  358863..358872 de la marge), 2 129 secteurs réécrits, EDC/ECC justes.

## 5. Contrôles sans émulateur

`python3 -I tools/dc/zone144.py check --cdi OUT.cdi --base IN.cdi` :
- script relu et désassemblé (55 instructions, tous les opcodes connus) ; les 5 `.bin` ne diffèrent que
  par l'octet de langue ;
- `.dat` relu : 6 blocs ; 76 entrées des étages 0x10/0x11 reposées sur le sol de la carte du CDI produit
  (0 hors sol) ;
- menu relu : `zone144` au rang 14, drapeaux −1/−1, dans les 5 langues ;
- musique relue : les deux mots pointent sur « duel » ;
- comparaison au CDI d'origine : 1 713 fichiers identiques, seuls les 6 prévus changent, 6 ajoutés.
- Relink A inchangé : `decomp/build/relink/dp_address.relink.bin` sha1 `cf11fa9e…`.

## 6. Procédure d'essai (utilisateur, T006)

1. Lancer `PSOV2_EP_zone144.cdi` (Flycast ou console). Mode hors ligne, un personnage niveau 20 au moins.
2. Guilde des chasseurs → quêtes : « Spaceship and Temple » (15ᵉ entrée). L'accepter.
3. Sortir vers la porte de téléportation (téléporteur principal). Un téléporteur de zone est à 57 unités
   de lui (35 en x, 45 en z, coordonnées de la salle). Il affiche « SPACESHIP ». Le prendre.
4. Vaisseau : musique de combat 1, 30 ennemis. La sortie est une sphère invisible au centre de la salle
   la plus éloignée (Chaos Bringer). Y entrer : passage au Temple.
5. Temple : musique de combat 2. Même principe. Y entrer : retour à Pioneer 2, quête réussie.
6. Guichet : message et 1 000 mésètes.
À noter : plantage au chargement, ennemi invisible, sol manquant, sortie inaccessible.
Variante sans musique : `--no-music`.

## 7. Risques (supposés)

- Le chemin du départ à la sortie : joint en triangles, pas essayé en jeu. Un mur peut couper un morceau.
- Sinow Beat (0x82) est posé au sol, pas au plafond comme dans la Mine.
- `TItemDropSub` est recréé à chaque entrée d'étage.
- Une sphère sans objet visible : à remplacer par un objet si l'essai le demande.
