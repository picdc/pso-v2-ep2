# 316 — Phase 196 : épisode 2 en ligne, seul avec des PNJ

_2026-12-21. Plan : [../22-ep2-en-ligne-pnj.md](../22-ep2-en-ligne-pnj.md), lots 1 et 2 (chemin A). Étude du code du jeu :
[316a-ep2-en-ligne-etude.md](316a-ep2-en-ligne-etude.md). Spec : `specs/196-ep2-en-ligne/`._

## Résultat

Au comptoir du salon, « Create a TEAM » propose une troisième ligne, **Ver.2 Episode 2**. Elle crée une partie V2 et envoie 2
dans l'octet `episode` de C1. Le newserv du lot 3 (branche locale `feature/dc-v25`) la marque « épisode 2 V2.5 » et la ferme aux
autres joueurs. Dans la partie, les étages sont ceux du jeu libre de l'épisode 2 (phase 190). `$npc` donne des équipiers. Vu dans
Flycast, avec newserv local.

## Lot 1 : créer la partie (`ext/zone196`)

| Mot | D'origine | Cible | Rôle |
|---|---|---|---|
| 8C0171DC | 8C157008 `TWindowMenu_create` | `ext196_version_menu_create` | menu de version : une ligne de plus |
| 8C0171F0 | 8C157334 `TWindowMenu_fit_size` | `ext196_version_menu_fit` | ligne « Ver.2 Episode 2 » (genre 6, valeur 2), puis l'ajustement |
| 8C01657C | 8C1575D8 `TWindowMenu_get_selected_value` | `ext196_version_selected` | valeur 2 : choix noté, le jeu voit 1 (partie V2) |
| 8C0163EC | 8C02F374 `TProtocol_send_create_game` | `ext196_send_create_game` | sans bataille ni défi : `ext190_episode = 1` et octet 2 |
| 8C016044 | 8C016A60 `lobby_close_all_windows_await_join` | `ext196_join_wait` | rejoindre par la liste : épisode 1 |
| 8C016684 | 8C016A60 (même fonction) | `ext196_join_wait` | rejoindre avec mot de passe : épisode 1 |

Le curseur du menu part sur la ligne 2 (PSO Ver.2) : la ligne 3 est à un cran vers le bas. Le texte d'aide de la ligne 3 est celui
de la ligne 2 (« Create a team that only users of PSO Ver. 2 can join »), ce qui reste vrai.

## Lot 2 : jouer la partie (`ext/zone190`)

Une partie en ligne commence par un changement d'étage depuis le salon (étage 15, type 2) : le jeu copie les variantes du serveur
dans `map_variations`, **puis** joue `online_floor_change_init_table` (8C31BD50). Nos étages passent donc après le serveur.

| Mot | D'origine | Cible | Rôle |
|---|---|---|---|
| 8C31BD50 | 8C242D34 `challenge_mode_area_init` | `ext190_game_begin` | rang 0 : étages Ep2 (séquence 16, ni défi ni bataille) |
| 8C31BD58 | 8C09F3C4 `set_data_table_reload` | `ext190_set_table_reload` (nouveau) | rang 2 : puis `setdatae2.rel` |
| 8C115A1C | 8C1738E4 `quest_floor_handlers_reset` | `ext190_quest_begin` | quête en ligne : étages de l'épisode 1 |
| 8C115F28 | 8C1A9EF0 `quest_floor_maps_reset` | `ext190_lobby_return` (nouveau) | retour au salon : `ext190_episode = 0` |

Le reste de la phase 190 (placements et événements des étages 16 et 17, butin, sens du passage, téléporteur principal) est du code
commun, déjà accroché : il suit `quest_floor_maps_active == 3`. Seul test de séquence dans `zone190.cpp` : `ext190_game_begin`.

Deux mots à ne pas toucher : 8C31BCB8 (`set_data_table_load` à la connexion, aucune partie encore) et 8C1157F8 (type de passage
de 8C115660, qui doit rendre 2 au départ du salon).

## Place

`ext/zone196` : 256 octets de code ; en bss, `choice` (4 octets ; la mesure de test, 32, compte la doublure de `ext190_episode`) ; six mots. `ext/zone190` : deux petites fonctions et
quatre mots de plus.

## Essais Flycast (`tests/jeu/ep2_enligne.py`, écran 93, newserv local du lot 3)

L'image de la phase 196 n'a ni le numéro V2.5 (phase 181) ni la connexion rapide (phase 157). L'essai écrit `mov #0x2A,r6` en
8C01534A avant la connexion et répond aux écrans du modem.

| | Ligne 3 | Témoin : ligne 2 |
|---|---|---|
| partie marquée par newserv | oui | non |
| C1, octet `episode` | 2 | celui du jeu |
| `quest_floor_maps_active` | 3 | 0 |
| zones des étages | 0x12 (étages 1 à 9, 12 à 14, 16) | — |
| ville | Labo (phase 194) | Pioneer 2 |
| étage 1 | Temple Alpha, 182 objets | Forêt 1 |
| `$npc 10 1` | PNJ créé, il suit au Temple | — |
| erreurs du serveur | aucune | aucune |

## Pas encore vu

- Retour au salon dans le jeu (`ext190_lobby_return`) : seulement sous qemu. Sur DC V2, `$exit` demande du code envoyé au client.
- Combat contre un monstre Ep2 avec les PNJ ; un boss ; mort et retour ; butin ramassé (6x5F d'un monstre inconnu du serveur).
- Drapeaux 6x75 (0x4B…) en ligne : envoyés au serveur et traités en local ; la branche solo de newserv les écrit dans le personnage.
- Mémoire libre en ligne avec les placements des 18 étages.
- Une image avec V2.5, connexion rapide et PNJ (lot 4).

## Risques notés par l'étude

- Une commande 67 (salon) reçue en pleine partie écrirait en 8C4F2450 (`quest_floor_maps[0].area`).
- Une partie rejointe à l'initiative du serveur garderait `ext190_episode` ; garde possible au rang 0 (`local_slot == 0`).
- Quêtes : le serveur n'en propose pas pour cette partie, c'est le plus simple.
