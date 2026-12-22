# 384 — Tables V2.5 dans newserv (phase 265)

_2026-12-22. Plan du doc 381 §4. Spec : `specs/265-newserv-tables-v25/`. newserv local `b623fd8d` (non poussé)._

## 1. Ce qui change dans newserv

| Lot | Fichier, fonction | Effet |
|---|---|---|
| AFS de 80 entrées | `CommonItemSet.cc`, `AFSV2CommonItemSet` | entrées 40 à 79 lues en épisode 2 (modes normal, bataille, solo), même ordre : difficulté × 10 + section |
| idem, rares | `RareItemSet.cc`, `RareItemSet(AFSArchive)` | entrées 40 à 79 en épisode 2, tous modes |
| Choix des tables | `DataIndex.cc`, `common_item_set` et `rare_item_set` (paramètre `is_dc_v25`) | `ItemPT-dc-v25` et `ItemRT-dc-v25` s'ils sont chargés ; les tables d'une quête restent prioritaires |
| Tirage | `Lobby.cc`, `create_item_creator` | partie marquée `V25` (doc 382) et version DC v2 : tables V2.5 et ItemPMT V2.5 |

L'ItemCT (défi) a 40 entrées : épisode 1 seulement, comme avant.

## 2. Mesures

Fichiers de l'image gc (doc 383 §3), lus par le binaire de la phase :

| | Ep1 | Ep2 |
|---|---:|---:|
| `convert-common-item-set` : tables par mode normal, bataille, solo | 40 | 40 |
| défi | 40 | — |
| `convert-rare-item-set` : collections par mode | 40 | 40 |

Ep2 : Barba Ray, Merillia… ont leurs rares (noms de newserv pour les codes connus de la Ver.2 ; « !ID » pour les autres).

## 3. Modes serveur d'une partie V2.5 Ep1

`$dropmode shared|private|dup` était déjà permis (doc 381 §1.3). Ils tirent maintenant dans les tables de l'image (gc) :
objets portés et équilibrage GC compris. Le mode par défaut reste CLIENT.

## 4. Tests

newserv : `ctest -j 3`, 17 sur 19, comme avant. Essai en jeu : phase 268 (doc 387).
