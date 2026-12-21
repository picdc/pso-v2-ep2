# Phase 218 — Quêtes du Labo, série 7

_2026-12-21. Doc : docs/dc/336-quetes-labo-3.md. Suite de la phase 217 (doc 335)._

## But

Mettre au comptoir du Labo les cinq quêtes 7-1 à 7-5 (q431 à q435), avec Gal Gryphon, et relire les récompenses des séries
5 à 8 contre l'ItemPMT du DC.

## Exigences

1. `tools/dc/zone218.py` reprend `zone217.py` ; traducteur `quest216.py` étendu.
2. Clés de la jungle : la série 7 attend les drapeaux 0x46..0x48 ; le bouton DC (phase 163) pose un interrupteur d'étage.
   Lever l'écart dans la traduction.
3. Gal Gryphon : arène de la 7-5 et sortie vers le Labo.
4. 7-2 : étiquette 0x14 absente (défaut d'origine), réparée.
5. Récompenses : codes GC -> DC ; relues dans l'image (présence dans l'ItemPMT, nom du GC) ; un test échoue si une
   récompense manque.
6. Menu en chaîne prolongé (0x213 + 2k). Image : « contrôle : OK » ; quêtes relues conformes. Tests : `tests/test_zone218.py`.
