# 446 — Les opcodes du GC absents du DC, pour les quêtes E

Demande : session de coordination, 2026-12-28. Doc : `docs/dc/610-opcodes-gc.md`. Suite des docs 590 (lot 6) et 596.

- Pour chaque opcode : son effet au GC, les quêtes, son coût. Accord : 1,2 à 1,6 Ko d'extension.
- Quêtes visées : q087, q127, q202, q203, q207, q211, q229, q230, q232, q235, q236, q488.
- Même traducteur, opcodes neufs à la suite (F8EB à F8F2 ; F8EA est à la phase 465). Les quêtes déjà traduites ne changent pas.
- Chaque quête débloquée passe la chaîne, puis le banc `quete453.py` à une et deux consoles. Liste à servir donnée à la coordination.
- newserv : aucun commit, jamais poussé. Fichiers de quête hors dépôt.
- Bancs : les règles d'écart de `quatre444` (total copié par l'arrivant, drapeaux du 6x0A) passent dans `quatre370`.
- Une perte visible n'est pas décidée ici : options écrites, l'utilisateur tranche.
