# Spec: Phase 193 — Olga Flow

Ordre validé par l'utilisateur, relayé par la coordination (doc 21) : boss en modules (192), puis Olga Flow, puis Labo et
progression. Doc : `docs/dc/313-olga-flow.md` (lots : 313a forme 1, 313b forme 2, 313c démos).

## Critères
1. Jeu libre de l'épisode 2 : l'étage 0xD est l'arène d'Olga Flow (carte GC map_boss06, variante 18 de la zone 0x12),
   avec les placements du GC. On y va par le téléporteur de fin de la Côte ; la sortie mène en ville.
2. Le combat suit le contrôleur du GC (type 0xCA) : attente, démo d'entrée, forme 1 dans le tube, démo, passage dans la
   seconde salle sous un voile noir, démo, forme 2, démo de fin, récompenses.
3. Stats GC des quatre difficultés pour les deux formes ; aucune modification du BattleParam de l'épisode 1.
4. Code du boss en module (ZONE193_CODE), chargé à l'entrée, libéré à la sortie. Modèle coupé en deux fichiers, un par forme.
5. Mémoire : pas de manque de tas pendant le combat, Ultimate compris. Sons sous la limite AICA.
6. Phases 190 à 192 inchangées : leurs outils construisent la même image qu'avant.

## Hors périmètre
Fin de l'épisode (TObjOnlineEnding, état 8), TBoss6Thanks, objets au sol déplacés vers la seconde salle, en ligne, quêtes,
fonds marins, console.
