# Phase 452 — Les quêtes traduites servies par newserv (lot 2 du doc 590)

- Demande de l'utilisateur : servir depuis newserv, à la V2.5 seulement, les 23 quêtes GC traduites de l'image (q201, q216, q239,
  q494, q222, q421 à q438) et q124 (verdict C).
- Outil `tools/dc/quest452.py`, qui généralise `quest416.served` : fichiers `q<9000+n>-dc-<l>.bind`, `q<9000+n>-dc.datd`,
  `q<9000+n>.json` (`ClientCustomizationOnly`, `Joinable` faux, `AvailableIf` du GC), dans le dossier de la quête GC.
- Les 23 quêtes de l'image : octets lus dans l'image construite (même quête au serveur et au disque). q124 : traduite par quest216,
  placements du GC à l'octet, classes contrôlées.
- Sortie : le `system/quests` d'un serveur d'essai sous `scratch/` ; refusée dans un dépôt git. Jamais de fichier de quête commité.
- Contrôles : relecture de chaque fichier servi (opcodes, étiquettes, étages du .dat désignés, octet de langue) ; relecture par newserv
  (`disassemble-quest-script --dc-v2`) ; index du serveur sans erreur ; tests `tests/test_quest452.py` sur données inventées.
- Doc : `docs/dc/592-quetes-servies.md`.
