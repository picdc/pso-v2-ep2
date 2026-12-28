# 467 — Quêtes de l'épisode 1 du doc 596 : service et bloquées

Demande : servir les quêtes de l'épisode 1 que la phase 456 a rendues traduisibles, sauf celles déjà servies. Banc à un joueur, puis
à deux pour un échantillon. Liste chiffrée des bloquées (classes d'objet, `get_player_room` en registre), sans rien poser dans le jeu.

- [x] Tri : celles qui ont un fichier DC d'origine sont déjà en ligne (verdict A du doc 590), non servies en double.
- [x] Classes absentes tolérées quand le GC ne les crée pas non plus, ou quand la fonction n'existe pas au DC.
- [x] `get_player_room` en registre par F8D6 (déjà dans l'image) ; récompense de q185 (étiquette 0x14 absente, comme 7-2).
- [x] 7 quêtes du Gouvernement servies ; les 36 déjà servies identiques à l'octet.
- [x] Banc à un joueur : 7 sur 7 finies ; à deux : q183 et q186.
- [x] Bloquée restante chiffrée : q180 (outil seul).

Résultat : `docs/dc/611-gouvernement-ep1.md`.
