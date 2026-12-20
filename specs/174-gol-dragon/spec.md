# Spec: Phase 174 — Gol Dragon

Suite des intégrations de l'Épisode II (consigne de l'utilisateur : enchaîner sans attendre).

## Critères

1. Le Gol Dragon GC (type 0xCC, `TBoss8Dragon`) se bat sur le DC dans son arène, avec ses démos, ses sons et sa musique.
2. On y va par le garde de la deuxième quête. Sa mort ouvre le retour en ville.
3. La mémoire suffit ; le retour en ville la rend ; les autres zones et le Dragon d'origine marchent toujours.

## Découpage

| Lot | Contenu | Où |
|---|---|---|
| A | boss : `TBoss8Dragon`, `DragonColli`, `DragonColli_C`, `EffBreath`, `EffBullet`, `EffTail`, ses copies s'il y en a | `ext/enemy174/`, `tools/dc/enemy174.py`, `tests/test_enemy174.py`, `docs/dc/288-gol-dragon.md` |
| B | arène : `TObjBoss8DemoRoom`, `TObjBoss8Piller`, `TObjBoss8PillerCtrl`, moniteurs, `TBoss8DragonDemo` si elle dépend de l'arène, zone, caméras, quête | `ext/arena174/`, `tools/dc/zone174.py`, `tests/test_zone174.py` |

## Interface (`include/boss174.h`, même contenu des deux côtés)

`ext174_dragon_create(rec)`, `ext174_dragon_load_assets()`, `ext174_dragon_release_assets()` (lot A). Les fonctions que le
boss demande à l'arène sont à relever par le lot A (§ « Ce que la classe attend de l'arène »), préfixe `ext174_arena_`.
