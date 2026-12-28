# 465 — Sortie de quête : opcode F8EA

Demande : voie B du doc 607, choisie par l'utilisateur. Un opcode neuf pointe sur `sub6x73_handler` (8C2087E0), avec le
décodeur sans argument 8C16C6F0. Deux mots de table, 0 octet d'extension. `qexit` du GC devient cet opcode dans les quêtes
servies ; les quêtes du Labo de l'image gardent `77`.

- [x] Entrée F8EA libre dans la ROM (deux mots à 0) et dans les manifestes et outils.
- [x] Manifeste `ext/quest465/ext.json` (deux mots, valeurs attendues 0) ; image reconstruite, contrôle OK.
- [x] Outil : `quest216.QEXIT` vaut 77 par défaut ; `quest452.served()` passe à F8EA ; quêtes de l'image refaites seulement
      si la reconstruction avec 77 est égale à l'octet.
- [x] Comparaison à l'instruction avec un service témoin (77) : seuls les sites de `qexit` changent.
- [x] Essais en ligne à un et à deux, refus, quête hors ligne du Labo inchangée.
- [x] q141 : cause de la guichetière jamais visée.

Résultat : `docs/dc/609-opcode-sortie.md`.
