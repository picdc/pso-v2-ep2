# Phase 340 — Mesures du TA avec les bons placements

- But : refaire les mesures à quatre des étages à deux variantes, carte **et** placements imposés ensemble. Défaut trouvé au doc 499.
- Outil commité : `tests/jeu/ta340.py` (sonde de la phase 316, points tirés de l'image, contrôle des placements chargés, balayage fin).
- Tout étage au-dessus de 0,9 est ramené sous 0,9. Jungle Est : 0,961 au plus, sans perte visible.
- Tenu : tas > 150 Ko, quêtes identiques à l'octet, suite verte. Doc : `docs/dc/520-mesures-variantes.md`.
