# Phase 419 — Descellement de SEALED J-SWORD

Demande de l'utilisateur (2026-12-24), relayée par la coordination. Écarté jusqu'ici pour le format d'objet (doc 410 §4.4).

1. Relever la règle du GC : compteur, seuil, arme obtenue.
2. Loger le compteur dans l'objet, comme au GC, sans changer la sauvegarde ni le réseau.
3. « Use » au seuil : l'arme scellée devient l'arme descellée.
4. newserv : le même format ; branche locale seulement.

Conditions : quêtes de l'image identiques à l'octet, suite verte, TODO-essais, essai en jeu avec de vraies victimes.
Doc : `docs/dc/519-descellement.md`. Tests : `tests/test_descelle419.py`, `tests/jeu/descelle419.py`.
