# 374 — Règle 20 : antidote et antiparalysie refusés hors maladie (phase 254)

_2026-12-21. Bloc des règles : doc 370. Règle : doc 20 §2 (« Antidote, antiparalysie »)._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 8010D218 `dc_item_test_usage_flags` | outil 03 06 00 (Antidote) : refusé (bit 1) si le mot d'état 0 du joueur n'est pas 0x0F ; 03 06 01 (Antiparalysis) : refusé s'il n'est pas 0x10 |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C1C93B8 `item_test_usage_flags` | aucun cas pour le groupe 6 : l'objet s'emploie toujours | prouvé (`item.cpp`) |
| déjà remplacée | par la copie `ext179_item_test_usage_flags` (phases 179 et 189, `ext/items176/core.json`) | — |
| état du joueur | bloc 0 en +0x2C0 ; 15 poison, 16 paralysie (`TObjAction_cure_poison` 8C047510, `cure_paralysis` 8C047558) | prouvé |

## Écarts avec le doc 20

Aucun. Le doc 20 ne donnait pas la fonction Ver.2 : c'est 8C1C93B8, déjà copiée par l'extension.

## Patch, option, test

- Un cas 6 ajouté à la copie de la phase 179 (même manifeste) : `f |= 1` si `ext254_cure_refused(p, sous-type)`.
  `ext254_cure_refused` : avec la règle 20, sous-type 0 ou 1, état 0 différent de 15 ou 16. Source : `ext/regles254/`,
  inclus par `ext/items176/core.json` (« include ») : la copie et sa fonction vont toujours ensemble.
- L'objet refusé reste dans l'inventaire, grisé comme un autre outil inutilisable.
- `--regle-off 20`, ou l'octet 8C2B7D54 à 0.
- `tests/test_regles25x.py`, classe `Antidote`.
