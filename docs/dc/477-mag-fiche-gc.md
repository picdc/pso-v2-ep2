# 477 — Couleur du mag dans la fiche recopiée du GC (phase 377)

_2026-12-23. Point 7 du test global (phase 390, doc 480)._

**La cause est l'outil de banc, pas le jeu.** `tools/fiche_gc_dc.py` recopiait la fin des données d'un mag telle quelle. Les deux
consoles ne la rangent pas pareil.

| Valeur | GC | DC (lu par 8C1C924C, écrit par 8C1C92F8) |
|---|---|---|
| Synchro | données 2, octet 0 | données 2, bits 16 à 30 |
| QI | données 2, octet 1 | données 2, bits 0 à 15 |
| Photon blasts | données 2, octet 2 (trois bits) | bit 31 des données 2, bit haut de DEF, bit haut de POW |
| Couleur | données 2, octet 3 | bit bas de DEF, POW, DEX, MIND |

- Mag de Tali au GC : `28 00 00 03`, synchro 40, couleur 3 (vert). Le DC y lisait QI 40, synchro 768, couleur 0 (rouge).
- La synchro et le QI étaient donc faux aussi : à savoir pour les anciens relevés de banc faits avec un mag recopié.
- Correction : `mag_dc`, dans l'outil. Aucun octet du jeu ne change.
- Le DC a dix couleurs (0 à 9). Au-delà, il prend la couleur du costume.
- Flycast, même fiche avant et après : rouge, puis vert.
- `tests/test_fiche220.py` : relecture du mag comme le fait le DC.
