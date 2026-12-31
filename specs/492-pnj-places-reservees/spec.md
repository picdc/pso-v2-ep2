# 492 — PNJ équipiers : places réservées aux PNJ des quêtes

Suite de la phase 491 (doc 637). Décisions de l'utilisateur, relayées par la coordination :
1. table des places réservées par quête, tirée des scripts à la construction ;
2. recrutement pendant une quête hors ligne, sur les places libres ;
3. le guichet choisit la place (`$npc N P`) ; et un lot local corrige la lecture de newserv (0x7D place 3, 0x7C/0x7F/0xCE
   registres, `let` suivis, pas de données lues comme code, indéterminé → refuser) ;
4. message : « The team is full for this quest. », et ses équivalents dans les autres langues du jeu.

- [x] `tools/dc/pnj492.py` : inventaire des scripts (repris de l'outil d'étude), masque par numéro d'en-tête, table C,
      quêtes servies relues ou `SERVIES`, opcodes pour newserv.
- [x] Construction : la table est écrite avant le code (`zone154.BEFORE_CODE`, étape quête avancée), d'après le disque construit.
- [x] `ext/guichet406` : table `ext492_places`, place hors masque, menu pendant une quête hors ligne (8C1597A0), `$npc N P`,
      message en cinq langues.
- [x] newserv, branche locale `phase492-npc-slots` (partie de `release`, jamais poussée) : lecture corrigée, refus si indéterminé,
      nos opcodes dans `custom-quest-opcodes.json`, commande `find-quest-npc-slots`.
- [x] Tests : `tests/test_pnj492.py` (outil, qemu) ; banc `tests/jeu/places492.py`.
- [x] Mesures en Flycast strict, 1 joueur + 3 PNJ : QUEST05, 08, 23, 01, 04 hors ligne, q602 en ligne.
- [x] « Magnitude of Metal » (ancien plantage) et q602 en ligne rejoués avec le guichet.
- [x] Suite complète.
- [ ] Image commune i8 (master + 492) : à la demande de la coordination.

Résultat : `docs/dc/638-pnj-places-reservees.md`.
