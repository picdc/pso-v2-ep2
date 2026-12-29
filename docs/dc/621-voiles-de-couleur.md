# 621 : voiles de couleur (F92D du GC, F8F3 ici) — en cours

Phase 449. Brouillon : les mesures du TA ne sont pas faites.

- F92D (801E7C2C) prend cinq registres : rouge, vert, bleu, alpha, durée en images. Le voile part de la couleur affichée, et reste
  jusqu'au suivant. Il revient à zéro à chaque changement d'étage. Il est dessiné avant les fenêtres : l'affichage du joueur, la carte
  et les dialogues restent devant.
- `ext/voile449` fait de même. Vu en jeu dans Flycast (image i449b) : nuit, rouge, blanc, noir, rose.
- Au premier essai (i449a), le voile ne se voyait pas : le tampon des noms de textures de la phase 422 débordait sur ses constantes.
  Correctif à part, phase 449a (doc [532](532-ecrans-titre-creation.md), §9), avec la liste des images touchées.
- 23 quêtes servies changent de script : q141, q147, q184, q201, q203, q207, q211, q216, q219, q220, q222, q229, q230, q232, q236, q237,
  q239, q438, q494, q497, q498, q499, q500. Aucun `.dat` ne change. q204 garde son voile retiré.

Reste : TA et mémoire (q232, q230, q494, un joueur et trois PNJ), photos DC et GC, suite complète.
