# 554 — Megid arrêtée par la première cible (phase 434)

2026-12-25. Règle 41 du doc 370. Code : `ext/equilibrage271/eq434.cpp`. Hors ligne, avec `--equilibrage gc`.

- GC 80234D28 : après une cible touchée, la Megid d'un joueur (identifiant sous 12) est détruite. Ver.2 8C0B59A4 : elle traverse tout.
- Elle traverse encore avec DARK BRIDGE, DEMONIC FORK, ou pour une FOnewearl (GC 804C4EA0, technique 18).
- Un PNJ allié n'est pas touché et ne l'arrête pas. Celle des monstres ne change pas.
- Comme sur GC, la destruction attend la fin de l'image : deux cibles touchées dans la même image le sont toutes les deux.
- Le doc 393 §2 disait que le drapeau du GC n'avait rien à faire en Ver.2. Avec cette règle, il sert.

Tests : `tests/test_equilibrage271.py`, vraie fonction du jeu sous qemu, dix cas.
