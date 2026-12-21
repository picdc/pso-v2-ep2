# Phase 217 — Quêtes du Labo, séries 5 et 6

_2026-12-21. Doc : docs/dc/335-quetes-labo-2.md. Suite de la phase 216 (doc 334) ; cartes _02 de la phase 233 (doc 353)._

## But

Mettre au comptoir du Labo les dix quêtes des séries 5 et 6 (5-1 à 6-5, q421 à q430), traduites du GC, avec Barba Ray et
le Gol Dragon, et corriger la question sans choix vue dans Flycast sur la 5-1.

## Exigences

1. Un seul traducteur (`tools/dc/quest216.py`, étendu) ; `tools/dc/zone217.py` reprend `zone216.py` et construit les dix
   quêtes par une même chaîne (5-1 comprise).
2. Question avant un choix : bulle (`message` 50, `message_end` 5C, `list` 51), comme les quêtes du disque.
3. Étage 15 du GC -> 0x10 au DC (Gol Dragon), partout où le script nomme un étage ; placements des arènes.
4. Cartes _02 : 5-3 aux variantes 23 et 24, 6-3 aux variantes 25 et 26 ; placements de la quête.
5. Causes des refus levées : variantes _02, `unfreeze_enemies` (et le gel), `scroll_text`, `particle`, défauts d'origine
   relevés (5-3 : étiquette absente ; 6-4 : registre sans valeur).
6. Menu : 5-1 toujours ; chaque quête demande le drapeau de fin de la précédente (0x213 + 2k).
7. Aucun mot de talon de plus (256 au plus).
8. Image : « contrôle : OK » ; les dix quêtes relues conformes. Tests : `tests/test_zone217.py`.

## Hors de cette phase

Séries 7 et 8 (phases 218, 219). Modèle de la capsule du Labo (remplacée par le terminal `TObjComputer`). Texte défilant non
bloquant. L'essai dans Flycast (fait par l'utilisateur).
