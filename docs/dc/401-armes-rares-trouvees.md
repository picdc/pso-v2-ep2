# 401 — Règles 23 et 24 : arme rare trouvée (phase 289)

_2026-12-22. Spec : `specs/289-armes-rares-trouvees/spec.md`. Bloc des règles : doc 370. Règles : doc 20 §6._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 80107650 `create_rare_item` | tirage du rare (801067E8, flux 6) ; arme : tirage des % (801067E8(10, 7)), 801071B8, puis 801070C0. **Aucun appel de grind, aucun tirage pour lui.** Le bloc « inaccessible » de Ghidra (801076F0) n'est que la sortie du `switch` |
| 801070C0 `set_unidentified_flag` | hors défi, arme : rare (8010E14C) → bit 0x80 de data1[4] sans condition ; commune → si elle a un spécial |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C219200 `item_drop_create_rare_item` | arme : `item_drop_rand_int(5, 7)` puis 8C21943C (grind), puis % et 8C219594 | prouvé (`TItemDrop.cpp`) |
| 8C219594 `item_drop_set_unidentified_flag` | rare : bit 0x80 seulement si data1[1] > 12 ; commune : comme le GC | prouvé |
| appelants de 8C219200 | 8C2199F0 (coffres), 8C219B04 (ennemis) | mesuré |
| appelants de 8C219594 | 8C219200, 8C219308 (armes communes) | mesuré |

Les copies de l'extension (phase 202 : 8C219B04 ; phase 206 : 8C21979C) appellent ces fonctions par leur adresse :
elles passent par les détours.

## Écarts avec le doc 20

Aucun. Précision : sans grind, le GC ne consomme pas non plus le tirage du grind (flux 7). La règle 23 fait de même :
les tirages suivants du flux 7 changent donc avec elle.

## Patch, option, test

- `ext/regles289/` : 8C219200 recompilée, appel de grind (et son tirage) seulement si `ext289_rare_grind()`
  (`!regle(23)`) ; 8C219594 recompilée, `item[1] > 12 || ext289_rare_unidentified()` (`regle(24)`).
- Détours aux deux adresses. Avec les règles 19 (tekker, doc 373) : l'arme rare non identifiée garde son grind 0.
- `--regle-off 23`, `--regle-off 24` ; octets 8C2B7D57 et 8C2B7D58.
- `tests/test_regles28x.py` : `RaresTrouves` (forme, appelants) et `RaresQemu` (suite des appels, bit 0x80).
