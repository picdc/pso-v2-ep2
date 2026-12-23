# 478 — L'image commune annonce toujours 0x2A (phase 378)

_2026-12-23. Décision de l'utilisateur, après la question du doc [475](475-classes-gc-reseau.md) §2. Mécanisme : doc [303](303-version.md)._

- `ext/version378` : un mot changé en 8C015348 (`mov #0x26,r6` → `mov #0x2A,r6`). Même octet que `version181.py`.
- Lié dans toutes les images de `image260`, donc de `zone249`, sans option. Posé par le talon, avec le reste de l'extension.

## Conséquences

- **Un serveur qui ne connaît pas 0x2A peut refuser le disque.** newserv sans notre branche le déconnecte (doc 303 §4).
- newserv avec la branche sépare les parties : notre image et un disque d'origine ne se rejoignent plus en équipe. Ils se voient au salon.
- **Risque : une image sans les classes GC** (`--equilibrage ep`, `--sauvegarde v2`, `--classes-gc off`) annonce aussi 0x2A. Le serveur
  lui enverra les classes 9 à 11 telles quelles. Effet non essayé. Ne pas mélanger ces images avec l'image `gc` en ligne.

## Essais

`tests/jeu/classes375.py`, qui n'écrit plus rien dans la version et refuse une image sans 0x2A. HUcaseal et FOmar sur notre image,
HUnewearl sur le disque d'origine :
- V2.5 : classes 9 et 10 des deux côtés ; le disque d'origine voit HUcast et FOnewm. Cartes de guilde : de même.
- Équipe en ville puis en Forêt 1. Aucune erreur du serveur.

Test : `tests/test_code_version.py` (`test_image_commune`).
