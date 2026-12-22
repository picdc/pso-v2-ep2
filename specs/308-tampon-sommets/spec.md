# Phase 308 — Côte de nuit : le tampon de sommets déborde

Demande : coordination (défaut trouvé par la session Objets).
- Cause exacte : quelle liste dépasse, de combien.
- Une limite sur tout ce qui écrit dans le tampon. Une bande qui ne tient pas est sautée, jamais écrite hors du bloc.
- Test, et essai au point exact (q216, étage 0x10 variante 27, (-1575,4, 10, -341,3), angle 0x4000) : tas sain, interface visible.
- Balayage des cartes lourdes de la zone 0x12, jeu libre et quête, plusieurs angles.

Doc : `docs/dc/428-tampon-sommets.md`. Code : `ext/zone161/tampon308.cpp`, `ext/zone161/core.json`. Test : `tests/test_tampon308.py`.
