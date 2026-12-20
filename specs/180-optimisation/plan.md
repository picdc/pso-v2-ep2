# Phase 180 — Plan : accélérer le jeu, sans rien casser

_2026-12-20. Demande de l'utilisateur : optimiser le jeu décompilé, surtout quand il ralentit avec des PNJ et beaucoup de
monstres, avec une batterie de tests de non-régression. Plan seulement : aucune optimisation n'est faite._

## 1. Ce que j'ai mesuré

Le jeu vise **30 images par seconde** : il a 33,3 ms par image. Il chronomètre déjà sa logique (`main_task` +0x1C) et son
rendu (+0x1E), en microsecondes.

**Flycast, Forêt 1, en ligne, Hard** (temps médians, en ms) :

| Scène | Logique | Rendu |
|---|---:|---:|
| Ville, 0 PNJ | 1,1 | 6,4 |
| Ville, 3 PNJ | 1,6 | **10,7** |
| Forêt, 3 monstres, 0 PNJ | 1,5 | 3,7 |
| Forêt, 3 monstres, 3 PNJ | **2,8** | 4,4 |

- Un PNJ **visible** en ville ajoute environ 1,4 ms de rendu.
- Un PNJ près des monstres ajoute environ 0,4 ms de logique. Trois PNJ la doublent presque.

**Profil par fonction** (interpréteur du banc, caches simulés ; vidage en Grottes avec un PNJ) :

| Où | Part |
|---|---|
| Rendu : dessin des modèles et de leurs animations (joueurs, monstres) | la plus grosse part |
| Rendu : décor (`TScene_render`) | 21 % du rendu, 40 % en Forêt |
| Logique : recherche du sol (8C011B94), 6 appels par image | **24 %** de la logique |
| Logique : rayon contre les murs (8C011960), 4 appels | 11 % seul, 16 % avec ce qu'il appelle |

Le rendu coûte environ trois fois plus que la logique. Accélérer seulement l'IA ou les collisions ne suffira donc pas.

Piste notée en Forêt : 12 % du rendu sert à recalculer le squelette de 3 personnages (`player_update_node_matrices`).
Il reste à voir si on peut l'éviter quand ils sont hors de l'écran.

### Ce que ces mesures ne disent pas

- **Je n'ai pas reproduit le ralentissement.** Ma scène n'a que 3 monstres et prend 7 ms sur 33.
- Flycast compte mal les caches et la puce graphique. Les temps d'une vraie console seront plus longs.
- Donc **je ne sais pas encore si le processeur ou la puce graphique est en cause**. Le lot 1 sert à ça.
- D'anciens vidages montrent 30 à 65 ms de rendu. La cause est inconnue. Le compteur du jeu déborde à 65 ms.
- Ces vidages viennent d'un serveur avec patchs. Deux d'entre eux bloquent la logique sur le banc.

## 2. La règle pour les optimisations

Trois niveaux, du plus sûr au plus visible. Chaque optimisation est un patch séparé, qu'on peut éteindre.

| Niveau | Ce qui change | Preuve demandée |
|---|---|---|
| **A. Même résultat, plus vite** | rien | mémoire et appels identiques, au bit près |
| **B. Moins de travail inutile** | rien de visible ni de jouable | logique identique ; image identique |
| **C. Compromis** | un détail visuel | logique identique ; **ton accord** au vu de photos |

Interdit à tous les niveaux : changer les dégâts, les tirages au hasard, l'ordre des tâches, les positions ou ce qui part
sur le réseau. Une console optimisée doit rester jouable avec une console d'origine.

## 3. Les tests de non-régression

Déjà là (phase 160) : comparaison de 14 401 fonctions à l'original, 169 invariants, 336 tests, jeu piloté dans Flycast.
Il manque la durée, les scènes chargées et l'image. À ajouter :

| | Test | Ce qu'il attrape |
|---|---|---|
| **T1** | **Scènes de référence** : vidages faits avec le code d'origine. 0 à 3 PNJ × peu ou beaucoup de monstres, 4 zones, un boss | un défaut qui n'apparaît qu'en scène chargée |
| **T2** | **Jumeaux** : original et version optimisée jouent la même scène, mêmes boutons, 600 images. On compare la mémoire du jeu à chaque image | toute dérive : position, PV, hasard, IA |
| **T3** | **Fonction contre fonction** : des millions d'entrées tirées des scènes, plus les cas limites (bord de triangle, sols superposés, valeurs non numériques) | une fonction réécrite presque juste |
| **T4** | **Même dessin** : la liste envoyée à la puce graphique est comparée (niveau A), ou la photo (B et C) | un objet oublié, un clignotement |
| **T5** | **Budget de temps** : coût de chaque scène noté dans un fichier. L'échec tombe si une scène ralentit de plus de 2 % | une optimisation qui ralentit ailleurs |
| **T6** | **Réseau** : deux consoles, une optimisée et une d'origine, dans la même partie | une désynchronisation |
| **T7** | **Endurance** : 30 minutes de jeu, tas et nombre d'objets suivis | une fuite, un plantage tardif |
| **T8** | **Mutations** : j'abîme exprès le code optimisé ; les tests doivent le voir | des tests trop faibles |

Le banc est déterministe : T2 et T5 donnent toujours le même résultat. T5 compte des cycles **simulés**, donc il compare
deux versions entre elles. Il ne donne pas le temps réel d'une console.

Un bogue d'origine reste un bogue d'origine. Exemple : la recherche du sol rend le dernier sol de la liste, pas le plus
proche. La version rapide doit faire pareil.

## 4. Les pistes, à confirmer par le lot 1

| | Piste | Niveau | Aide si le coupable est |
|---|---|---|---|
| O1 | Recherche du sol et des murs : écarter plus tôt les triangles trop loin, données rangées pour le cache | A | la logique |
| O2 | Ne pas refaire deux fois la même recherche de sol dans une image | A | la logique |
| O3 | IA des PNJ et choix de cible : ne plus recalculer les mêmes distances | A | la logique |
| O4 | PNJ et monstres hors de l'écran : ne pas calculer un squelette dont personne ne se sert | B | le rendu |
| O5 | Placer en mémoire les fonctions les plus appelées pour qu'elles ne se chassent plus du cache | A | les deux |
| O6 | Personnages lointains : animation une image sur deux | C | le rendu |
| O7 | Moins de particules et d'effets quand la scène est chargée | C | la puce graphique |

Le dessin lui-même passe par la bibliothèque Ninja de Sega, déjà écrite avec soin. Je compte gagner en l'appelant
moins, pas en la réécrivant.

Je ne promets aucun chiffre. Une borne utile : dans la scène des Grottes, supprimer **toute** la recherche du sol ne
gagnerait qu'environ 6 % du temps total.

## 5. Les lots

| Lot | Contenu | Fini quand |
|---|---|---|
| **1. Trouver le coupable** | Reproduire le ralentissement (3 PNJ, grosse vague). Petit patch qui affiche à l'écran les temps de logique, de rendu et les images perdues, pour ta console | on sait si c'est la logique, le rendu ou la puce graphique |
| **2. Profileur et scènes** | Mettre le profileur au propre dans `tests/`, faire les vidages de T1 | chaque scène a son profil, reproductible |
| **3. Filet** | T2, T3, T5, T8 | l'original passe, les versions abîmées sont refusées |
| **4. Première optimisation** | La piste la plus rentable de niveau A, seule, de bout en bout | gain mesuré, tous les tests passent |
| **5. La suite** | Une piste par lot, dans l'ordre des gains mesurés ; T4 avant O4, T6 et T7 avant la livraison | arrêt quand le gain ne vaut plus le risque |
| **6. Compromis** | O6 et O7, seulement si besoin et avec ton accord | tu choisis |

Aucune optimisation ne commence avant la fin du lot 3.

Livraison : un GDI avec les options au choix, et un patch newserv si le code tient dans la zone libre (docs/dc/290 §5).

## 6. Décisions et risques

- **Décidé par l'utilisateur (2026-12-20)** : le jeu ralentit sur une **vraie Dreamcast**. Les compromis visuels sont permis,
  mais on cherche d'abord dans le code, compilateur plus récent compris.
- Lot 1 (docs/dc/300) : le compilateur seul gagne 1 % de la logique ; réécrire le test des murs, 5 à 7 %.
- Si la puce graphique est en cause, les pistes O1 à O3 n'apporteront presque rien.
- Place : la zone libre est petite. Au-delà, il faut l'extension (docs/dc/247), qui prend de la mémoire.
- Les monstres ajoutés par l'autre chantier coûtent plus cher que ceux d'origine ? Non mesuré. Les scènes de référence
  n'utilisent que le jeu d'origine.

Brouillons : `pso/scratch/p171/` (`prof.py`, `mesure.py`, `mesure.json`, profils).
