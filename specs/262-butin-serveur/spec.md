# Phase 262 — Butin tiré par le serveur, objets portés en ligne (étude)

Demande de la coordination (doc 21 §6, suite du doc 22 §8). Doc : `docs/dc/381-butin-serveur-etude.md`.
Pas de code de jeu, pas de code serveur.

## Questions

1. Butin en mode serveur pour les parties V2.5 : ce que newserv lit, ce qui manque pour l'Ep2 et pour l'équilibrage
   GC, d'où viendraient les tables, le travail des deux côtés.
2. Commandes où newserv contrôle un objet contre ses tables DC v2 ; effet d'un objet porté ; gravité.
3. Rares en quête en ligne (règle 16) : le mode serveur change-t-il la règle ?
4. Découpage en phases 263 à 269 ; décisions de l'utilisateur.

## Cadre

- newserv : `../scratch/p181/newserv`, branche locale `feature/dc-v25` (`88e387b5`). Lecture seule, rien commité,
  rien poussé. Faits seulement dans ce dépôt.
- Mesures hors dépôt : `../scratch/p262s/` (extraction des tables de la piste 3, copies de `system/`, binaire newserv
  de `../scratch/p181/build-newserv` lancé dans `unshare -rn`, `taskset -c 4-7`).
- Images : ep `../scratch/p262/m614/gdi-ep`, gc `../scratch/p262/z249/gdi-gc`.

## Fait

- Lecture : `ReceiveSubcommands.cc`, `ReceiveCommands.cc`, `DataIndex.cc`, `CommonItemSet.cc`, `RareItemSet.cc`,
  `ItemCreator.*`, `ItemParameterTable.*`, `ItemData.cc`, `ItemNameIndex.cc`, `Items.cc`, `PlayerInventory.hh`,
  `GameServer.cc`, les trois commits de la branche.
- Mesures : ItemPMT de l'image décodée par newserv (804 codes) ; ItemPT de 80 entrées lue en 40 (Ep1) ; newserv refuse
  notre ItemPMT à la place de celle de la Ver.2 (368 codes absents de la table de traduction).

## Non fait

- Aucun essai avec un client (pas de Flycast dans cette phase) : le classement du doc 381 §2.2 est lu.
