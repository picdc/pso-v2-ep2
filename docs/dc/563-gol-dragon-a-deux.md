# 563 — Le Gol Dragon à deux en ligne (phase 365)

_2026-12-26. Étape 5 du doc [544](544-ep2-plusieurs-humains.md), premier boss. **Extension : 32 octets, il reste 25 472 octets. Un mot du jeu
changé** (8C2F9160). Le reste est dans le module de l'arène, `ZONE174_CODE`. Aucun fichier de disque en plus, serveur inchangé._

> **Pas d'image des phases 365 ou 366 pour jouer les boss à plusieurs** : le chef qui sort de l'arène et revient soigne le boss. Corrigé en phase 366b (doc [564](564-barba-ray-a-deux.md) §8).

## 1. Principe

Avant, chaque console jouait son propre boss (doc [288](288-gol-dragon.md)). Maintenant le chef de l'étage choisit chaque action et l'envoie, comme pour
le Dragon de l'épisode 1. L'autre console la joue. Les coups des joueurs passent déjà par le jeu (6x0A).

- **Chef** : `boss_is_floor_leader`, relu à chaque image (depuis la phase 366b, celui qui mène garde le rôle : doc 564 §8). S'il part, un autre joueur de l'arène prend la suite sans rien de spécial : il regarde les mêmes
  conditions de fin d'action sur son propre boss.
- **Hors ligne** : la console est toujours chef, rien n'est envoyé.

## 2. Le paquet

Le GC utilise 6xA8, absent de la V2. Le paquet 6x12 du Dragon ne va pas : newserv refuse tout autre monstre que le Dragon. **6x19** (Dark Falz) convient :
16 octets, que le serveur relaie sans lire. Dark Falz et un boss de l'épisode 2 ne sont jamais dans la même arène.

| Octets | Contenu | Dans le 6xA8 du GC |
|---|---|---|
| 4 | phase | oui |
| 5 | élément (feu, glace, foudre), numéro du chef (phase 366b), cible | sauf le chef |
| 6 | rang dans le script | oui |
| 7 | graine de hasard : place des copies, tirs du barrage | non |
| 8 à 10 | point visé, 12 bits par axe | oui |
| 11 à 13 | position du boss, 12 bits par axe | non |
| 14, 15 | orientation | non |

La graine, la position et l'orientation bornent l'écart. Sans l'orientation, l'essai hors jeu trouvait 76 unités d'écart ; avec elle, 2.

Le relais `ext365_6x19` est résident (`ext/zone190`). Le boss s'y branche à sa création (`ext365_boss_net`) et s'en retire à la fin. Les trois
autres boss pourront s'en servir.

## 3. Arriver en plein combat

- **Points de vie.** L'arrivant crée un boss neuf. Son premier coup envoyait son propre total de dégâts, et **soignait le boss de 2 161 points** (vu).
  Le Dragon de l'épisode 1 remet aussi ses dégâts à zéro à la création (lu dans le code). Correction : à chaque action, le chef renvoie aussi le total des
  dégâts (`enemy_send_state_6x0A`).
- **Copies.** Une copie née avant son arrivée est créée chez lui à la première action qu'elle fait.

## 4. Essais en jeu

`tests/jeu/gol365.py`, deux consoles Flycast et newserv local, difficulté Hard (5 900 PV). Chaque action de chaque dragon est notée à l'image près
sur les deux consoles, puis les deux suites sont comparées.

| Cas | Attaque | Actions communes comparées | Écarts | Distance au plus | Boss vaincu |
|---|---:|---:|---|---:|---|
| Entrée ensemble | 6000 | 25 | aucun | 3,7 | les deux |
| Entrée ensemble | 1300 | 37 | aucun | 3,7 | les deux |
| B entre dans l'arène en plein combat | 1300 | 20 | aucun | 28, à la première action seulement | les deux |
| B rejoint la partie en plein combat | 1300 | 26 | aucun | 2,7 | les deux |
| A, le chef, rentre en ville | 1300 | 13 avant son départ | aucun | 0,4 | B seul le finit ; A reçoit le drapeau |
| A, le chef, s'éteint | 1300 | 12 avant | aucun | 0,3 | B seul le finit |
| Seul, hors ligne, Ultimate, deux copies | 6000 | – | – | – | oui |

- « Error » ou « Ignored error » au serveur : **0** dans tous les cas.
- Deux actions très courtes (6 images au plus) n'ont été vues que chez A : B a lu deux paquets à la même image. La suite reste la même.
- Points de vie : jusqu'à une trentaine de points de différence pendant quelques secondes, quand les deux frappent en même temps. Le coup suivant remet
  d'accord.
- Butin : les deux joueurs voient les mêmes objets au sol (photo).

Hors jeu : cas 42 à 47 de `selftest_goldragon.cpp` (le même combat chez le chef puis chez l'autre, sans retard, avec retard, arrivée tardive), cinq
mutations, `test_boss_en_ligne` dans `tests/test_zone190.py`.

## 5. Mémoire

| Mesure | Refus | Creux du tas | Plus grand bloc |
|---|---:|---:|---:|
| Arène, A à son entrée | 0 | 1 155 520 | 1 155 520 |
| Arène, A en combat, B entrant | 0 | 1 178 912 | 1 177 632 |
| Arène, B à son entrée | 0 | 1 155 200 | 1 155 200 |
| Banc 343, 11:21:0 | 0 | 110 272 | 105 504 |
| Banc 343, 7:4:0 | 0 | 338 208 | 309 856 |

## 6. Pas vérifié

- La fluidité et les délais d'un vrai modem ; la console.
- Les coups reçus : l'essai garde les joueurs en vie.
- Ultimate à deux, avec deux copies ; trois et quatre joueurs (étape 6).
- Le creux au moment exact où B rejoint la partie depuis le salon, pendant ce combat.
