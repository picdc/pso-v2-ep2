# 491 — PNJ équipiers et PNJ des quêtes : places dans l'équipe (étude)

Demande de l'utilisateur (relayée par la coordination) : préparer l'usage des PNJ équipiers dans les quêtes, hors ligne et en ligne.
Savoir, quête par quête, si un PNJ de la quête prend une place de l'équipe, et si oui la laisser libre au recrutement. Vérifier
l'ExpShare en jeu. Étude d'abord : aucun code sans accord.

- [x] Opcodes DC qui créent un PNJ, et leur place (code d'origine).
- [x] Inventaire des 53 scripts du disque et des 160 quêtes DC servies (outil d'étude, hors dépôt).
- [x] Recrutement actuel, hors ligne et en ligne ; règle de newserv relue et rejouée.
- [x] Conflits essayés en Flycast strict : recrue sur PNJ parlant (plantage), PNJ de quête sur recrue (deux IA).
- [x] Proposition : table des places réservées dans le guichet ; coût ; règle mémoire.
- [x] ExpShare en Flycast strict, en jeu libre et en quête.
- [ ] Décisions de l'utilisateur (doc 637 §8), puis implémentation.

Résultat : `docs/dc/637-pnj-places-quetes.md`.
