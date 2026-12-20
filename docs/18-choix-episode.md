# 18 — Plan : choisir l'épisode 1 ou 2 dans la Ver.2

_2026-12-20. **Étape 1 faite : phase 190, [doc 310](dc/310-choix-episode.md)**, qui corrige ce plan là où ils diffèrent (zones prêtes, Ultimate,
variantes). Étapes 2 à 4 : à faire._

But : hors ligne, choisir « Episode 1 » ou « Episode 2 » avant la difficulté, comme sur GameCube. Le choix décide des zones
où mène le téléporteur principal. Aujourd'hui, les zones Ep2 ne s'ouvrent que par des quêtes.

- **[lu]** : lu dans le code ou les fichiers du disque. **[supposé]** : à vérifier pendant le travail.
- Adresses `8C…` : Ver.2 Dreamcast USA (`2OEF`). Adresses `80…` : GameCube EU (`GPOP8P`).

## 1. L'idée

Sur GameCube, un étage (0 à 0x11) devient une zone par une table, et chaque épisode a la sienne [lu : 80202E6C, 802071C8].
La Ver.2 a déjà cette table pour les quêtes et le défi. Il suffit de la remplir en jeu libre [lu] :

| Élément | Adresse | Rôle |
|---|---|---|
| `quest_floor_maps` | 8C4F2450 | 18 × {zone, variante 1, variante 2} |
| `quest_floor_maps_active` | 8C527F44 | 0 : étage = zone ; autre : la table sert |
| `floor_get_map_assignment` | 8C1A9F68 | rend {zone, variantes} d'un étage |
| `get_current_map_area` | 8C032B10 | zone courante |
| `scene_load_area_files` | 8C03096C | choisit le décor par la table |
| `area_dispatch_init` | 8C0E7984 | lance `area_table[zone].init` par la table |

Valeurs de `quest_floor_maps_active` : 0 normal, 1 défi, 2 quête Ep2 (phase 148). **Le plan ajoute 3 : jeu libre en Ep2.**

## 2. Table des étages de l'épisode 2

On garde les **numéros d'étage du GameCube** : zone GC = étage + 0x12. Les téléporteurs des fichiers GC visent alors déjà le
bon étage [supposé : à contrôler fichier par fichier].

Nos zones converties sont des variantes de la seule zone DC 0x12 (docs 255 à 289).

| Étage | Zone | Zone GC | Décor | Variante DC | État |
|---:|---|---:|---|---|---|
| 0x0 | Pioneer 2 (Labo plus tard) | 0x12 | ville de la Ver.2 | zone 0, var. 0 | prêt |
| 0x1, 0x2 | Temple α, β | 0x13, 0x14 | `map_ruins01/02` | à lire dans la phase 175 | en cours |
| 0x3, 0x4 | Vaisseau α, β | 0x15, 0x16 | `map_space01/02` | — | absent |
| 0x5 | Centre de contrôle | 0x17 | `map_jungle01_00` | 3 | prêt |
| 0x6 | Jungle Nord | 0x18 | `map_jungle02_00` | 2 | prêt |
| 0x7 | Jungle Est | 0x19 | `map_jungle03_00` | 4 | prêt |
| 0x8 | Montagne | 0x1A | `map_jungle04_00`, `_01` | 0, 1 | prêt ; `_02` non convertie |
| 0x9 | Côte | 0x1B | `map_jungle05_00` | 5 | prêt |
| 0xA, 0xB | Fonds marins haut, bas | 0x1C, 0x1D | `map_seabed01/02` | — | absent, trop gros tel quel (doc 11) |
| 0xC | Gal Gryphon | 0x1E | `map_boss05` | 6 | prêt |
| 0xD | Olga Flow | 0x1F | `map_boss06` | — | absent |
| 0xE | Barba Ray | 0x20 | `map_boss07` | 7 | prêt |
| 0xF, puis **0x10** | Gol Dragon | 0x21 | `map_boss08` | 8 | prêt |
| 0x10, 0x11 | Côte de nuit, Tour | 0x22, 0x23 | `map_jungle06/07` | — | hors plan (quêtes seulement) |

« Prêt » veut dire : jouable par une quête dans Flycast. Aucune zone n'a été essayée sur console.
Les variantes viennent de l'ordre des cartes dans `tools/dc/zone166.py` à `zone174.py`. Les relire avant de commencer.

**Deux numéros de variante à ne pas confondre.** `quest_floor_maps[étage][1]` choisit le décor (0 à 8 et plus).
`map_variations[étage]` choisit le fichier de placements [lu : 8C186734, 8C1868E8, 8C1870E0]. Ils peuvent différer.
Pour la Montagne, les deux doivent être tirés ensemble.

## 3. Étape 1 : jouer l'épisode 2 hors ligne depuis Pioneer 2

### Lot 1 — Brancher la table

Une variable `episode` dans l'extension (0 = Ep1, 1 = Ep2), et `episode_apply()`. Si `episode` vaut 0 : table identité, drapeau à 0 (sauf en défi). S'il vaut 1 :

1. remplit `quest_floor_maps` avec le tableau du §2 ;
2. tire `map_variations` dans les limites des placements Ep2 ;
3. met `quest_floor_maps_active` à 3.

Ordre actuel de `game_mode_offline_init` (8C0E7AB4) [lu] : `map_variations_reset`, `map_variations_randomize`,
`call_init_table(offline_game_init_table)`, création du joueur, `area_dispatch_init`.

La table `offline_game_init_table` (8C313BE8, 35 paires) impose le moment :

| Rang | Mot | Fonction | Ce qu'on en fait |
|---:|---|---|---|
| 0 | 8C313BE8 | `challenge_mode_area_init` 8C242D34 | remet le drapeau à 0 : **l'envelopper**, puis `episode_apply()` |
| 15 | 8C313C60 | `set_data_table_load` 8C09F2B8 | l'envelopper : charger la table de placements Ep2 (lot 2) |
| 19 | — | `map_sets_load_all_areas` 8C1864D0 | rien : lit ce qui précède |
| 20 | — | `set_events_init` 8C18704C | rien |
| 26 | 8C313CB8 | `quest_floor_handlers_reset` 8C1738E4 | n'efface que la valeur 2 : la valeur 3 survit |

Deux mots de données changés, aucun code du jeu modifié à ce stade.

**En ligne, rien ne change** : `online_game_init_table` et `online_floor_change_init_table` (8C31BD50) appellent les
fonctions d'origine, qui remettent le drapeau à 0 [lu].

**Essai du lot** : forcer `episode = 1` et démarrer à l'étage 8 par `offline_start_area` (8C30BC48). On doit voir la Montagne.

### Lot 2 — Les placements

Le jeu libre lit ses monstres et objets dans des fichiers nommés par `SetDataTableOff.rel` [lu], rangés par **étage** puis
variantes. `map_sets_load_all_areas` charge d'un coup les étages 0 à 0xF ; les étages 0x10 et 0x11 sont ignorés.

- Le `SetDataTableOff.rel` du GameCube range 36 zones : 0 à 0x11 (Ep1), puis 0x12 à 0x23 (Ep2) [lu]. Il donne les noms
  voulus : 3 jeux pour `map_jungle01`, `02`, `03` et `05` ; 6 pour `map_jungle04` ; 1 par boss.
- Écrire `SETDATAE2.REL` (nom libre) : 16 étages, étage 0 repris du DC, les zones absentes à {0, 0}.
  Taille limite : **0x1800 octets**, tampon alloué par 8C09F2B8. Le fichier GC entier (9 120 octets) n'y tient pas.
- Convertir les `.dat` et `.evt` hors ligne. Les outils savent déjà le faire pour les quêtes (`zone154.py`, `zone166.py`…).
  Il faut les sortir en fichiers séparés `…o.dat`, `…e.dat`, `.evt`.
- **Ultime** : même travail avec `SetDataTableOffUlti.rel`. Commencer par Normal, Difficile et Très difficile.
- **Sorties de zone** : dans nos quêtes, elles sont posées par le script. En jeu libre, ce sont les téléporteurs des fichiers GC.
  À convertir, ainsi que portes, interrupteurs et téléporteurs de boss.

| Limite du jeu | Place | Ep2 entier (doc 11 §5.1) |
|---|---:|---:|
| monstres placés | 1 448 | 1 065 |
| objets placés | 2 976 | 2 379 |
| un fichier de placements | 0x8000 octets | à mesurer |
| tas des événements (`set_event_heap_create`) | à lire | à mesurer |

Gol Dragon et Barba Ray n'ont pas de placements GC propres : reprendre ceux de leurs phases (docs 287 et 289).

### Lot 3 — Le téléporteur principal et les noms

- `TObjCityMainWarp_open_prompt` (8C1BE564) affiche jusqu'à 10 lignes selon les bits de `main_warp_unlocked`. Le bit n mène à
  l'étage n + 1 (`city_main_warp_area_nums` 8C2944D8 = 1 à 10) [lu]. **Cette table convient aussi à l'Ep2**, boss exclus.
- Les noms viennent de `language_text[0xB]` par `city_main_warp_text_ids` (8C2944B0) : noms de l'Ep1. Recompiler
  `open_prompt` avec une liste de noms Ep2.
- `main_warp_unlock_from_story_flags` (8C1BE398) : en Ep2, poser les bits des zones présentes. À l'étape 1, toutes les zones
  prêtes sont ouvertes (étages 5 à 9, plus le Temple). Les zones absentes ne sont jamais listées.
- `mainwarp_unlock` (8C1BE444) reçoit la **zone** après un changement d'étage. Zone 0x12 : le bit posé est hors liste, sans
  effet. En Ep2, lui passer l'étage, **sans** le drapeau 0x30 que la valeur 8 pose aujourd'hui (entrée des Ruines).
- `get_area_name_text` (8C04C9D4) : 18 noms seulement. `TObjAreaWarp_open_prompt` lui donne un étage. À détourner pour
  rendre le nom Ep2. Vérifier ce que lui donne `TWindowSubAreaMapDisp_ctor`.
- **Zones absentes** : un téléporteur vers l'étage 3, 4, 0xA, 0xB ou 0xD doit rester fermé. Garde-fou dans
  `TObjAreaWarp_do_warp` (8C0895A4) : destination absente → retour à Pioneer 2.

### Lot 4 — L'écran « Episode Select »

Suite actuelle [lu] : `TAdNetModeSelect` → `TAdDifficultySelect` (écran 5) → partie. `frontend_screen_create_requested`
(8C1CC4D4) connaît les écrans 0 à 23.

- Ajouter l'**écran 24**. Le mot 8C1CC2E8 pointe sur 8C1CC4D4 : le remplacer par une enveloppe qui crée notre écran si
  `frontend_next_screen` (8C334B78) vaut 24, et appelle l'original sinon.
- Entrée : le mot 8C0EC228 (dans `TAdNetModeSelect_run_task`) envoie à la difficulté. Le pointer vers « aller à 24 ».
- Retour par B depuis la difficulté : le mot 8C0ED544 pointe sur le choix du mode. Le pointer vers « aller à 24 ».
- Sortie : A → écran 5 ; B → écran 4.
- **Ne pas mettre le choix dans l'écran de difficulté** : il se ferme tout seul si le personnage n'a que Normal [lu : 8C0EC750].
- Modèle : `TAdDifficultySelect` (ctor 8C0EC750, entrées 8C0ECD6C, rendu 8C0ECEF8, sortie 8C0ED4F8). Ses libellés sont des
  **images** : soit deux libellés neufs dans la texture, soit un `TWindowMenu` en texte. Le menu texte est plus simple : commencer par lui.
- Textes du GC : « Episode Select », « Please select episode. ».
- Le dernier choix n'est pas sauvegardé : le curseur part sur Episode 1. **Le format de sauvegarde ne change pas.**
- `connect157` modifie la suite des écrans côté multijoueur : construire une image avec les deux et vérifier.

### Lot 5 — Quêtes, mort, retour au titre

| Moment | Ce qui se passe [lu] | À faire |
|---|---|---|
| début de quête | `game_mode_offline_start_quest` appelle `quest_floor_handlers_reset` | en valeur 3 : table identité et drapeau 0, pour que les quêtes Ep1 retrouvent leurs étages |
| quête Ep2 | F80D remplit la table, le drapeau passe à 2 s'il était nul | rien, si la ligne du dessus est faite |
| fin de quête | `offline_quest_restart_area` (8C0E8318) retire les variantes puis recharge les placements | pointer le mot 8C0E846C vers « `map_variations_randomize` puis `episode_apply()` » |
| mort, retour en ville | étage 0 | vérifier seulement |
| retour au titre | `title_screen_load_assets` (8C03F490) remet le drapeau à 0 | remettre `episode` à 0 |

**Piège.** Une quête peut prendre les placements d'un étage dans la table du jeu libre (types 1 à 3 de
`quest_floor_designation`, `quest_dat_load_floor_sets` 8C1501D4). La table Ep2 serait alors encore chargée : recharger celle
de l'Ep1 au début d'une quête Ep1, celle de l'Ep2 à la fin.

**Défaut probable dans les images actuelles, à corriger dans ce lot.** Après une quête Ep2 hors ligne, rien ne remet le
drapeau 2 à 0 : `quest_session_reset` et `offline_quest_restart_area` n'y touchent pas, seule la quête suivante ou le titre
le fait [lu ; pas essayé en jeu]. En jeu libre, les étages désignés par la quête mèneraient donc encore à l'Ep2 : l'étage 3
(Grottes 1) au Centre de contrôle, par exemple. Les autres étages prendraient le décor 0 avec les placements d'un autre.
Remède : `episode_apply()` remet aussi le drapeau à 0 et la table à l'identité quand `episode` vaut 0.

### Code à surveiller

- **Étage pris pour une zone.** Le code qui indexe une table de zones par `current_floor` était juste en Ep1. Inventaire :
  `analysis/zone-floor-index.csv` (doc 253).
- **`is_boss_area`** (8C032B3C) est déjà corrigé pour les variantes 6 à 8 (docs 281 à 289).
- **Code propre à une quête.** Le code des phases 152 à 175 peut tester un étage fixe : Gal Gryphon à l'étage 6, Barba Ray à 5,
  Gol Dragon à 4. Ici ils sont à 0xC, 0xE et 0xF. Tester la **variante**, jamais l'étage.
- **Étage 0xF** : c'est aussi l'étage du salon : le personnage n'y attaque pas [vu, phase 190]. Le Gol Dragon est donc à 0x10 (doc 310, §2).
- **Scripts de quête.** Démo d'entrée, musique ou téléporteur de sortie des boss : certains viennent de la quête. À reprendre
  dans le code de l'arène.

### Ordre et fin de l'étape

1 → 2 → 3 → 4 → 5. Faire d'abord les lots 1 à 3 avec **une seule zone, la Montagne**, et l'épisode forcé. Puis ajouter les autres.

L'étape est finie quand, dans Flycast :

- un personnage neuf choisit Episode 2, va à la Montagne par le téléporteur, tue, ramasse, revient ;
- chaque zone prête se charge, et chaque boss se termine avec un retour en ville ;
- une quête Ep1 puis une quête Ep2 se jouent depuis l'Ep2, et le téléporteur est correct après ;
- retour au titre, puis Episode 1 : tout est comme avant ;
- la sauvegarde se relit sur le disque d'origine.

### Tests automatiques

- Épisode 1 choisi : `quest_floor_maps`, `map_variations`, placements et tirages identiques au jeu d'origine.
- En ligne : drapeau à 0 après le début de partie, même si l'Ep2 vient d'être joué.
- `episode_apply()` sous `qemu-sh4` : table conforme au §2, aucune destination absente.
- Table de placements : taille sous 0x1800, chaque fichier nommé présent sur le disque, sommes sous les limites du lot 2.
- Chaque téléporteur converti vise un étage présent ou gardé.
- `python3 tests/run.py --image …` : aucun autre changement que ceux déclarés.

## 4. Étapes suivantes (dans les grandes lignes)

**Étape 2 — Progression et butin.**
- Ouvrir les zones selon les boss vaincus, comme le GC. Conditions à relire côté GC.
- Choisir des drapeaux libres parmi les 1 024 par difficulté. Vérifier d'abord qu'aucune quête ni newserv ne les emploie.
- Butin : tables d'objets par épisode. Les monstres Ep2 empruntent aujourd'hui des lignes de l'Ep1. Objets : docs 16 et 17.
- `item_drop_resolve_area` (8C1642C4) ne connaît que les zones de la Ver.2.

**Étape 3 — Le Labo à l'étage 0.**
- Carte `map_labo00_00`, encore à convertir. En Ep2, `quest_floor_maps[0]` vise alors le Labo.
- `is_current_area_city` (8C02C1BC) teste la zone 0 : le Labo doit répondre oui. Relire tous les tests de zone 0.
- Quêtes du Labo : doc 15.

**Étape 4 — En ligne.**
- Les joueurs doivent avoir le même disque. Réserver ces parties à la V2.5 (doc 14, phase 181).
- `TProtocol_send_create_game` (8C02F374) envoie déjà un octet où la V3 met l'épisode. newserv y lit « ouvert aux V1 » pour la
  V2 : il faut un sens propre à la V2.5, sans casser l'actuel.
- Le serveur tire variantes et butin : lui donner les tables Ep2 par étage.
- Synchroniser les monstres et boss Ep2. C'est le plus gros travail : leurs docs notent qu'ils ne sont pas synchronisés.

## 5. Décisions à prendre au lancement

| Question | Proposition |
|---|---|
| Numéros d'étage | ceux du GameCube |
| Écran d'épisode | un écran à part, en menu texte d'abord |
| Zones ouvertes à l'étape 1 | toutes les zones prêtes, sans progression |
| Zones absentes | non listées, téléporteurs fermés |
| Progression | pas de nouveau drapeau avant l'étape 2 |

Avant de commencer : attendre la fin de la phase 175 (Temple), puis relire les variantes et les étages dans `tools/dc/`.
