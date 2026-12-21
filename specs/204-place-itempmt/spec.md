# Spec: Phase 204 — Place pour l'ItemPMT

Doc : `docs/dc/322-place-itempmt.md`. Le tampon de l'ItemPMT passe de 0x7800 à 0x9800 (mot 8C15840C), avant les objets
hors zone et les mags (~1 500 octets estimés, 1 472 libres).

## Critères
1. Mot 8C15840C = 0x9800 ; l'ItemPMT tient dans le tampon (test `test_tampon_de_la_table`).
2. Tas libre mesuré au pire cas connu (Olga Flow forme 2), avant et après : 8 192 octets de moins, rien d'autre.
