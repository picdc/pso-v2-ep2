# 386 — Rares en quête, butin tiré par newserv (phase 267)

_2026-12-22. Plan du doc 381 §3, §4. Décision de l'utilisateur (2026-12-22) : **suivre le GC**. Pas de code._

## 1. Ce qui se passe

| Mode | Qui tire | Rares en quête en ligne |
|---|---|---|
| CLIENT (défaut) | le jeu | non : règle 16 hors ligne seulement (`ext251_rare_in_quest`, doc 371), interdit de la Ver.2 gardé en ligne |
| `$dropmode shared|private|dup` | newserv | **oui, sauf en défi**, comme le GC |

Faits newserv (branche `feature/dc-v25`, après `645f6510`) :
- `ItemCreator.cc`, `are_rare_drops_allowed` : refus en défi seulement. Ni quête ni réseau. Le drapeau « tricheur » du
  jeu (8C4EBD54 sur DC, 805D1688 sur GC) n'est pas suivi par newserv (son commentaire le dit).
- `Lobby.cc`, `create_item_creator` : la quête peut nommer ses tables (`QuestMetadata`) ; sinon, pour une partie V2.5,
  celles de l'image (doc 384).
- Les phases 263 à 266 ne touchent pas à cette règle.

Le GC (doc 371) : rare permis hors défi et sans tricheur ; ni la quête ni le réseau n'y comptent. Le mode serveur
suit donc le GC, au tricheur près.

## 2. À savoir

- En mode serveur, le jeu ne tire plus : la règle 16 du disque (et `--regle-off 16`) n'y change rien.
- En mode CLIENT, rien ne change.

## 3. Non essayé

Une quête en ligne en mode serveur avec un rare tiré : lu seulement. L'essai de la phase 268 porte sur le jeu libre.
