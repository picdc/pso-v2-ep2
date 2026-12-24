# 535 — Bancs d'essai plus solides (phase 425)

_2026-12-24. Outils d'essai seulement : aucun code de jeu changé._

## 1. Deux suites en parallèle

Trois causes, pas une :

| Cause | Effet |
|---|---|
| Écran :97 écrit en dur (`test_jeu_pilote`, et :98, :99 dans `multi.py`) | la deuxième suite s'arrête : « écran déjà pris » |
| Le pilote regardait `/tmp/.X11-unix`, puis lançait Xvfb sans vérifier son départ | deux essais lancés ensemble partagent un écran ; photos de l'un dans l'autre |
| Même nom de partie (`test`, `test-boss`…) | la deuxième suite **efface le dossier** de la première, en cours de jeu |

La réponse, dans `tests/jeu/pilote.py` :

- `ouvrir_ecran()` : Xvfb prend l'écran lui-même, d'un coup, et dit quand il est prêt (`-displayfd`). S'il échoue, on passe au suivant.
  Écrans :100 à :139, loin de ceux des sessions (:93 à :99, :141 à :159).
- `prendre_dossier()` : un verrou (`flock`) par nom de partie, gardé jusqu'à la fin du processus, car des essais relisent la carte mémoire
  après la partie. Si le nom est pris : `nom~2`, `nom~3`…
- `Partie(..., ecran=None)`, nouveau réglage par défaut : tout est choisi d'office. Avec un numéro, rien n'est deviné : si l'écran
  **ou le nom** est pris, l'essai s'arrête et le dit. Avant, un nom repris effaçait l'autre partie sans rien dire.
- Une `Partie` qui échoue à son départ rend son écran et ses processus.

`test_jeu_pilote` et `multi.py` ne fixent plus d'écran. Les autres outils gardent leur `--ecran`.

## 2. Mutations de Gol Dragon

- La limite de 120 s porte sur **un** passage de qemu, pas sur le test (111 s pour seize mutations).
- Quinze mutations prennent 1,6 à 7,4 s. Une seule prend 49,5 s : `PH_FLY_OUT` remplacé, le combat ne finit plus. Sur une machine chargée,
  elle dépassait 120 s.
- La limite compte maintenant le **temps de processeur** (`ulimit -t`), qui dépend peu de la charge : 20 s par mutation, 120 s ailleurs.
  Une mutation qui ne finit pas est vue : c'est bien un défaut. Test : 87 s au lieu de 111.
- Même limite pour Barba Ray (`enemy173.py`), écrit pareil.

## 3. Vérifié

- `tests/test_pilote425.py`, sans Flycast : six processus lancés ensemble prennent six écrans et six dossiers ; un écran ou un nom pris
  est refusé, puis rendu.
- `test_jeu_pilote` en entier, écrans libres : 10 essais, 0 échec, 0 erreur. Aucun écran laissé ouvert.

## 4. Pas fait

- Deux `test_jeu_pilote` réels en même temps : la consigne est d'un seul Flycast à la fois.
- `dolphin.py` : même faiblesse pour l'écran, mais son verrou n'autorise déjà qu'un Dolphin par dossier. Non touché.
- Si l'essai est tué (`kill -9`), son Xvfb peut rester ouvert, comme avant. L'écran est alors sauté.

## Suite : le verrou d'écran (phase 425b)

Défaut de la première version : avec `-displayfd`, Xvfb **ne pose pas** `/tmp/.Xn-lock`. Deux Xvfb du même espace réseau se refusent
bien le même numéro. Mais un Xvfb lancé sous `unshare -rn` ne voit pas l'autre : il remplace son fichier `/tmp/.X11-unix/Xn`, puis
l'efface en s'arrêtant. Flycast tourne toujours isolé et n'a que ce fichier pour joindre son écran : « SDL: Initialization failed! ».

- Reproduit avec Xvfb seul, d'un espace réseau à l'autre. Dans le même espace : 0 fois sur 150 arrêts et démarrages croisés.
- Le lien avec l'échec de `test_a_deux` du 24 décembre est probable, pas prouvé : on ne sait pas quel autre essai tenait l'écran.
- Correction : un verrou (`flock`) par écran dans `/tmp/.pso-ecrans/`, commun à toute la machine, gardé jusqu'à l'arrêt de Xvfb. Un
  écran où un serveur X répond déjà est sauté, même sans notre verrou.
- `test_pilote425` : un processus sur deux est maintenant isolé, et chaque écran doit rester joignable par son fichier.
- Mesure, quatre essais voisins qui ouvrent et ferment des écrans : **0 faute sur 200** si tous ont le verrou, **7 sur 200** si les
  voisins ont l'ancien code. Tant qu'une copie de l'ancien code tourne sur la machine, elle peut encore voler un écran.
