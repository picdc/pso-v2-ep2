# 425 — Les quatre caméras de q201 « Dream Messenger » (phase 305)

_2026-12-22. Suite des docs 363 et 440 §4. Code : `ext/quest248` (F8E8), `tools/dc/quest216.py`. Tests : `tests/test_quest248.py`. En jeu :
`tests/jeu/cameras305.py`. Brouillon : `../scratch/p305/`._

## En bref

- Les trois premières caméras visaient des coordonnées absurdes (écran noir) : **corrigé**.
- La quatrième suit un trajet que le portage avait retiré : caméra fixe et **scène sans fin**. Trajet porté : **corrigé**.
- La traduction de q201 change ; sa somme est mise à jour (§4).

## 1. Flottants lus comme des entiers

La quête garde ses points de vue en flottants. L'opcode F1 du DC lit des entiers. `quest216.py` savait déjà passer par F8D4 (caméra fixe avec un masque
des registres flottants, phase 320), mais seulement pour les quêtes de la phase 320. La règle vaut maintenant pour toutes. Le Labo
n'a aucun opcode flottant : ses 18 quêtes sont inchangées à l'octet près.

## 2. Le trajet (GC F8DB)

F8DB était classé « sans effet ». Or la scène de l'étiquette 635 tourne jusqu'à ce que F8DB mette son quatrième registre à 1, puis appelle
la suite (429 : fondu, caméra rendue). Sans lui, la boucle ne finit jamais.

Opcode neuf **F8E8 a, o, étiquette** (décodeur `B B W` du DC, 8C16CA24) :
- R[a] = nombre de points ; flottants R[a+1] = vitesse, R[a+2] = temps ; R[a+3] = boucle ;
- table à l'étiquette : x, y, z, longueur du segment suivant ;
- sortie : le point à la distance vitesse × temps dans R[o..o+2], et la fin dans R[o+3].

Faits relevés dans 801E98B0 et 8034CB84 (GC). La table n'est pas alignée au DC : elle est lue par octets. La longueur rangée est bien celle du segment (testé sur les
deux tables de q201), donc pas de racine carrée. F8D7 à F8E0 sont pris par la phase 323.

## 3. En jeu (Flycast, image commune, étage 16)

Scènes lancées par leur étiquette, joueur posé sur leur lieu ; pas la quête jouée du début à la fin.

| Caméra (script GC) | Œil avant | Œil après | Voulu |
|---|---|---|---|
| 0x6793 | −996 130 816 ; 1 107 296 256 ; 1 132 822 528 | −1282 ; 32 ; 267 | −1282 ; 32 ; 267 |
| 0x67AA | −995 516 416 ; 47 ; 7 | −1357 ; 47 ; 7 | −1357 ; 47 ; 7 |
| 0x6EC7 | −995 295 232 ; 1 127 677 952 ; 1 136 263 168 | −1384 ; 183 ; 372 | −1384 ; 183 ; 372 |
| 0x6F5A (trajet) | 0 ; 0 ; 0, sans fin | de −994 ; 182 ; 209 à −887 ; 59 ; 525, puis rendue au joueur | trajet |

Avant : la scène du trajet tournait encore à une distance de 2 360. Après : fin à 2 162, la longueur du second trajet (la cible), puis suite
appelée. Le premier trajet (l'œil, 2 577) n'est pas parcouru jusqu'au bout : le script n'attend que le second.

Pas comparé à la même scène dans Dolphin.

## 4. Mots, taille, somme

- Extension : +736 octets (`ext/quest248` seule) ; deux mots du jeu (8C324508, 8C32450C) pour F8E8.
- q201 : 34 000 -> 34 008 octets. Somme de `test_quest248` : fab7f696… -> **7219d6fc…**. Elle remplace celle de `test_quest320`.

## 5. Reste

Jouer q201 en entier et voir ces scènes à leur place. F8F2 (Bézier, code mort dans q216, q239 et q494) reste « fini d'emblée ».
