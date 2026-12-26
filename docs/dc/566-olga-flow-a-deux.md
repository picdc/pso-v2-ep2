# 566 — Olga Flow à deux en ligne (phase 368)

_2026-12-26. Étape 5 du doc [544](544-ep2-plusieurs-humains.md), dernier boss. **Extension : 32 octets, il reste 25 408 octets.** Le code du
combat est dans les modules de l'arène ; les 32 octets sont ceux de la règle « salle de boss » (§4). Serveur et cartes de la phase 366 inchangés._

## 1. Principe

Comme les trois premiers boss (doc [565](565-gal-gryphon-a-deux.md)) : une console mène, l'autre joue ce qu'elle reçoit, en **6x19**, par le
relais `ext365_boss_net`. Règle « qui mène » de `chief.h`. Hors ligne, rien n'est envoyé.

Ce qui est propre à ce boss :

- **Neuf états** (doc [313](313-olga-flow.md)) : démos, forme 1, passage en salle 2, forme 2, fin. Seul celui qui mène en change. Il redit l'état
  toutes les 150 images.
- **Qui arrive en plein combat** saute à l'état en cours, sans la démo d'entrée : salle 2, modèle, musique et points du boss compris.
- **Forme 1** : il attend parfois 30 s la prochaine action. Celle en cours lui est donc redite, sauf les mines (numéros déjà pris).
- **Hasard** : mines, rochers et effets partent d'une graine commune. Les places de rochers prises sont envoyées avec chaque chute.
- **Mines et tirs des mags** : le premier numéro d'enfant est dans le paquet, donc une mine a le même numéro partout.
- **L'âme de la salle 2** est placée d'après le minuteur de celui qui mène.
- **Déplacements forcés** (poussée, rochers, salle 2) : chaque console ne déplace que son joueur.
- Celui qui mène arrondit la place et l'angle comme dans le paquet : sinon la forme 1 pouvait tourner par l'autre côté.

## 2. Les paquets

Octets 0 à 3 : sorte 0x19, taille, numéro du contrôleur. Octet 4 : genre (bits 0 à 3), celui qui mène (bits 4 et 5). Puis 11 octets de champs tassés
(`ext/enemy193/include/net193.h`).

| Genre | Contenu, en bits |
|---|---|
| 0, état | état 4, minuteur 14, numéro d'enfant 10, dégâts de la forme 16 |
| 1, forme 1 | action 6, graine 7, cible (angle, distance, hauteur) ou numéro d'enfant 24, angle 8, haut / bas, sens, faible, place 3 × 10, « redite » |
| 2, forme 2 | action 6, graine 3, épée 5, point faible 2, élément 3, cinq joueurs visés 5 × 3, furie, dernier tiers, défense, but 20, place 20, angle 8 |
| 3, rochers | double 1, graine 8, places prises 32 |
| 4, mines d'un mag | côté 1, graine 8, numéro d'enfant 10, angle 8, place 3 × 10 |

## 3. Essais en jeu

`tests/jeu/olga368.py`, deux Flycast et newserv local, Hard (6 300 PV par forme). Actions notées à l'image près ; points relevés toutes les 300 images.

| Cas | Forme | Attaque | Actions comparées | Écarts d'action | Distance au plus | Points : écart au plus |
|---|---|---:|---:|---|---:|---:|
| Entrée ensemble | 1 et 2 | 650 | 93 | aucun | 11,2 | 83 |
| Entrée ensemble | 1 et 2 | 1300 | 43 | aucun | 2,6 | 202 |
| Entrée ensemble | 1 et 2 | 6000 | 3 | aucun | 0 | 0 |
| B entre dans l'arène | 2 | 650 | 13 | aucun | 2,5 | 83 |
| B rejoint la partie | 1 | 900 | 28 | aucun | 2,9 | 128 |
| B rejoint la partie | 2 | 650 | 20 | aucun | 15,1 | 83 |
| Le chef sort sans revenir | 2 | 900 | 46 | aucun | 9,3 | 256 |
| Le chef s'éteint | 2 | 650 | 44 | aucun | 0,9 | 83 |
| Le chef sort et revient | 1 | 900 | 46 | aucun | 126,7 | 129 |
| Le chef sort et revient | 2 | 900 | 9 | aucun | 2,2 | 128 |
| Les deux sortent et reviennent | 2 | 900 | 46 | aucun | 3,0 | 128 |
| B meurt, ranimé, meurt, revient du Labo | 1 | 650 | 19 avant la ville, 43 après | aucun | 325 | 123 |
| Seul, hors ligne, Ultimate | 1 et 2 | 6000 | – | – | – | – |

- Boss vaincu dans tous les cas. « Error » ou « Ignored error » au serveur : **0**. Aucun écart de points ne dure, aucun point rendu au boss au-delà d'un coup.
- **Deux actions ne comptent pas** dans la comparaison : celle que la mort d'une forme coupe en moins de 40 images (l'autre console l'a déjà vue morte), et
  l'action redite à qui arrive, si elle finit après la suivante.
- **Les grandes distances** (127 et 325) viennent du banc : entre deux relevés, il ne regarde pas pendant quelques images, et une action commencée là est notée en plein
  vol. Vu en détail sur trois écarts du cas « meurt » (deux essais) : le boss part du même point ou finit l'action au même point, à l'unité près, sur les deux consoles.
  L'écart de 127 du cas « revient » n'a pas été regardé un par un.
- Image finale (avec la phase 440 et le §4) : entrée ensemble à 650, « meurt », seul, et B qui rejoint en forme 2 pendant la mesure du §5. Les autres cas viennent de
  l'image d'avant : même code de combat, sans ces deux changements.

Hors jeu : selftests des deux formes, 31 cas chacune (sans retard, avec retard, arrivée tardive, chef qui sort), dix-huit mutations. Une seule passe : le
drapeau « faible » de la forme 1, que chaque console recalcule d'après les points.

## 4. Salle de boss

`ext168_is_boss_area` oubliait la variante 18 (doc [572](572-objets-au-sol-ep2.md) §4) : Telepipe et pièges permis, mag muet dans l'arène d'Olga Flow. Corrigé et
contrôlé par `tests/test_zone168.py` pour les 26 premières variantes. Pas essayé en jeu.

## 5. Mémoire

Règle du doc [542](542-charge-memoire.md) : creux d'au moins 64 Ko, plus grand bloc d'au moins 32 Ko, aucun refus.

| Mesure | Creux du tas | Plus grand bloc | Refus |
|---|---:|---:|---:|
| Arène, combat, chez A pendant que B rejoint en forme 2 | 263 744 | 172 608 | 0 |
| Arène, combat, chez B arrivé en forme 2 | 263 808 | 231 584 | 0 |
| Arène, chargement, chez B | 574 464 | 569 856 | 0 |
| `charge343.py` 11:21:0, équipe la plus lourde | 110 112 | 105 504 | 0 |
| `charge343.py` 7:4:0, équipe la plus lourde | 338 208 | 305 760 | 0 |

## 6. Pas vérifié

- La fluidité et les délais d'un vrai modem ; la console.
- Ultimate à deux ; trois et quatre joueurs (étape 6) ; la mémoire dans l'arène avec l'équipe la plus lourde.
- Mines, rochers et mags ne sont pas comparés un par un en jeu : seules les actions des formes le sont. Un mag peut casser un rocher de plus d'un côté ;
  la chute suivante remet les places d'accord.
- Un coup de mag ou une furie sur un joueur : chaque console décide pour le sien, comme pour les autres monstres.
