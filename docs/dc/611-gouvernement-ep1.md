# 611 — Quêtes de l'épisode 1 du doc 596 : tri, service et bloquées (phase 467)

_2026-12-28. Chantier des quêtes GC en ligne (doc 590). Aucun changement du jeu ni du serveur : outils seulement._

## 1. Tri de la liste

Le doc 596 §5 nomme 18 quêtes « traduisibles » (q059, q060, q061, q101 à q111, q119, q144 à q146), 6 « à une classe près »
(q104, q153, q165, q184, q186, q238) et 8 arrêtées sur `get_player_room` (q151, q152, q180 à q183, q185, q188).

- **q105, q106, q107** : aucun fichier dans newserv.
- **Déjà en ligne au DC (verdict A du doc 590)** : q059, q060, q061, q101 à q104, q108 à q111, q119, q144 à q146, q151 à q153,
  q165, q238. newserv a leur fichier `-dc` d'origine ; la V2.5 les voit déjà. Elles ne sont **pas** servies en double.
  Le banc a quand même joué q059, q060, q061 et q111 traduites du GC avant ce tri : réussies (règles de l'épisode 1 vérifiées).
- **Nouvelles** : q180 à q186 et q188 (Gouvernement 2-1 à 4-4), sans fichier DC. 7 servies, q180 bloquée.

## 2. Outils

- `quest452.LOT7` : q181 à q186 et q188, dossier `government-console-ep1`, numéro 9000 + n.
- `quest452.TOLERATED` : classes absentes du DC laissées dans le .dat. Le DC saute une classe absente de la table de sa zone
  (`object_create_table_find` / `enemy_create_table_find` rendent -1 ; leurs appelants ne créent rien), comme le GC.
  - 0x57 `TObjTradeCollision` à la ville : zone d'échange du GC, absente de toutes les versions DC (fait de newserv).
  - 0xA2 et 0xA3 (Dark Gunner et son centre) aux Ruines 1 : au GC aussi, ils n'existent qu'aux Ruines 2 et 3 (fait de newserv).
    Au GC comme au DC, ceux de q104 ne sont donc jamais créés.
- `quest216.REG_ALWAYS` : `get_player_room` (F923) d'un joueur dans un registre passe par F8D6 (`ext320_op_player_room`,
  déjà dans l'image) hors de la phase 320 aussi.
- `quest216.LABEL_ADD["q185"]` : `set_qt_success` vise l'étiquette 0x14, absente de la table (au GC aussi). C'est le défaut
  déjà corrigé pour 7-2 (phase 218) : la récompense (`switch_call` r252 des mésètas) est à 0x00F9, sans étiquette. Le fichier
  porte le numéro 161 dans son en-tête : clé par fichier (`FILE_KEYS`).
- Contrôle : les 36 quêtes déjà servies sont refaites identiques à l'octet avec ces règles (43 quêtes, 142 fichiers comparés).

## 3. Banc (Flycast, newserv local, image de master)

| Quête | 1 joueur | Tas au pire | 2 joueurs |
|---|---|---|---|
| q181 « 2-2 Deep Within » | réussie (1er essai : émulateur bloqué au démarrage, avant la quête) | 334 528 | |
| q182 « 2-3 The Mutation » | réussie | 281 440 | |
| q183 « 3-1 The Facility » | réussie | 1 091 456 | réussie (tas au pire 1 091 456) |
| q184 « 3-2 Machines Attack » | réussie | 1 193 824 | |
| q185 « 4-1 The Lost Ruins » | réussie, mésètas reçus (avant `LABEL_ADD` : finie sans mésètas) | 656 480 | |
| q186 « 4-2 Buried Relics » | réussie | 508 544 | réussie (tas au pire 508 544) |
| q188 « 4-4 The Tomb Stirs » | réussie | 512 992 | |

0 refus de mémoire. Règle de l'utilisateur (2026-12-28) : la mémoire se juge à un joueur (avec PNJ) ; à plusieurs, la mesure
est indicative. Ici, le creux le plus bas est 281 440 (q182) : la règle tient partout. Le TA n'a pas été mesuré par ce banc.

## 4. Bloquées restantes, avec coût

| Quête | Cause | Coût |
|---|---|---|
| q180 « 2-1 » | étiquette 0x1C : jamais visée, sur des octets abîmés (texte UTF-16 après `41 60 32`). Le balayage linéaire les lit comme du code ; le contrôle DC refuse un `switch_call` vers des étiquettes absentes | outil seul : traiter en donnée un bloc jamais nommé dont les sauts visent des étiquettes absentes. Une règle de `quest216.decode`, environ 15 lignes. 0 octet de jeu |
| q105 à q107 | pas de fichier | — |

Aucune autre de la liste ne reste bloquée, et aucune ne l'est par la mémoire. Rien n'est demandé au jeu.
