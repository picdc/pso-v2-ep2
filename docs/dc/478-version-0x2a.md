# 478 — L'image commune annonce toujours 0x2A (phase 378)

_2026-12-23. Décision de l'utilisateur, après la question du doc [475](475-classes-gc-reseau.md) §2. Mécanisme : doc [303](303-version.md)._

- `ext/version378` : un mot changé en 8C015348 (`mov #0x26,r6` → `mov #0x2A,r6`). Même octet que `version181.py`.
- Lié dans toutes les images de `image260`, donc de `zone249`, sans option. Posé par le talon, avec le reste de l'extension.

## Conséquences

- **Un serveur qui ne connaît pas 0x2A peut refuser le disque.** newserv sans notre branche le déconnecte (doc 303 §4).
- newserv avec la branche sépare les parties : notre image et un disque d'origine ne se rejoignent plus en équipe. Ils se voient au salon.
- Une image sans les classes GC (`--equilibrage ep`, `--sauvegarde v2`, `--classes-gc off`) annonce aussi 0x2A : le serveur lui
  envoie les classes 9 à 11 telles quelles. Voir le repli.

## Repli dans une image sans les classes GC

Essai avant le repli, image `ep` face à une V2.5 : pas de plantage, mais HUcaseal et FOmar devenaient des **HUmar**,
marqués invalides (+0x32) et montrés en robe noire.
`ext/repli378`, lié par `tools/dc/classes372.py` seulement si les classes sont absentes, les ramène au même type :
HUcaseal → HUcast, FOmar → FOnewm, RAmarl → RAmar, comme newserv pour un disque d'origine.

| Place | Rôle |
|---|---|
| mot de 8C0350FC | apparence d'un joueur : classe, drapeaux, et les cinq choix (costume, couleur, visage, tête, coiffure) ramenés dans les bornes de la classe |
| 8C02C30C | stats |
| 8C1DCEA0 | carte de guilde reçue, avant d'être montrée ou rangée |

- Un seul choix hors bornes (la coiffure 9 de FOmar, par exemple) suffit au jeu pour marquer la fiche et mettre la robe noire.
- Un personnage GC **déjà sauvé** (`PSO_V25__SYS`) ouvert dans une telle image y prend la classe de repli, et la garde s'il est sauvé.
  Avant, c'était HUmar. Ne pas l'ouvrir dans une image `ep`.
- Une carte de guilde de classe 9 à 11 déjà rangée par une autre image n'est pas convertie : son texte de classe peut être faux.

## Essais

`tests/jeu/classes375.py`, qui n'écrit plus rien dans la version et refuse une image sans 0x2A. HUcaseal et FOmar sur notre image,
HUnewearl sur le disque d'origine :
- V2.5 : classes 9 et 10 des deux côtés ; le disque d'origine voit HUcast et FOnewm. Cartes de guilde : de même.
- Équipe en ville puis en Forêt 1. Aucune erreur du serveur.

Même essai avec `--sans-classes IMAGE` : la seconde console est sur une image `ep`. Pour les trois classes, elle voit HUcast, FOnewm et
RAmar au salon, en ville et en Forêt 1, avec le bon modèle à l'écran et aucune fiche marquée. L'image `--sauvegarde v2` a le même
code ; elle n'a pas été essayée.

Tests : `tests/test_code_version.py` (`test_image_commune`), `tests/test_repli378.py`.
