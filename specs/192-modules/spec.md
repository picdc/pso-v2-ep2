# Spec: Phase 192 — Code des boss chargé à la demande

Ordre validé par l'utilisateur, relayé par la coordination (doc 21) : boss chargés à la demande, puis Olga Flow, puis Labo et
progression. Doc : `docs/dc/312-modules.md`.

## Changements par rapport à la proposition du doc 311
- Pas d'emplacement fixe de 64 Ko dans l'extension : le module va dans le tas, le temps de l'arène. Rien à figer pour Olga Flow.
- Le mécanisme est général (clé `modules` des manifestes) : il servira aux monstres des zones.

## Critères
1. Le code du Gal Gryphon, de Barba Ray et du Gol Dragon, avec leurs paramètres GC, sort de l'extension résidente.
2. Chaque boss est un fichier de `/PSO/EP2`, chargé à l'entrée de son arène, libéré à la sortie, après les objets et les modèles.
3. Module absent ou abîmé : pas de plantage ; le boss n'apparaît pas.
4. Le code résident n'appelle un module que par des relais. Il ne lit jamais une donnée de module : l'outil refuse.
5. Jeu libre, quêtes, mort du joueur, retour au titre, Ultimate, épisode 1 : comme avant.

## Hors périmètre
Monstres des zones en modules, Olga Flow, console.
