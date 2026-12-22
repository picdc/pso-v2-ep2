# Phase 315 — Tas des quêtes en jungle, puis q494 dans l'image

Demande : coordination, suite de la phase 314 (doc 434 §5, proposition 1).

- Vérifier d'abord : en quête, `map_enemy_sets` tient déjà les placements de la quête quand `ext197_load` tourne (code, puis
  Flycast : Labo 434, étage 5, 17 Sinow Berill présents et vivants).
- Relever les ennemis créés par les scripts des quêtes de la zone 0x12. Une classe sautée ne doit jamais être créée par un
  script ; sinon, la garder pour cette quête.
- Étendre `ext197_load` (code de la session Lieux) aux quêtes de l'épisode 2 : modification minimale, listée.
- Mesurer le tas de q494 étage par étage. Étage 7 au-dessus de 150 Ko libres : q494 dans `quest320.ORDER`. Mesurer aussi une
  quête du Labo en jungle et q216, avant et après.
- Flycast : q494 au menu, chaque étage chargé, pas de plantage ; une vague si possible.
- Labo (18 quêtes), q201, q216, q239 identiques à l'octet près. Si le tas ne suffit pas : s'arrêter, ne rien couper.

Doc : `docs/dc/435-tas-quetes-jungle.md`. Code : `ext/zone197/zone197.cpp`, `tools/dc/quest320.py`.
Tests : `tests/test_zone197.py`, `tests/test_quest314.py`, `tests/test_npc313.py`.
