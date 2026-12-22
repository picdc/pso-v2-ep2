# Phase 323 — q222 « Seat of the Heart » dans l'image

Demande : coordination, après la phase 313.

- Traduire q222 (newserv, `vr/q222`) pour la Ver.2 DC et la mettre dans l'image commune, comme q216 et q239.
- 34 opcodes du GC de plus : les étudier un par un (code GC et code DC), avec le niveau de preuve.
- Opcodes neufs du DC à partir de F8D7. Les 18 quêtes du Labo, q201, q216 et q239 : identiques à l'octet près.
- Un point qui ne peut pas être porté fidèlement prend le repli le plus sûr ; l'écart est écrit.
- Pas de Flycast dans cette phase : un guide d'essai dans `docs/TODO-essais.md`.

Sources : quête de newserv, copie locale, jamais commitée.

Doc : `docs/dc/443-quete-q222.md`. Code : `ext/quest323/`, `tools/dc/quest323.py`, `tools/dc/quest216.py`,
`tools/dc/zone249.py`. Tests : `tests/test_quest323.py`.
