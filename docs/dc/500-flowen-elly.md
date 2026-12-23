# 500 — Flowen et Elly (phases 400 à 402)

_2026-12-23. Étude : doc 479. Décision de l'utilisateur : données par le serveur seulement, jamais hors ligne._

## 1. Résultat

- Une image V2.5 affiche **Flowen (numéro 5) et Elly (6)**, en ligne, comme le GC.
- On les obtient au salon : `$edit npc flowen` ou `$edit npc elly`. Retour : `$edit npc none`.
- **Pour les garder en équipe, il faut quitter par « Quit Game » (qui sauvegarde), puis revenir.** Sinon la classe revient en entrant
  en équipe. C'est la règle de newserv pour toute Ver.2, écrite dans son README.
- Un disque d'origine voit la classe du joueur, et newserv lui refuse ces deux noms.
- Hors ligne, le joueur garde sa classe.

## 2. Contenu

| GC | DC | Ligne de modèles | Tranche du joueur (38 144) | Petits modèles, `PLZSMPNJ.AFS` |
|---|---|---|---|---|
| plT, Flowen | PLR | 17 | 33 184 octets | 350 à 363 |
| plS, Elly | PLS | 18 | 34 336 octets | 364 à 377 |

- `tools/dc/modeles373.py` : deux entrées de plus, douze fichiers de plus dans `/PSO/EP2`.
- `ext/classes372` : 19 archives de textures ; numéros 0 à 4 vers 9 à 13 comme avant, 5 et 6 vers 17 et 18.
- Une seule coiffure et une seule tête chacun. Les tables répètent la même entrée dix et cinq fois : une fiche truquée ne lit pas
  hors table. Les cinq apparences d'origine n'ont pas cette protection ; pas touché.
- Pas de mouvement propre des cheveux : la table du GC n'a rien pour eux.
- newserv, `feature/dc-v25`, commit local `d58515f9`, jamais poussé : les deux noms, pour un client V2.5 seulement.
- Marge de l'extension : 38 080 octets (39 488 avant). Disque : 88 139 secteurs libres.

## 3. Essais (Flycast, serveur local)

| Essai | Résultat |
|---|---|
| Trois consoles au salon, `tests/jeu/apparences400.py` | A et B voient Flowen et Elly ; le disque d'origine voit HUmar et FOmarl |
| « Quit Game », retour, équipe, Forêt 1 | fiches sauvegardées, apparences gardées, vues des deux côtés |
| `--retour`, avec HUcaseal et FOmar | les classes reviennent ; le disque d'origine voit HUcast et FOnewm |
| Douze classes, chacune en Flowen et en Elly, ville et Forêt 1 | 24 cas sur 24, aucun plantage |
| q216, 7:4, quatre joueurs, deux Flowen et deux Elly | équipe chargée, 192 480 octets libres : comme les classes GC |

Dans les 24 cas, l'apparence est écrite dans la fiche avant la connexion, telle que « Quit Game » la sauvegarde.
Pour les mesures à quatre, hors ligne, le test « en ligne » du jeu est forcé en mémoire (essai seulement).

Tas pendant le chargement, q216 à quatre, même compteur `syMalloc` qu'en phase 376 (essai seulement) :

| | Deux Flowen, deux Elly | HUcaseal, FOmar, RAmarl, FOmar |
|---|---|---|
| Allocations refusées, quatre arrivées (7:4, 9:5, 6:2, 7:4) | **0** sur 4 116 | 0 sur 4 121 |
| Tas au plus bas, arrivée des trois équipiers en 7:4 | **100 128** octets | 87 840 |
| Tas, équipe chargée, au plus bas | 192 480 | 192 480 |

Le tas est relevé une fois par image ; le compteur, lui, voit chaque allocation.

## 4. TA (volume estimé / 0x10F700)

| Carte | Deux Flowen, deux Elly | HUcaseal, FOmar, RAmarl, FOmar |
|---|---|---|
| q216, 7:4 | 0,880 | 0,866 |
| Jungle Nord (6:2), jeu libre, 72 vues | **1,005** | 0,979 |

**En Jungle Nord, l'estimation dépasse la place du TA dans la pire vue** : des polygones pourraient manquer. Elle était déjà à 0,997
avec les classes GC (doc 476) et change selon le point d'arrivée. Les apparences ajoutent 0,01 à 0,03. Aucun manque vu, mais rien n'a
été contrôlé vue par vue. À traiter avec l'allègement de la Jungle Nord (phase 358, Lieux).

## 5. Pas vérifié

- La console.
- Les gestes d'attaque et de technique, regardés de près.
- Un joueur GC en Flowen ou Elly au même salon.
