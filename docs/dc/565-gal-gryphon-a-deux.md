# 565 — Gal Gryphon à deux en ligne (phase 367)

_2026-12-26. Étape 5 du doc [544](544-ep2-plusieurs-humains.md), troisième boss. **Extension : 0 octet, il reste 25 472 octets.** Le code est dans
le module de l'arène, `ZONE168_CODE`. Serveur et cartes de la phase 366 inchangés._

## 1. Principe

Comme les deux premiers boss (docs [563](563-gol-dragon-a-deux.md) et [564](564-barba-ray-a-deux.md)) : une console mène, envoie chaque action en
**6x19**, l'autre la joue. Relais `ext365_boss_net`, règle « qui mène » de `chief.h` dès le départ. Hors ligne, rien n'est envoyé.

Ce qui est propre à ce boss :

- **Un script d'actions.** Le paquet porte l'entrée du script (188 entrées), pas la phase seule : la durée et le reste viennent de l'entrée.
- **Il vole vite**, 14 par image. Le paquet donne la place et la vitesse. La place n'est reprise que si l'écart est grand, pour ne pas le voir sauter.
- **Il change de cible en cours d'action.** Seule la console qui mène choisit ; un changement part tout de suite, dans un paquet sans action.
- **Tirages au hasard** : ceux d'une action partent d'une graine commune.
- **Points** : le total des dégâts est renvoyé avant chaque action (6x0A), pour celui qui arrive avec un boss neuf.
- **Le chef se signale toutes les 150 images.** Celui qui revient ne prend donc pas le rôle à la fin de sa démo d'entrée.
- **Joueur d'un autre étage** : ni visé, ni touché.

## 2. Le paquet

| Octets | Contenu |
|---|---|
| 4 | entrée du script |
| 5 | cible (15 : aucune), altitude, serres en avant, fin de script |
| 6, 7 | graine de hasard |
| 8 à 10 | place, 12 bits par axe, à l'unité |
| 11 | numéro de celui qui mène ; bit 7 : pas d'action, cible seulement |
| 12, 13 | orientation |
| 14, 15 | vitesse, en quarts |

## 3. Essais en jeu

`tests/jeu/gryphon367.py`, deux Flycast et newserv local, Hard (9 500 PV). Actions du boss notées à l'image près ; points relevés toutes les 300 images.

| Cas | Attaque | Actions comparées | Écarts d'action | Distance au plus | Points : écart au plus | Écart qui dure |
|---|---:|---:|---|---:|---:|---|
| Entrée ensemble | 1300 | 45 | aucun | 54,8 | 270 | non |
| Entrée ensemble | 6000 | 20 | aucun | 73,0 | 0 | non |
| B entre dans l'arène en plein combat | 1300 | 14 | aucun | 73,4 | 88 | non |
| B rejoint la partie en plein combat | 1300 | 16 | aucun | 2,1 | 182 | non |
| Le chef sort sans revenir | 1300 | 27 | aucun | 54,8 | 182 | non |
| Le chef s'éteint | 1300 | 30 | aucun | 55,9 | 0 | non |
| Le chef sort et revient | 1300 | 17 | aucun | 7,9 | 3 | non |
| Les deux sortent et reviennent | 1300 | 53 | aucun | 73,0 | 181 | non |
| B meurt, ranimé, meurt, revient du Labo | 1300 | 25 avant la ville, 14 après | aucun | 16 | 2 | non |
| Seul, hors ligne, Ultimate | 6000 | – | – | – | – | – |

- Boss vaincu dans les dix cas. « Error » ou « Ignored error » au serveur : **0**.
- La distance vient du vol : à 14 par image, 73 unités font cinq images de décalage. Elle ne grandit pas d'une action à l'autre.
- Le chef qui sort et revient : 0 point rendu au boss. Quand les deux sortent, le combat recommence au plein.
- Cas « meurt » : au premier essai, B restait immobile à l'entrée et le boss, en vol, ne l'a pas touché en 3 000 images. B se bat maintenant au contact.
  Le second essai a été jugé une seconde fois sur les mêmes relevés : le banc cherchait la démo d'entrée du Barba Ray.

Hors jeu : cas 41 à 50 de `selftest_gryphon.cpp` (sans retard, avec retard, arrivée tardive, chef qui revient, chef qui sort), huit mutations.

## 4. Mémoire

Règle du doc [542](542-charge-memoire.md) : creux d'au moins 64 Ko, plus grand bloc d'au moins 32 Ko, aucun refus.

| Mesure | Creux du tas | Plus grand bloc | Refus |
|---|---:|---:|---:|
| Arène, chargement, chez B qui rejoint en plein combat | 351 520 | 284 864 | 0 |
| Arène, chez A pendant que B rejoint | 305 312 | 246 688 | 0 |
| `charge343.py` 11:21:0, équipe la plus lourde | 110 272 | 105 504 | 0 |
| `charge343.py` 7:4:0, équipe la plus lourde | 338 208 | 287 360 | 0 |

## 5. Pas vérifié

- La fluidité et les délais d'un vrai modem ; la console.
- Ultimate à deux ; la mémoire dans l'arène avec l'équipe la plus lourde ; trois et quatre joueurs (étape 6).
- Les tornades et les éclairs ne sont pas comparés un par un entre les consoles : seules les actions du boss le sont.
