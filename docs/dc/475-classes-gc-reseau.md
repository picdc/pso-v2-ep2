# 475 — Classes GC en ligne : newserv (phase 375)

_2026-12-23. Suite du doc [474](474-classes-gc-creation.md). newserv local, `feature/dc-v25`, commit `4a6c42fd`, jamais poussé._

## 1. Ce qui change dans newserv

| Joueur | Vu par une V2.5 | Vu par un DC d'origine ou un PC V2 | Avant |
|---|---|---|---|
| HUcaseal | HUcaseal | HUcast | RAcaseal |
| FOmar | FOmar | FOnewm | HUmar |
| RAmarl | RAmarl | RAmar | HUnewearl |

- Vaut pour le salon, l'arrivée dans une équipe et l'état du joueur (6x70).
- **Le changement touche aussi les joueurs GC vus par un DC ou un PC V2** : même fonction dans newserv.
- Cartes de guilde (6x06) : elles partaient avec la classe brute. Elles suivent maintenant la même règle.
- V2.5 : costumes et peaux du GC gardés pour ces trois classes (18 et 25).
- Table de niveaux V2.5 : celle de la V2, plus les trois lignes du GC. Sans elle, les modes Battle et Challenge auraient échoué.

## 2. Le numéro de version de l'image

**Décidé le 2026-12-23 : toujours 0x2A, fait en phase 378 ([478](478-version-0x2a.md)).** Texte d'origine :

**L'image commune annonce 0x26, comme le disque d'origine.** Le numéro 0x2A (phase 181, doc 303) reste une option à part.
Sans lui, newserv prend notre image pour un disque d'origine : deux V2.5 se voient alors en HUcast, FOnewm et RAmar.

- Proposition : écrire 0x2A quand les classes GC sont dans l'image. Une image sans ces classes garderait 0x26 et ne recevrait
  jamais une classe qu'elle ne connaît pas.
- Contrepartie (doc 303) : un serveur qui ne connaît pas 0x2A peut refuser le disque.
- Sur un serveur qui relaie sans rien remplacer, un disque d'origine recevrait la classe brute. Effet non essayé.

## 3. Essais

`tests/jeu/classes375.py` : deux consoles sur notre image, une sur le disque d'origine, newserv isolé. Le 0x2A est écrit en mémoire.

- Salon : chaque console voit les classes du tableau. Essayé avec les trois classes.
- Cartes de guilde reçues : 9, 10 et 11 sur V2.5 ; 2, 7 et 3 sur le disque d'origine.
- Équipe de deux V2.5, ville puis Forêt 1 : bonnes classes des deux côtés. Aucune erreur du serveur.
- Sans 0x2A : les V2.5 voient les classes remplacées, comme prévu.
- Tests de newserv : mêmes résultats qu'avant le changement. Deux échouaient déjà : 15 rejeux sur 16, et `game-tables` (outil
  `bindiff` absent).

## 4. Pas vérifié

- Modes Battle et Challenge avec ces classes : lu dans le code, pas joué.
- La carte de guilde ouverte dans le menu du destinataire.
- Un client PC V2 ou GC réel.
