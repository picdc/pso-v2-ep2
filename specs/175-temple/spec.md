# Spec: Phase 175 — Le Temple (Alpha et Beta)

Suite des intégrations de l'épisode II (« De manière générale continue les intégrations sans m'attendre »).

## Constat
- Parcours : `map_ruins01_00`, `_01`, `map_ruins02_00`, `_01` (versions hors ligne, `gsl_set_*.gsl`), 79 à 88 ennemis chacun.
- **Ennemis : tous déjà dans la Ver.2** : Hildebear, Rag Rappy, Monest, Grass Assassin, Poison Lily, Dark Belra, Dimenian.
  Ils sont dans les tables d'autres zones : il faut les entrées de création et les ressources.
- **Objets : 24 types sur 27 ont une classe dans la Ver.2.** 0x27 (repère du radar) est dans `ext/zone169`.
  À écrire : **0x1AB `TODoorFourLightRuins`** (2 ou 3 par parcours). 0x229 (capsule, 3 par parcours) : non portée, retirée.

## Critères
1. Les quatre parcours se jouent hors ligne de l'arrivée à la sortie, avec les cartes, textures et lumière du GC.
2. Les ennemis et les vagues sont ceux du GC. Aucun modèle vide.
3. Portes, lampes, clés et pièges fonctionnent. La porte à quatre lampes s'ouvre.
4. La mémoire suffit avec l'extension ; les zones et boss déjà faits marchent toujours.
5. La sortie de Beta peut mener à Barba Ray.

## Hors périmètre
Objets rares du Temple (`docs/16-butin-temple.md`), capsule 0x229, mode en ligne, console.
