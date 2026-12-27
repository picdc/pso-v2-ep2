# 578 — q494 « MAXIMUM ATTACK 2 Ver2 » en ligne, Jungle Est (phase 373)

_2026-12-27. Banc : `tests/jeu/quete373.py`. Image de la phase 372. **Aucun changement du jeu, du serveur ni des cartes.**_

## 1. Résultat

La Jungle Est (étage 7) était l'étage de quête le plus serré du doc [542](542-charge-memoire.md) : 103 Ko hors ligne, 47 Ko estimés en ligne.
**Mesurée en ligne, elle est largement dans la règle.** Rien à corriger.

| Passage | Vidé | Écarts | Refus | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---|---:|---:|---:|---:|---:|
| 2 consoles, vague presque finie à l'arrivée de B | 95 sur 95 | 0 | 0 | **152 896** | 152 768 | 40 |
| 2 consoles, arrivée en combat | 95 sur 95 | 0 | 0 | 155 040 | 155 008 | 400 |
| 4 consoles, arrivées en combat | 95 sur 95 | 0 | 0 | 155 040 | 155 008 | 1 152 |
| 4 consoles, arrivées en combat | 95 sur 95 | 0 | 0 | 155 040 | 155 008 | 1 172 |

- Règle : 65 536 et 32 768. Le creux vient toujours du chargement de l'étage par celui qui y arrive. Pendant le combat : 175 968 au moins.
- À quatre ou à deux, le creux est le même.
- 0 « Ignored error ». Toutes les consoles sont encore en quête à la fin.

## 2. Pourquoi l'estimation était fausse

Le creux hors ligne vient de l'arrivée d'un équipier en plein étage : 95 à 107 Ko pris le temps de charger son modèle (doc 542 §4). En ligne, ce moment n'arrive pas dans
cette quête : newserv refuse qu'on rejoigne une partie dont la quête est commencée (`QUEST_IN_PROGRESS`), sauf quête déclarée « joignable ». Celle-ci ne l'est pas.
Toute l'équipe est donc là, modèles chargés, avant le départ. **Si on la déclarait un jour joignable, il faudrait remesurer.**

## 3. Comment

- Le newserv d'essai sert la quête sous le numéro 9494, comme celles de la Tour (doc [516](516-compteurs-east-tower.md)) : `quest416.served(494, …)`, avec l'entrée 494 de
  `quest320.LIST`. Fichiers rangés dans la catégorie de la Tour, vidée des autres quêtes. Hors du dépôt.
- A prend la quête au guichet du Labo, toute l'équipe devant. A va à l'étage 7 et réveille une vague de 5 monstres. Les autres arrivent un par un pendant le combat.
- Équipe lourde : RAcaseal, FOnewm, RAcaseal, FOmar.

## 4. Vu en passant

Le serveur a noté trois écarts de `rt_index`, dans deux passages sur quatre : 0x39 (Merikle) contre 0x3A (Mericus). À l'étage 7, trois Mericarol ont un type tiré au sort
(param6 = 3), et le serveur et le jeu n'ont pas tiré le même. Le serveur se sert de son propre type pour le butin (doc [381](381-butin-serveur-etude.md)) : l'objet peut donc
être celui de l'espèce sœur. Cause pas cherchée, rien de corrigé.

## 5. Pas vérifié

- Techniques de niveau 30 à la chaîne en ligne ; TA à quatre humains dans cette quête.
- Les autres étages de la quête en ligne : hors ligne, les trois autres mesurés au doc 542 ont 382 Ko ou plus. Points, minuterie et fin de la quête.
- Un joueur qui quitte la partie pendant la quête. Une vraie console, un vrai modem.
