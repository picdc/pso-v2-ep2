# 396 — `sync_register2` (EF) des quêtes du Labo (phase 285)

_2026-12-22. Code : une ligne de `tools/dc/quest216.py` (branche « même opcode, arguments empilés »). Test :
`tests/test_quest285.py`._

## Le défaut

- DC : `qop_EF_sync_register2(reg, r)` envoie 6x77 avec `quest_registers[r]` (quest_opcodes.cpp:1693). La valeur vient
  d'un registre. `qop_D9_sync_register(reg, value)` prend une valeur immédiate.
- GC (faits) : la table des opcodes (PsoV3.dol, entrées de 8 octets) donne **le même gestionnaire** à D9 et à EF
  (801EE96C, aux entrées 804C7544 et 804C75F4, 22 entrées d'écart). Il lit (registre, valeur) empilés, sans
  indirection, et envoie 6x77. newserv dit pareil : EF en V3 = (registre, valeur immédiate) ; en V1/V2 = (registre,
  registre source).
- Le traducteur gardait EF. Au DC, `EF r, 1` copiait r1 (et `EF r, 0` copiait r0) dans r.

## Les quêtes

Trois quêtes sur 18 ont des EF. Tous empilés par `arg_pushb` (registre) puis `arg_pushl` (0 ou 1). Aucun `arg_pushr` :
aucun EF gardé.

| Quête | Fichiers DC changés | EF → D9 | Registres posés |
|---|---|---|---|
| 424 (5-4 Temple 4) | `/PSO/QUEST/LABO424_<l>.BIN` | 30 | 43, 44, 52 à 55, 86, 91, 93, 144 à 147, 181 à 184, 230 à 233, 254 |
| 427 (6-2 Vaisseau 2) | `/PSO/QUEST/LABO427_<l>.BIN` | 4 | 130 à 133 |
| 429 (6-4 Vaisseau 4) | `/PSO/QUEST/LABO429_<l>.BIN` | 30 | comme 424 |

`<l>` : les cinq langues. Les `.DAT` ne changent pas. D9 et EF ont le même format DC (L L) : même taille, étiquettes
inchangées.

## Effet en jeu

- r0 et r1 ne sont jamais écrits par ces scripts : ils valent 0. Avant la phase, chaque « mettre à 1 » mettait 0.
- Relus ensuite (`jmpi_eq`) : r254 (59 tests de « = 1 » en 424, 57 en 429), r144 à r147 (3 tests chacun), r43, r44,
  r86, r93 ; r130 à r133 en 427. Ces branches ne se prenaient jamais. r52 à r55 sont testés à 0, avec `add`.
- r91, r181 à r184 et r230 à r233 ne sont relus par aucun saut du script (1 puis 0 en 181 à 184, 230 à 233).
- Ce que gardent ces drapeaux (portes, salles) : à voir en essai.

## Contrôle

- Image `ep` : elle ne diffère de celle de master (23daa7d) que par les 15 fichiers `.BIN` ci-dessus.
- Test : les 18 scripts DC, désassemblés, avec et sans la correction ; seules les instructions EF changent (même offset,
  mêmes arguments, opcode D9, valeur 0 ou 1). Il ne dépend pas du décodeur, seulement de la traduction et de `disasm`.
