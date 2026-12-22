# Phase 316 — Budget de la zone de paramètres du TA

Demande : coordination (question de l'utilisateur sur la taille de la Jungle Est, « est-ce que la Dreamcast sait gérer ça ? »).
- Base « connue bonne » : jeu d'origine (CDI de l'Enhancement Pack, sans mod), cartes les plus lourdes, centre des sections, 8 angles.
- Pic envoyé et volume rangé estimé (en-têtes, sommets, découpe des bandes, polygones hors écran écartés), par liste.
- Même mesure pour les zones Ep2 importées, la Côte de nuit, et les étages des quêtes si faisable.
- Tableau par étage : envoyé, rangé, rapports à 0x10F700, à 0x14F700 et au pic du jeu d'origine.
- Témoin pour console : option `--temoin-ta`, désactivée par défaut ; test : sans l'option, rien ne change.
- Pas de correction des cartes : remèdes chiffrés seulement.

Doc : `docs/dc/436-budget-ta.md`. Code : `ext/temoin316/`, `tools/dc/temoin316.py`, `tools/dc/image260.py`.
Test : `tests/test_temoin316.py`. Sonde de mesure (hors dépôt) : `../scratch/p316/sonde/`, `../scratch/p316/mesure316.py`.
