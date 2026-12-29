# 483 — Chaînes du Gouvernement en ligne, drapeaux sur le serveur et sur la VMU

Décisions de l'utilisateur (relayées par la coordination), suite du doc 628 :
1. Ouvrir peu à peu les chaînes du Gouvernement : Ep2 (q9421 à q9438) et Ep1 du GC (q9180 à q9188). Le reste reste ouvert.
2. Drapeaux gardés sur le serveur et sur la VMU : chargement automatique en OU dans newserv (branche locale depuis feature/dc-v25,
   jamais poussée) ; la 155 étendue (option B) côté jeu.
3. Collisions : d'abord gardées comme au GC, puis **renumérotées** (changement de décision : les drapeaux vont aussi sur la VMU).
   q9073 : 0x73 → 0x3E0 ; q9222 : 0x87 → 0x3E2, 0xD9 → 0x3E4.

- [x] Règles des conditions relues (faits) : disque GC, newserv GC et BB, scripts GC, notre guichet hors ligne du Labo.
- [x] Conditions dans les JSON servis (`quest452.CHAIN_483`) ; 25 JSON changent, aucun script.
- [x] `ext/progress483` : poses et effacements des scripts en ligne vers la fiche sauvée, hors défi et bataille ; coût mesuré.
- [x] newserv `phase483-ou` : chargement en OU, fiche du client adoptée.
- [x] Renumérotation (`quest216.FLAG_REMAP`) ; numéros libres contrôlés (`tools/dc/drapeaux483.py`, test).
- [x] Tests : `tests/test_quest483.py`, `tests/test_jeu_chaine483.py` (suite lente).
- [x] Fin ajoutée aux scripts Ep1 du GC (`quest452.END_483`, décision de l'utilisateur) ; contrôle `drapeaux483.check_fins`.
- [x] Essais Flycast : chaîne de trois quêtes, reconnexion, hors ligne, à deux, q9073, chaîne Ep1 du GC (q9180, q9181).
- [x] Mémoire et TA : inchangés (aucun script de la chaîne changé ; extension hors du tas).
- [x] Suite complète.

Résultat : `docs/dc/629-chaines-en-ligne.md`.
