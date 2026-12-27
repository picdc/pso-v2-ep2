# 569 — Les boss de l'épisode 2 à quatre en ligne (phase 371)

_2026-12-27. Banc : `tests/jeu/boss371.py`, qui reprend les bancs à deux (docs [563](563-gol-dragon-a-deux.md) à [566](566-olga-flow-a-deux.md)). Mesures sur
l'image de la phase 369. **Aucun changement du jeu dans cette phase.**_

## 1. Résultat

Quatre consoles Flycast, équipe lourde, Hard. A entre seul dans l'arène. B, C et D rejoignent la partie puis l'arène, l'un après l'autre, **pendant que les
autres frappent**. A, le chef, s'éteint sans prévenir. Les trois autres finissent. Un passage par boss.

| Boss | A s'éteint | Vaincu, drapeau de fin | Actions comparées (A-B, B-C, B-D) | Écart d'actions | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---|---|---|---|---:|---:|---:|
| Gol Dragon | seconde moitié | oui, sur les trois | 47, 47, 33 | aucun | 1 075 488 | 601 920 | 17 968 |
| Barba Ray | peu après l'arrivée de D | oui, sur les trois | 41, 64, 50 | aucun | 1 112 992 | 819 008 | 17 720 |
| Gal Gryphon | seconde moitié | oui, sur les trois | 61, 38, 24 | aucun | 277 632 | 73 920 | 17 596 |
| Olga Flow | fin de la première forme | oui, sur les trois | 57, 57, 41 | aucun | 263 552 | 216 288 | 17 612 |

- 0 refus de mémoire, 0 erreur au serveur. Tous dans la règle du doc [542](542-charge-memoire.md).
- Les points du boss diffèrent parfois quelques images (173 au plus sur le Gal Gryphon), jamais trois relevés de suite.
- Place du boss au début d'une même action : jusqu'à 99 unités d'écart (Olga Flow), 83 (Barba Ray) et 61 (Gal Gryphon), relevées à l'une des premières actions
  vues par l'arrivant. Les suites sont les mêmes ensuite.

## 2. Pas vérifié

- Olga Flow : personne n'arrive pendant la seconde forme à quatre. À deux, c'est mesuré (creux 263 744, doc 566).
- Un joueur tué puis revenu, et le chef qui sort puis revient : essayés à deux seulement.
- Volume du TA à quatre humains dans les arènes. Trois consoles. Vraie console et modem.
