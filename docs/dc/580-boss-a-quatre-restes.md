# 580 — Boss à quatre : joueur tué, forme 2 d'Olga, volume du TA (phase 374)

_2026-12-27. Suite du doc [569](569-boss-a-quatre.md), qui laissait ces cas de côté. Banc : `tests/jeu/boss371.py --forme 2 --meurt C|A --ta`. Image de la phase 372.
**Aucun changement du jeu dans cette phase.**_

## 1. Les cas joués

Quatre consoles Flycast, équipe lourde, Hard. B, C et D arrivent l'un après l'autre en plein combat. Puis un joueur **meurt**, est **ranimé** par un autre, **meurt
encore**, **rentre en ville** par le menu et **revient dans l'arène**, pendant que les autres se battent. Tous finissent le boss. Le tableau donne un passage par cas, avec C puis avec A, le chef ;
quelques cas ont été rejoués (§2).

| Boss | Qui meurt | Vaincu, drapeau de fin | Actions communes, avant la ville et au retour | Creux du tas | Plus grand bloc | Tampon au plus | TA au plus |
|---|---|---|---|---:|---:|---:|---:|
| Gol Dragon | C | oui, sur les quatre | 18 et 35 | 1 092 608 | 692 608 | 17 284 | 0,847 |
| Gol Dragon | A | oui, sur les quatre | 25 et 26 | 1 090 592 | 531 552 | 17 856 | 0,847 |
| Barba Ray | C | oui, sur les quatre | 18 et 38 | 1 129 280 | 866 976 | 17 984 | 0,500 |
| Barba Ray | A | oui, sur les quatre | 34 et 38 | 1 142 656 | 667 456 | 17 880 | 0,519 |
| Gal Gryphon | C | oui, sur les quatre | 19 et 23 | 292 832 | 134 816 | 17 196 | 0,710 |
| Gal Gryphon | A | oui, sur les quatre | 30 et 27 | 274 368 | 120 928 | 17 388 | 0,694 |
| Olga Flow | C | oui, sur les quatre | 27 et 42 | 279 936 | 215 264 | 17 812 | 0,753 |
| Olga Flow | A | oui, sur les quatre | 42 et 34 | 279 936 | 196 832 | 17 692 | 0,727 |
| Olga Flow, arrivées en forme 2 | personne ; A s'éteint | oui, sur les trois | A-B 42, B-C 39, B-D 16 | 181 696 | 157 632 | 17 756 | 0,681 |

- Aucun écart d'actions dans les passages du tableau (une action manquée dans un autre, voir plus bas), 0 refus de mémoire, 0 « Ignored error ». Tous dans la règle du doc [542](542-charge-memoire.md).
- Les points du boss diffèrent parfois un relevé (coups en route), jamais trois de suite.
- Le chef mort garde son rôle : le boss continue chez les autres, et A le retrouve au bon point à son retour.
- TA : toujours sous 0,9. Le plus haut, 0,847, vient de la démo d'entrée du Gol Dragon, avec A **seul** ; le nombre de joueurs n'y ajoute rien. À quatre en plein
  combat, le Gol Dragon monte à 0,846, au tout début.
- Place du boss au début d'une même action : jusqu'à 472 unités d'écart sur Olga Flow, relevé à la première image vue par B, au milieu d'une action que A a vue
  commencer. Même action et mêmes points de vie. Au retour de C : 66 unités, une fois. Les suites sont les mêmes ensuite.

- **Une action non vue par B, une fois** (Olga Flow, chef tué, premier passage complet) : A et C notent la remontée 0x124, B passe directement de 0x110 à 0x125. A y
  reste 593 images et C attend 584, au lieu de 85 environ : c'est sans doute la pause de l'arrivée de D dans la partie, et B, encore dans l'action d'avant, aurait
  reçu les deux ordres à la reprise. Cause déduite des horloges, pas prouvée. Mêmes actions et mêmes points de vie ensuite, boss vaincu sur les quatre.

## 2. Corrections du banc

- Quand A meurt, c'est lui qui connaît le combat depuis le début : la comparaison d'avant la ville se recoupe dans l'autre sens.
- Gol Dragon : une console peut ne pas voir une action de 2 à 6 images, quand deux ordres sont lus à la même image. C'était admis, mais l'alignement ne prévoyait
  pas qu'elle manque du côté de B. Les suites enregistrées, rejugées, concordent toutes.
  Suite : doc [583](583-suites-377.md) §4 (cause lue dans le code, rien à changer).
- Au Barba Ray, la nouvelle démo d'entrée peut passer entre deux relevés : on part alors du premier relevé après le retour.
- Olga Flow, chef tué : deux essais arrêtés avant la mort de A. Le banc baissait l'attaque de l'équipe à 100, ce qui ne fait aucun dégât à ce boss : ses points restaient
  figés et ses grandes attaques ne venaient pas. Avec 300 (`--faible-scene 300`), le combat avance.

## 3. Pas vérifié

- Vraie console et modem. Trois joueurs. Deux joueurs morts en même temps, ou toute l'équipe.
- Le chef qui meurt pendant la seconde forme d'Olga Flow.
