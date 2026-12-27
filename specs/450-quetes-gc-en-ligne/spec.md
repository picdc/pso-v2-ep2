# Phase 450 — Les quêtes GC en ligne pour la V2.5 : étude

- Demande de l'utilisateur : que la V2.5 ait en ligne les mêmes quêtes que PSO Ep1&2 GC sur newserv. Cette phase ouvre le chantier.
- Étude seule : aucun changement du jeu ni du serveur. newserv lu à la tête 312b02db9 (`feature/dc-v25`), sans rien y écrire.
- Inventaire réel : les 140 quêtes GC en ligne passées par le traducteur et la chaîne des placements de l'image.
  Outil `tools/dc/quest450.py`, test `tests/test_quest450.py` (données inventées). Sorties hors du dépôt (`scratch/p450`).
- Rendu : verdict par quête (annexe), changements de newserv adresse par adresse, chaîne de production et de vérification, risques, lots.
- Règles : faits seulement de newserv (noms, adresses) ; aucun fichier de quête dans le dépôt.
- Contrôles : tests de l'outil ; suite complète.
- Doc : `docs/dc/590-quetes-gc-en-ligne-etude.md`.
