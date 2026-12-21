# Spec: Phase 202 — Butin de l'épisode 2

Les ennemis et les caisses des zones de l'épisode 2 lâchent selon les tables GC de l'épisode 2 (ItemPTl*, ItemRTl*).
Doc : `docs/dc/320-butin-ep2.md`.

## Limites (session de coordination)
1. Seulement les tables de l'épisode 2. Celles de l'épisode 1 restent celles du DC (chantier « stats Ultimate 1&2 », doc 21 §5).
2. La zone de butin par étage (item_drop_resolve_area, phase 190) n'est pas touchée.
3. Format réutilisable par newserv : rt_index et zone comme sur GC.
4. rt_index GC posés par cette phase dans les ennemis déjà dans master (154 à 192) ; pas dans ext/enemy193 ni ext/arena193.

## Critères
1. ITEMPT.AFS et ITEMRT.AFS : 80 entrées, même taille de fichier, les 40 du DC à l'octet.
2. Entrées 40 à 79 : taux, genres, mesetas, outils, techniques… du GC ; valeurs de bonus du DC ; rares en codes DC,
   sauf trois objets absents de la Ver.2 (FATSIA, Parasitic gene "Flow", Christmas Present), retirés.
3. Partie d'épisode 2 (quest_floor_maps_active 2 ou 3) : entrée + 40 ; sinon l'entrée d'origine. Recharge à l'entrée d'une
   zone si le mode a changé.
4. rt jusqu'à 0x63 admis par le tirage d'ennemi.
5. Flycast : un ennemi Ep2 lâche selon la table GC ; un ennemi Ep1 en partie Ep1 lâche comme avant.
