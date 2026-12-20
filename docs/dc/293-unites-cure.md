# 293 — Unités Cure/… (phase 177)

_2026-12-20. Spec : `specs/177-unites-cure/`. Suite de [292](292-objets-temple.md), même extension et même outil (`tools/dc/items176.py`)._

## 1. Objets

| Unité | Code GC | Code DC | Id | Effet |
|---|---|---|---|---:|
| Cure/Poison | 010342 | 010344 | 262 | 22 |
| Cure/Paralysis | 010343 | 010345 | 263 | 23 |
| Cure/Slow | 010344 | 010346 | 264 | 25 |
| Cure/Confuse | 010345 | 010347 | 265 | 26 |
| Cure/Freeze | 010346 | 010348 | 266 | 27 |
| Cure/Shock | 010347 | 010349 | 267 | 24 |

- Les codes GC 010342 et 010343 ont déjà un autre sens en Ver.2 (effets 20 et 21) : d'où le décalage de deux.
- L'entrée « ???? » des unités portait l'effet 22, devenu Cure/Poison. Elle prend le 28, comme sur GC.
- ItemPMT : 26 176 octets sur 26 624, donc **448 libres**.

## 2. Ce que fait le GC

Équiper l'unité pose un verrou par joueur et par état (80119288, sept compteurs). Le verrou met un bit dans un masque du
joueur (+0x11C) : 1 poison, 2 paralysie, 4 choc, 8 lenteur, 0x10 confusion, 0x20 gel. Chaque méthode « infliger un état » lit ce
masque et s'arrête si le bit est mis. Malgré sa description, l'unité ne soigne donc pas un état déjà là : elle l'empêche.

## 3. En Ver.2 (`ext/items176/units177.cpp`)

La classe du joueur a les mêmes méthodes, aux places 55 à 60 de sa vtable (8C26C918 à 8C26C92C). Ces six mots mènent à
l'extension. Elle regarde les quatre places d'unités du joueur (+0xBCC, 9 à 12) et n'appelle la méthode du jeu que si l'unité
voulue manque. Pas de compteur, rien à remettre à zéro. Les monstres ont leurs propres vtables : inchangés.

**Boutique d'armures** : une unité par arrivage, à tour de rôle, en plus des deux BARRIER.

## 4. Essais dans Flycast

Même personnage (HUmar, niveau 200, armure à quatre places), Grottes 1, à 60 unités d'une Poison Lily. Esquive mise à zéro en
mémoire, pour que les crachats touchent.

| Porté | Crachats | Empoisonné |
|---|---:|---|
| rien | 1 | oui : icône, PV qui baissent |
| Cure/Poison | 6 | jamais |
| Cure/Paralysis | 1 | oui |

- Menu : nom, description et neuf étoiles ; l'unité se range dans une place de l'armure. Un poison déjà là reste, comme sur GC.
- Boutique d'armures : 21 articles, dont deux BARRIER et une unité.
- Les cinq autres états sont vérifiés sous qemu (`tests/test_items176.py`), pas en jeu. Ni console, ni en ligne.

## 5. Contrôles

- Suite complète : 475 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
  `c3f3a34d560b1ea1e42dff6a81a66e7388124add`.
- `tools/dc/zone154.py` (version d'alors, remplacée au rebase par celle de la phase 175) convertit les cartes quatre à la fois : 4 min 16 au lieu de 7 min 06 (les deux constructions lancées
  presque ensemble, machine chargée), **image identique à l'octet**.
- `tests/run.py -j` lance d'abord les trois fichiers longs, test par test.
