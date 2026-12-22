# 385 — Butin Ep2 tiré par newserv, sans carte (phase 266)

_2026-12-22. Plan du doc 381 §4, §1.4. Spec : `specs/266-newserv-butin-ep2/`. newserv local `645f6510` (non poussé)._

## 1. Ce qui change dans newserv

Partie `V25_EP2_SOLO` (doc 22 §7), hors quête :

| Lot | Fichier, fonction | Effet |
|---|---|---|
| Demande 6x60 | `ReceiveSubcommands.cc`, `on_entity_drop_item_request`, nouvelle `reconcile_v25_ep2_drop_request` | la carte serveur (celle de l'Ep1) n'est plus lue, même en mode CLIENT |
| Type d'ennemi | idem | premier type Ep2 de même `rt_index` (`enemy_types_for_rare_table_index`) ; rien si aucun |
| Zone | `v25_ep2_area_for_floor` | table du doc 381 §1.4 (doc 310 §1) : 1→0x13 … 9→0x1B, 0xC→0x1E, 0xE→0x20, 0x10→0x21 ; autre étage : pas d'objet |
| « Déjà tiré » | `Lobby.hh` : `v25_ep2_drop_checked` | (étage, caisse ou ennemi, index) une fois par partie |
| Index renvoyé | `get_entity_index` | celui de la demande |
| Caisse | `on_box_item_drop` | objet au hasard de la zone : la 6x60 du DC n'a pas les paramètres d'une caisse à contenu fixe |
| Boss de fin fabriqué | `on_set_quest_flag` | pas dans ces parties : la table étage → zone du serveur y est celle de l'Ep1 (0xE serait Dark Falz) |
| Modes | `ReceiveCommands.cc`, création | `$dropmode shared|private|dup` permis si `ItemPT-dc-v25` et `ItemRT-dc-v25` sont chargés ; sinon CLIENT ou rien, comme avant. Défaut : CLIENT |

Dans une quête, la partie garde le chemin d'origine (carte de la quête), avec la tolérance du doc 22 §7.

## 2. Limites

- Caisses à contenu fixe de l'Ep2 : objet au hasard en mode serveur (décision 6 du doc 381, non tranchée : rester en
  CLIENT pour elles est possible plus tard).
- Seul : `V25_EP2_SOLO` est fermé aux autres joueurs. Le mode serveur y sert peu (doc 22 §8).
- Le jeu de l'hôte ne tire pas en mode serveur : ses demandes partent au chef par le serveur (0x62), qui ne les relaie
  pas (essai, doc 387 §3).

## 3. Tests

newserv : `ctest -j 3`, 17 sur 19, comme avant. Essai en jeu : phase 268 (doc 387).
