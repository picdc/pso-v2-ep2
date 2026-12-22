# 377 — Option « équilibrage GC » (phase 257)

_2026-12-21. Étude : doc 376 §7. Décision de la coordination : option acceptée, avec une liste de difficultés._

## L'option

`--equilibrage ep|gc|gc:LISTE`, sur la ligne de toute chaîne de construction (`image260.py`, `zone219.py`…).

| Valeur | Effet |
|---|---|
| `gc` (défaut depuis la phase 287, ou option absente) | tables du GC pour les 4 difficultés |
| `ep` | tables du disque (Enhancement Pack) : rien ne change |
| `gc:LISTE` | tables du GC pour les difficultés de LISTE, lettres parmi N, H, V, U (`gc:U`, `gc:VU`) |

**Cible : `--equilibrage gc`** (décision de l'utilisateur, 2026-12-21 : les quatre difficultés). `gc:LISTE` reste
admis pour les essais, mais ce n'est pas la cible.

**Phase 287 (2026-12-22)** : `gc` devient le défaut, sur décision de l'utilisateur. Le banc du doc 380 montre qu'en
Forêt 1 Ultimate, l'image gc se comporte comme le GC. Sans option, une chaîne construit donc l'ancienne image gc ;
`--equilibrage ep` construit l'ancienne image ep. Un outil lancé seul, sans `configure()`, vaut aussi gc.
Les tests qui supposaient « sans option = ep » passent `--equilibrage ep` (ou `set_choice("ep")`) explicitement.

Refusées : lettre inconnue ou minuscule, liste vide (`gc:`), séparateurs, option donnée deux fois, valeur manquante.

## Pour une table

Le module est `tools/dc/equilibrage.py`. Il est chargé une fois, sous le nom `equilibrage` (`sys.modules`), par
`tools/dc/zone216.py`.

| Fonction | Pour quelles tables | Règle |
|---|---|---|
| `gc(difficulte)` | ItemPT, ItemRT, BattleParam : par difficulté, ligne par ligne | `True` si cette difficulté (0..3, ou N H V U) est en gc |
| `gc_any()` | ItemPMT, PlyLevelTbl : pas de difficulté | `True` dès qu'une difficulté est en gc |

Une table ne lit que ces deux fonctions. Sans `configure()` (outil lancé seul, tests), tout vaut `ep`.

## Dans la construction

- `zone216.configure` appelle `equilibrage.configure(work)`, juste après le bloc des règles (phase 250). Toute chaîne
  qui reprend la 216 reçoit donc l'option : celle d'Objets (217 à 219), celle de Lieux (234 et suite) et l'image commune
  `image260.py`, qui reprend `zone219`.
- L'option est retirée de la ligne avant l'argparse de `zone154`.
- Journal : « phase 257 : équilibrage gc:U ; tables GC pour U ; ItemPMT et PlyLevelTbl : GC ».
- Fichier : `DOSSIER_DE_TRAVAIL/equilibrage.json` : `{"option": "gc:U", "gc": ["U"], "gc_any": true}`.

## Ce que la 257 change

Rien dans les tables : aucune ne lit encore l'option. Les images `ep` et `gc` sont identiques (§ Vérification).

## Tests

`tests/test_equilibrage.py` (5 tests) : valeurs admises, valeurs refusées, retrait de la ligne, `gc()` et `gc_any()`,
écriture du json, et appel par la chaîne (`zone216`, `image260`).
