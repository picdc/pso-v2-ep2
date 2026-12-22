# 400 — Règle 22 : soins des Monomate à Difluid selon la difficulté (phase 288)

_2026-12-22. Spec : `specs/288-soins-difficulte/spec.md`. Bloc des règles : doc 370. Règle : doc 20 §6, doc 21 §7._

## Relu au GC (GPOP8P)

Lu dans le C de Ghidra, puis dans les instructions du DOL.

| Adresse | Lecture |
|---|---|
| 8011680C | mates. Sous-type 2 (Trimate) : PV max (80076AE0, +0x2B8). Sinon `a + d * (a >> 1)`, tronqué à 16 bits |
| 801174B0 | fluids. Sous-type 0 : 8011747C ; 1 : 80117448 ; 2 : 80117424 (PT max, +0x2BA) |
| 8011747C | Monofluid : `a + 25 d` |
| 80117448 | Difluid : `a + 50 d` |
| 80115F5C | `a` : octet bas du mot +8 de la fiche d'outil (quantité) |
| 805D1790 | `d` : difficulté, 0 à 3 |

Valeurs, fiches du GC (Monomate 80, Dimate 200, Monofluid 75, Difluid 200) :

| | Normal | Hard | Very Hard | Ultimate |
|---|---|---|---|---|
| Monomate | 80 | 120 | 160 | 200 |
| Dimate | 200 | 300 | 400 | 500 |
| Monofluid | 75 | 100 | 125 | 150 |
| Difluid | 200 | 250 | 300 | 350 |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C2584D8 `TItemObjHpRecover::v42` | Trimate : PV max ; Ultimate : 200 ou 400 ; sinon `a` (octet +0x140) | prouvé (`TItemObjHpRecover.cpp`) |
| 8C258958 `TItemObjTpRecover::v42` | Trifluid : PT max ; Ultimate : 150 ou 350 ; sinon `a` | prouvé (`TItemObjTpRecover.cpp`) |
| appelants | vtables 8C2890F4 et 8C28932C seulement (aucun appel direct) | mesuré |

Les PNJ (8C110D48 `TNpcPlayer_use_tool`) passent par la même commande d'usage : même soin.

## Écarts avec le doc 20

Aucun sur le fond. Précision : en Ultimate, le GC rend 500 PV au Dimate, la Ver.2 400. Le reste de l'Ultimate est égal.
Avec `--equilibrage ep`, les fiches du DC restent (Monomate 70, Monofluid 70) : la formule part de ces quantités
(Monomate en Ultimate : 175, au lieu de 200 en Ver.2).

## Patch, option, test

- `ext/regles288/` : les deux v42 recompilées de leur preuve. Sous-type 0 ou 1 : `ext288_hp(k, a)` ou
  `ext288_tp(k, a)` rend le soin du GC, ou -1 sans la règle (le code du Ver.2 suit). Sous-type 2 : inchangé.
- Détours en 8C2584D8 et 8C258958. Lié par `MODULES` de `tools/dc/regles250.py`.
- `--regle-off 22`, ou l'octet 8C2B7D56 à 0.
- `tests/test_regles28x.py` : classes `Soins` (forme) et `SoinsQemu` (les deux fonctions sous qemu-sh4, 4 difficultés,
  règle à 1 et à 0).
