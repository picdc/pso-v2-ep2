# 316a — Épisode 2 en ligne, seul avec des PNJ : étude (phase 196)

_2026-12-21. Étude seulement : rien n'est programmé ni essayé. Suite de `docs/22-ep2-en-ligne-pnj.md` (lots 1 et 2) et de
`docs/dc/310-choix-episode.md` (phase 190). Sources : preuves `decomp/tests/mwshc/units/` (`TLobby.cpp`, `TProtocol.cpp`,
`TWindowMakeTeam.cpp`, `game_mode_online.cpp`, `areas_8C0E792C.cpp`, `str_SetDataTableOnUlti_rel.cpp`, `TChallenge.cpp`,
`gap_8C1AA108.cpp`, `unit_8C1A9F28.cpp`, `unit_8C1BE36C.cpp`, `quest.cpp`), binaire relié `dp_address.relink.bin`.
Scripts de lecture : `../scratch/p196/etude/` (`tbl.py`, `find.py`, `users.py`, `dis.sh`)._

## 0. En bref

- En ligne, il n'y a **pas** d'équivalent du « début de partie » hors ligne. `online_game_init_table` tourne **une fois, à la
  connexion**, avant le salon. Le vrai début d'une partie est un **changement d'étage de type 2** (salon → ville).
- Ce changement recopie d'abord les variantes du serveur, **puis** appelle `online_floor_change_init_table`. Son rang 0 est
  `challenge_mode_area_init`, comme le rang 0 hors ligne. C'est là qu'on écrit nos étages Ep2.
- Presque tout ce que la phase 190 accroche est du code **commun** (placements 16-17, événements, butin, téléporteur, zones,
  sens du passage). Il marche en ligne dès que `quest_floor_maps_active` vaut 3.
- Le choix d'épisode : une **troisième ligne** dans le menu de version du comptoir (« Ver.2 Episode 2 »). L'écran 24 ne sert pas
  en ligne.
- **10 mots** à détourner (§7) : 6 pour la création (lot 1), 4 pour la partie (lot 2).

## 1. Création d'une partie en ligne

### 1.1 Suite des fenêtres

| Étape | Fonction | Ce qu'elle fait |
|---|---|---|
| Comptoir | 8C016B64 `lobby_open_counter_menu` → 8C015E18 `TLobby_counter_menu_handle_input` | ligne 0 → sous-menu des parties |
| Sous-menu | 8C016F3C `lobby_open_game_submenu` → 8C015EB4 | 0 : liste des parties (rejoindre) ; 1 : créer |
| Version | 8C0170C8 `lobby_open_version_menu` → 8C0163F8 `TLobby_version_menu_handle_input` (état 24) | 2 lignes, textes 0x24/0x6A et 0x24/0x6B, curseur sur 1 ; choix 0 ou 1 → `TWindowMakeTeam_create(choix)` 8C017204 |
| Création | 8C1E5594 `TWindowMakeTeam` (état 10) | nom, mot de passe, mode (Normal / Bataille / Défi, si genre 1), difficulté (Ultime si genre 1), « valider » |
| Envoi | 8C016340 `TLobby_make_team_handle_input` | `send_create_game(nom, mdp, diff, bataille, défi, w+0x24)` puis 8C016A60 `lobby_close_all_windows_await_join` |
| C1 | 8C02F374 `TProtocol::send_create_game` | voir 1.2 |

Le genre de `TWindowMakeTeam` (+0x24, nommé `ultimate` dans la preuve) vaut 0 ou 1 selon la ligne du menu de version. C'est
**lui** qui part dans l'octet `episode` de C1. D'après newserv (doc 22 §2), cet octet veut dire « V1 permis » en DC V2.

### 1.2 L'octet `episode` dans C1

`send_create_game(this r4, nom r5, mdp r6, diff r7, pile : bataille, défi, épisode)`. Paquet sur la pile, en-tête à sp+8
(0xC1, drapeau 3, taille 0x30).

| Corps | Pile | Champ | Écrit par |
|---:|---:|---|---|
| +0x00 | sp+12 | 8 octets nuls | 8C02F3CE, 8C02F3D0 |
| +0x08 | sp+20 | nom (16) | `strncpy` 8C02F3F6 |
| +0x18 | sp+36 | mot de passe (16) | `strncpy` 8C02F402 |
| +0x28 | sp+52 | difficulté (r7) | 8C02F3D2 |
| +0x29 | sp+53 | bataille (@(80,r15)) | 8C02F3DE |
| +0x2A | sp+54 | défi (@(84,r15)) | 8C02F3EA |
| **+0x2B** | sp+55 | **épisode** (@(88,r15)) | lu en **8C02F3F0** (`mov.l @r2,r0`), écrit en **8C02F3F8** (`mov.b r0,@r2`, délai du `jsr`) |

L'appelant pousse `w+0x24` (8C016394), puis défi, puis bataille, et appelle par le mot **8C0163EC** (= 8C02F374, lu seulement
par 8C0163AC).

### 1.3 Où mettre le choix

| Option | Verdict |
|---|---|
| Écran 24 de la phase 190 | **Non.** C'est un écran du frontal (`frontend_next_screen`, `TAdNetModeSelect`). Le salon n'utilise que des fenêtres `TWindowMenu`. |
| Ligne de plus dans `TWindowMakeTeam` | Non : automate à 12 états, lignes fixes (`create_info_window`) ; trop de code. |
| **Ligne 3 du menu de version** | **Oui.** Trois mots, aucun code du jeu à réécrire. Choix 2 → genre 1 (V2, Ultime permis) + drapeau Ep2. |

Comment :

1. **8C0171DC** (`TWindowMenu_create`, lu seulement par 8C017132, `r5 = 2`) : appel avec 3 lignes.
2. **8C0171F0** (`TWindowMenu_fit_size`, lu seulement par 8C017170) : ajouter la ligne « Ver.2 Episode 2 », valeur 2, puis ajuster.
3. **8C01657C** (`TWindowMenu_get_selected_value`, lu seulement par 8C01641E) : noter `choix = (v == 2)`, rendre 1 pour 2.
   Sans cela, la valeur 2 ferme les fenêtres sans rien créer (8C016536 : ni 0 ni 1 → rien) et le salon reste à l'état 24.
4. **8C0163EC** (`send_create_game`) : enveloppe. Si `choix` et ni bataille ni défi : `ext190_episode = 1` et octet = 2. Sinon
   `ext190_episode = 0` et octet d'origine. Remettre `choix` à 0.

Le texte d'aide (0x24/0x12) reste celui de la ligne V2 : la ligne 3 est vue comme la 1.

### 1.4 Rejoindre une partie (rien ne doit changer)

Liste (8C016FFC → C1 `send_game_list`) → 8C015F44 `TLobby_game_list_handle_input` → `send_action` (0x10, 8C02EA04, mot
8C016040) ou mot de passe (8C0165BC, mot 8C016674) → 8C016A60 `lobby_close_all_windows_await_join` → commande 64 du serveur.
Même chemin de début de partie que la création (§2).

Risque : une création Ep2 refusée par le serveur laisse `ext190_episode = 1`. Une partie rejointe ensuite serait prise pour
de l'Ep2. D'où deux mots de plus : **8C016044** et **8C016684** (appels de `lobby_close_all_windows_await_join` après un
`send_action`, lus seulement par 8C015FB2 et 8C016644) → remettre `ext190_episode` à 0. Le troisième appel (8C0163F0, après la
création) n'est pas touché.

## 2. Début de partie en ligne

### 2.1 `online_game_init_table` (8C31BC48, 33 paires, `r5 = 0x108`)

Appelée par 8C114FA4 `game_mode_online_init`, **à la connexion**, avant le salon. Libérée par 8C115588.

| Rang | Init | Libération | Rang | Init | Libération |
|---:|---|---|---:|---|---|
| 0 | 8C04C5CC text_system_init | 8C04C630 | 34 | 8C10353C rader_map_part_states_init | 8C10358C |
| 2 | 8C087468 small_font_init | 8C087478 | 36 | 8C09CE50 demo_record_buffer_init | 8C09CE98 |
| 4 | 8C051DEC keyboard_scene_load_stub | 8C051DF0 | 38 | 8C03D22C floor_set_flags_clear | 8C03D244 |
| 6 | 8C1BF100 window_roots_init_default | 8C1BF188 | 40 | 8C178868 freeze_effect_load_assets | 8C1788C4 |
| 8 | 8C0DCCB4 window_ctrl_system_init | 8C0DCCDC | 42 | 8C1A09E8 shop_params_init | 8C1A0A54 |
| 10 | 8C087ACC status_clock_anim_reset | 8C087AD8 | 44 | 8C159578 quest_failure_registers_reset | 8C159598 |
| 12 | 8C179728 battle_param_init | 8C1797BC | 46 | 8C1738E4 quest_floor_handlers_reset | 8C173904 |
| 14 | 8C01D384 entity_ids_reset | 8C01D3AC | 48 | 8C1BE34C main_warp_state_init | 8C1BE368 |
| 16 | 8C0522D8 entity_system_reset | 8C052314 | 50 | 8C20A8FC simple_mail_clear_all_on_load | 8C20A908 |
| 18 | 8C1216FC fog_system_init | 8C121928 | 52 | 8C1DCB6C close_window wrap | 8C1DCB78 |
| 20 | 8C013F54 light_entries_load | 8C013FA4 | 54 | 8C217F04 clear_flag4 wrap | 8C217F10 |
| 22 | 8C13F784 pl_model_pool_init | 8C13F7B0 | 56 | 8C21F6A8 symbol_chat_state_init | 8C21F6C4 |
| 24 | 8C01E648 load_player_motion_data | 8C01E734 | 58 | 8C25E998 ch_time_win_module_init | 8C25E9A4 |
| 26 | 8C073550 item_scene_init | 8C07359C | 60 | 8C20AD64 word_select_data_load | 8C20B230 |
| **28** | **8C09F2B8 set_data_table_load** (mot 8C31BCB8) | 8C09F388 | 62 | 8C207F98 quest_download_state_reset | — |
| 30 | 8C09D460 map_sets_alloc | 8C09D5B4 | 64 | 8C24EE24 player_battle_system_init | 8C24EF34 |
| 32 | 8C186FF8 set_event_heap_create | 8C18702C | | | |

Différences avec `offline_game_init_table` (8C313BE8) :

- **pas** de `challenge_mode_area_init` (rang 0 hors ligne) ;
- **pas** de `map_sets_load_all_areas` ni de `set_events_init` (rangs 38 et 40 hors ligne) ;
- `set_data_table_load` (rang 28, mot 8C31BCB8) alloue le tampon de 0x1800 octets et lit `SetDataTableOn*.rel` avec la difficulté
  **d'avant la connexion**. Il ne faut **pas** l'accrocher : aucune partie n'existe encore.

Ces trois rôles passent dans `online_floor_change_init_table`, à chaque entrée dans une partie.

### 2.2 Ordre réel

| # | Où | Quoi |
|---:|---|---|
| 1 | 8C02E098 `TProtocol::cmd_64_handler` | `memcpy(floor_change_packet 8C43B9F0, corps + 4, 0x80)` : variantes du serveur, 16 étages × {carte, jeu} |
| 2 | 8C019888 `TLobby_on_recv_start_game` | difficulté, bataille, défi, graine, section ; `mainwarp_clear_all` ; `area_dispatch_set_floor(0, 0)` ; `request_floor_change` |
| 3 | 8C11523C `game_mode_online_frame` | `floor_change_requested` → 8C115660 `game_mode_online_change_floor` |
| 4 | 8C115660 | `area_dispatch_release` (précédent = 15), `TLoadCtrl_create_for_mode(2)` |
| 5 | 8C115660 | `area_transition_get_kind` par le mot **8C1157F8** (à lui seul) : précédent = 15 → **2** |
| 6 | 8C115660, type 2 | identifiants 0x1000 / 0x4000, `memcpy(map_variations, floor_change_packet, 0x80)` (8C1AA1A4) |
| 7 | 8C115660, type 2 | `call_init_table(8C31BD50, 0x40)` : rangs 0 à 14 (§3) |
| 8 | 8C115660 | `area_dispatch_init`, `mainwarp_unlock(get_current_map_area())`, joueurs, `online_floor_change_stub` 8C115F88 (vide) |

Correction de la doc 22 §3 : 8C019B14 est `TLobby_on_recv_start_lobby` (commande **67**, salon). La commande 64 passe par
8C02E098 puis 8C019888.

Les variantes du serveur sont donc écrites (étape 6) **avant** le rang 0 (étape 7). Accrocher le rang 0 suffit : `floors_apply`
écrase les 18 entrées de `map_variations` et remplit `quest_floor_maps`. Les étages 16 et 17 ne viennent pas du serveur (0x80
octets = 16 étages) : `floors_apply` les écrit aussi.

Le type 2 n'arrive que si l'étage précédent est 15 (le salon). Dans une partie Ep2, aucun étage n'est 15 (Gol Dragon à 0x10) :
les rangs ne sont rejoués qu'à l'entrée suivante depuis le salon.

## 3. Changement d'étage en ligne

### 3.1 `online_floor_change_init_table` (8C31BD50, 8 paires, `r5 = 0x40`)

| Rang | Mot | Init | Libération | Accroche |
|---:|---|---|---|---|
| 0 | **8C31BD50** | 8C242D34 challenge_mode_area_init | — | **à faire** : étages Ep2 |
| 2 | **8C31BD58** | 8C09F3C4 set_data_table_reload | — | **à faire** : `setdatae2.rel` |
| 4 | 8C31BD60 | 8C09D620 map_sets_clear | — | — |
| 6 | 8C31BD68 | 8C1864D0 map_sets_load_all_areas | 8C186588 | déjà : mots internes 8C18657C, 8C186580 |
| 8 | 8C31BD70 | 8C18704C set_events_init | 8C18709C | déjà : mot interne 8C187090 |
| 10 | 8C31BD78 | 8C03D22C floor_set_flags_clear | 8C03D244 | — |
| 12 | 8C31BD80 | 8C1A09E8 shop_params_init | 8C1A0A54 | — |
| 14 | 8C31BD88 | 8C179A10 battle_param_load (`_on`) | — | — (les zones Ep2 remplacent les fiches, doc 22 §3) |

Rang 2 : `set_data_table_reload` lit `SetDataTableOn.rel` ou `OnUlti` (séquence 16) dans le tampon déjà alloué. Il faut
l'envelopper comme `ext190_set_table_load` : recharger, puis `sets_load()` si `free_ep2()`. Le tampon (0x1800) tient
`setdatae2.rel` (2,4 Ko).

### 3.2 Ce que la phase 190 accroche, vu en ligne

| Accroche 190 | Mot | En ligne |
|---|---|---|
| table des étages | 8C313BE8 | **autre chemin** : rang 0 en ligne, 8C31BD50 |
| table de placements | 8C313C60 | **autre chemin** : rang 2 en ligne, 8C31BD58 (reload, pas load) |
| placements 16-17 | 8C18657C, 8C186580 | **même code** (rang 6 en ligne = même fonction) |
| événements 16-17 | 8C187090 | **même code** (rang 8) |
| zone de butin | 8C158CD4, 8C158D14, 8C158D5C | **même code** (butin client) |
| sens du passage | 8C01E910 (`player_find_spawn_set`), 8C18A2A0 (`TLoadCtrl_create_for_mode`) | **même code**. Le test de type de 8C115660 passe par son **propre** mot 8C1157F8 : ne pas l'accrocher, il doit rendre 2 au départ du salon. |
| téléporteur principal | 8C1BE6C8 (dans `open_prompt`), 8C280B34 (vtable) | **même code**. 8C1BE364 (`main_warp_state_init`) n'est appelé qu'à la connexion en ligne : sans effet. En ligne, `mainwarp_unlock(zone)` suit chaque étage (zone 0x12 → bit 17, inutile mais sans danger) ; `ext190_open_prompt` réécrit le masque. |
| zone 0x12 (init, libération) | `area_table` | **même code** |
| début / fin de quête | 8C0E82BC, 8C0E846C, 8C0E84A4 | hors ligne seulement. En ligne : début = mot **8C115A1C** (§5) ; fin = retour au salon |
| écran titre | 8C334BD4 | atteint aussi après une déconnexion (`ext190_title`, et 8C03F490 remet `quest_floor_maps_active` à 0) |
| écran 24 et ses entrées | 8C1CC2E8, 8C0EC228, 8C1CC148, 8C0ED544 | frontal hors ligne seulement |

## 4. En ligne / hors ligne dans `ext/zone190/zone190.cpp`

| Endroit | Test | Étendre à 16 ? |
|---|---|---|
| `ext190_game_begin` | `ext190_episode && get_current_sequence() == OFFLINE` | **Oui**, mais en ligne avec `challenge_mode == 0` (8C527F48) et `battle_mode == 0` (8C42D820). Le même code peut servir aux mots 8C313BE8 et 8C31BD50. |
| `ext190_set_table_load` | `free_ep2()` | sans objet en ligne : il faut une sœur pour `set_data_table_reload` |
| `ext190_object_sets`, `ext190_enemy_sets`, `ext190_events` | `free_ep2()` | non : marchent tels quels |
| `ext190_quest_begin` | `free_ep2()` ; appelle `set_data_table_reload` et `map_variations_randomize`, qui lisent la séquence | non : sert tel quel au mot 8C115A1C |
| `ext190_quest_end` | aucun | hors ligne seulement (la quête en ligne finit au salon) |
| `ext190_title` | aucun | non |
| `ext190_transition_kind` | `free_ep2()` | non |
| `ext190_area_init` | `free_ep2()` ; `quest_flag_set_or_send` | non, mais en ligne il **envoie** 6x75 (séquence 16, 8C177B24) au lieu d'écrire seul. `send_subcommand` 8C036BEC le traite aussi en local. Voir §6. |
| `ext190_drop_area`, `ext190_warps_unlock`, `ext190_open_prompt` | `free_ep2()` | non |
| `OFFLINE` (15) | une seule utilisation (`ext190_game_begin`) | ajouter `ONLINE` (16) |
| commentaire d'en-tête | « En ligne… telles quelles » | à revoir |

Conclusion : un seul test de séquence. Tout le reste dépend de `quest_floor_maps_active == 3`, qui ne dépend pas du mode.

## 5. Retour au salon, fin de partie

| Chemin | Fonction | `quest_floor_maps_active` | `ext190_episode` |
|---|---|---|---|
| Retour au salon (et fin de quête en ligne) | 8C115DB8 `lobby_enter_from_game` (mots 8C1153BC, 8C115580) | mis à 0 par le jeu, plus `quest_floor_maps_reset` | **à faire** : mot **8C115F28** (`quest_floor_maps_reset`, lu seulement par 8C115E2A, dans 8C115DB8) → 0, puis l'appel d'origine |
| Rejoindre une autre partie | §1.4 | remis par le rang 0 | mots 8C016044, 8C016684 |
| Déconnexion, reset, lecteur ouvert | 8C115588 puis séquence 0, 27 ou 2 | 0 à l'écran titre (8C03F490) | 0 par `ext190_title` |
| Quête lancée dans une partie Ep2 | 8C11585C `game_mode_online_start_quest` | **reste 3** | mot **8C115A1C** (`quest_floor_handlers_reset`, lu seulement par 8C1158EE) → `ext190_quest_begin` existant |

Autre point d'accroche possible : `online_floor_change_stub` 8C115F88, fonction vide appelée par 8C115844 (fin de changement
d'étage) et 8C115F6C (fin de `lobby_enter_from_game`). Je préfère 8C115F28 : il est avant le rechargement du salon.

## 6. Risques

| Sujet | Fait | Risque |
|---|---|---|
| 6x1F, 6x21 (étage) | étages 0 à 0x10 ; newserv lève une exception à 0x12 et plus (doc 22) | faible ; et la partie `V25_EP2_SOLO` ignore les erreurs |
| 6x0A, 6x0B… (ennemi) | ids de nos placements, inconnus de la carte Ep1 du serveur | lot 3 : relayé, « Ignored error » ; un id connu (0x7FF) met à jour un autre ennemi côté serveur, sans effet seul |
| butin 6x60, 6x5F | zone par `ext190_drop_area` (même code) ; mode CLIENT | 6x5F d'un monstre inconnu : posé par newserv (lot 3), **non essayé** |
| 6x75 | `ext190_area_init` envoie 0x4B, 0x4E, 0x51 (étages 2, 4, 5) ; la branche solo l'écrit dans le personnage | drapeaux Ep2 mêlés à ceux de l'Ep1 (doc 22 §2). `ext190_ep2_mask` les relit pour la difficulté courante : marche si le traitement local (`send_subcommand` → `sub6x75_handler` 8C1A75E4) les pose |
| Quêtes | une quête lancée depuis une partie Ep2 garderait nos étages sans le mot 8C115A1C | avec lui : étages et table de l'Ep1. Plus simple : pas de liste de quêtes côté serveur pour `V25_EP2_SOLO` |
| Commande 67 pendant la partie | 8C019B14 écrit `map_variations[get_current_map_area()][0]` ; zone 0x12 → indice 18 = **8C4F2450**, `quest_floor_maps[0].area` | normalement 67 arrive après `lobby_enter_from_game`, qui remet le drapeau à 0. Un renvoi forcé au salon par le serveur pourrait écrire là |
| PNJ `$npc` en zone 0x12 | `TNpcPlayer.cpp` ne teste que `get_current_map_area() == 0` (ville) ; aucune table indexée par la zone ; ils suivent par 6x21 (8C110F3C) | faible ; IA contre monstres Ep2 et boss : non vérifié |
| Mémoire | en ligne, `TLobby`, `TGameProtocol`, `pl_model_pool` restent chargés ; on charge les placements des 18 étages | hors ligne, plus bas vu : 146 Ko (Jungle Est). En ligne : **inconnu** |
| Rejoindre d'une autre manière (serveur) | seuls deux chemins remettent `ext190_episode` à 0 | garde possible au rang 0 : exiger aussi `local_slot == 0` (8C428D48) |
| Bataille, défi | l'enveloppe C1 n'envoie 2 que sans eux ; le rang 0 les teste aussi | — |

## 7. Mots à détourner

Tous lus par **une seule** instruction (vérifié par `users.py` : seule une `mov.l @(disp,PC)` les vise).

### Lot 1 — créer une partie Ep2

| Mot | Valeur attendue | Cible proposée | Rôle |
|---|---|---|---|
| 8C0171DC | 8C157008 `TWindowMenu_create` | `ext196_version_menu_create(pos, n)` → `TWindowMenu_create(pos, 3)` | menu de version : place pour 3 lignes |
| 8C0171F0 | 8C157334 `TWindowMenu_fit_size` | `ext196_version_menu_fit(m)` → `TWindowMenu_add_item(m, "Ver.2 Episode 2", 6, 2)` puis l'appel | ligne 3 |
| 8C01657C | 8C1575D8 `TWindowMenu_get_selected_value` | `ext196_version_selected(m)` : `choix = v == 2` ; rend 1 pour 2 | ligne 3 = création V2 (genre 1) |
| 8C0163EC | 8C02F374 `TProtocol::send_create_game` | `ext196_send_create_game(p, nom, mdp, diff, bataille, défi, ep)` : `ext190_episode = choix && !bataille && !défi` ; `ep = 2` si oui ; `choix = 0` | octet +0x2B de C1 = 2 |
| 8C016044 | 8C016A60 `lobby_close_all_windows_await_join` | `ext196_join_wait()` : `ext190_episode = 0`, `choix = 0`, puis l'appel | rejoindre par la liste |
| 8C016684 | 8C016A60 `lobby_close_all_windows_await_join` | même cible | rejoindre avec mot de passe |

### Lot 2 — jouer la partie Ep2

| Mot | Valeur attendue | Cible proposée | Rôle |
|---|---|---|---|
| 8C31BD50 | 8C242D34 `challenge_mode_area_init` | `ext190_game_begin` étendu : séquence 15, ou 16 sans défi ni bataille | étages Ep2 après les variantes du serveur |
| 8C31BD58 | 8C09F3C4 `set_data_table_reload` | `ext190_set_table_reload` (nouveau) : l'appel, puis `sets_load()` si `free_ep2()` | table `setdatae2.rel` |
| 8C115A1C | 8C1738E4 `quest_floor_handlers_reset` (dans 8C11585C) | `ext190_quest_begin` (existant) | quête en ligne : étages de l'Ep1 |
| 8C115F28 | 8C1A9EF0 `quest_floor_maps_reset` (dans 8C115DB8) | `ext196_lobby_return()` : `ext190_episode = 0`, puis l'appel | retour au salon |

### À ne pas toucher

| Mot | Valeur | Pourquoi |
|---|---|---|
| 8C31BCB8 | 8C09F2B8 | `set_data_table_load` à la connexion : aucune partie |
| 8C1157F8 | 8C0E7A38 | type de passage de 8C115660 : doit rendre 2 au départ du salon |
| 8C02F3F0 | instruction | forcée par l'essai du lot 3 ; l'enveloppe 8C0163EC la remplace |

## 8. Doutes

- Textes 0x24/0x6A et 0x24/0x6B : sens (« V1 permis » / « V2 seulement ») déduit de newserv, pas lu dans le jeu.
- `TWindowMenu_create(pos, n)` : n = nombre de lignes maximal, d'après le menu de difficulté (4, avec 3 ou 4 lignes). Non lu
  dans la fonction. Taille et place du menu à 3 lignes : à voir à l'écran.
- newserv (lot 3) doit traiter l'octet 2 comme une partie V2 (Ultime permis), pas comme « V1 permis » : à relire.
- Mémoire libre en ligne avec les placements des 18 étages : inconnue.
- Qu'un 6x75 local (`sub6x75_handler`) pose bien le drapeau pour `ext190_ep2_mask` : lu, non essayé.
- Rien n'est essayé dans Flycast.
