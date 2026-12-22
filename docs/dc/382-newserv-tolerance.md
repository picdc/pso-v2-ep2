# 382 — newserv tolérant aux objets portés (phase 263)

_2026-12-22. Plan du doc 381 §4. Spec : `specs/263-newserv-tolerance/`._

newserv local, branche `feature/dc-v25`, commit `d4703b64` (local, **jamais poussé**). Faits seulement.

## 1. Ce qui change dans newserv

| Lot | Fichier, fonction | Effet |
|---|---|---|
| Client V2.5 | `Client.hh` : `is_dc_v25()` | vrai pour un DC v2 de sous-version 0x2A (drapeau `IS_CLIENT_CUSTOMIZATION` posé par `Client.cc`) |
| Marque de partie | `Lobby.hh` : drapeau `V25` (0x00100000) ; `ReceiveCommands.cc`, `create_game_generic` | toute partie créée par un V2.5, Ep1 comprise |
| ItemPMT V2.5 | `DataIndex.cc`, `load_item_definitions` ; `DataIndex.hh` : `item_parameter_table_dc_v25`, `item_parameter_table_for_client` | `system/tables/ItemPMT-dc-v25.prs` lue si présente, hors table de traduction. Sinon, la table de la Ver.2 |
| Grinder | `Items.cc`, `player_use_item` | `get_weapon` dans la table V2.5 |
| Disque de technique | idem | pour un V2.5, pas de borne par classe : le jeu applique la sienne (ep ou gc, doc 392) |
| Outil « Use » sans effet connu | idem, fin des combinaisons | pour un V2.5 : noté au journal, l'objet reste ; le 6x29 du jeu le supprime |
| Cadeaux 0315, combinaisons | idem | table V2.5 |
| Mag | `Items.cc`, `player_feed_mag` | table V2.5 |
| Achat | `ReceiveSubcommands.cc`, `on_buy_shop_item` | prix dans la table V2.5 ; prix inconnu : 0, noté |
| Notifications | `ReceiveSubcommands.cc`, `send_item_notification_if_needed` | `is_item_rare` dans la table V2.5 ; erreur : pas de notification |
| Filet | `ReceiveSubcommands.cc`, `on_subcommand_multi` | 6x27, 6x28, 6x5E d'un V2.5 : une erreur est notée (« Ignored error in subcommand … (modified DC v2 disc) ») et la sous-commande relayée |

Le filet couvre aussi `find_item` : si la copie serveur de l'inventaire diffère du jeu (gravité 3 du doc 381), un objet
inconnu du serveur ne déconnecte plus.

## 2. Ce qui ne change pas

- Autres versions, et DC v2 d'origine (0x25 à 0x28) : même code, même contrôle.
- La copie serveur de l'inventaire peut rester fausse après une erreur rattrapée (gravité 3). Sans effet sur le jeu :
  en V2, c'est le client qui tient l'inventaire.
- Sans le fichier `ItemPMT-dc-v25.prs`, la table de la Ver.2 sert ; les erreurs passent par le filet.

## 3. Tests de newserv

Build : `../scratch/p263/build.sh` (dossier `../scratch/p263/build-newserv`, `-O1`, 4 cœurs). `ctest -j 3` : 17 sur 19,
comme avant (`game-tables` sans `bindiff` ; les 15 mêmes relectures en échec dans `log-replays`). Pas de cadre pour une
sous-commande V2.5 : l'essai se fait dans Flycast (phase 268).

Fichiers non suivis du dépôt newserv : sommes inchangées après les tests.
