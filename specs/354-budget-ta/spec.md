# Phase 354 — Les cartes de l'épisode 2 tiennent dans la zone du TA

Remède au doc 436 (§6), choisi par l'utilisateur.
- But : chaque étage de l'épisode 2, en jeu libre et en quête, sous 0x10F700 octets rangés à l'écran, avec 10 % de marge si possible.
- Moyens : distance de vue 800 (700 dans les Jungles Nord et Est), brouillard plein à cette distance, bandes recousues à la conversion.
- La construction refuse une carte qui voit plus loin que 800 (exception écrite : Vaisseau, 1500 comme le jeu d'origine).

Doc : `docs/dc/464-budget-ta.md`. Test : `tests/test_budget354.py`.
