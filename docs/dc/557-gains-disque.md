# 557 — Ancienne table des gains lue sur le disque (phase 437)

2026-12-25. Gain 3 du doc 550, choisi par l'utilisateur. Code : `ext/sauve296/sauve296.cpp`, `tools/dc/sauve296.py`.

## 1. Résultat

**Gain mesuré sur l'image : 8 928 octets.** Place libre dans l'extension : 27 488 octets, au lieu de 18 560 après la phase 436 et de 4 576 avant.

## 2. Ce qui change

- `PSO______SYS` ne compte pas les matériaux. À la conversion, on les estime : stats de la fiche moins celles de sa classe à son niveau.
- Il faut pour cela les gains de la Ver.2 d'origine ; la table chargée par le jeu est celle du GC.
- Avant : 9 000 octets gardés dans l'extension en permanence. Maintenant : `/PSO/EP2/SAUVE437_GAINS.BIN`, lu par `ext296_estimer`, puis rendu.
- Fichier absent ou tas plein : la table du GC, comme avant la phase 296. L'estimation est alors moins bonne, sans erreur.
- `/PSO/EP2` : 436 fichiers sur 446 places.

## 3. Essai de conversion

Carte de test : la vraie fiche de la phase 296, ramenée au niveau 40, avec des stats qui valent exactement 30, 10, 4, 12, 3 et 5 matériaux
(puissance, esprit, esquive, défense, chance, précision). Écrite en `PSO______SYS` par le code d'origine, sous qemu.

| Image | Matériaux trouvés |
|---|---|
| 429, table en mémoire | 30, 10, 4, 12, 3, 5 |
| 437, table sur le disque | 30, 10, 4, 12, 3, 5 |
| 437, nom du fichier faussé en mémoire | 19, 10, 4, 12, 3, 1 |

- La troisième ligne prouve que le fichier est bien lu.
- `PSO______SYS` reste identique à l'octet. `PSO_V25__SYS` : 20 blocs, bloc scellé, relu pareil dans une nouvelle partie.

## 4. Autres contrôles

- `tests/test_sauve296.py` : même estimation que la table d'origine pour trois classes, une seule lecture, bloc rendu, fichier absent.
- Banc de charge 343 (quête 494, Jungle Est, quatre personnages) : 0 refus, creux du tas 106 464 octets, plus grand bloc 83 808.
- Reste à faire : la console.

## 5. Pointe du TA vue pendant les règles mineures (431 à 435)

Banc 343, quête 494, Jungle Est (7), variante 4, équipe RAcaseal, FOnewm, RAcaseal, FOmar. Pire volume du TA par étape, et monstres en vie
à la fin de l'étape :

| Image | Combat | Morts 1 | Morts 2 |
|---|---|---|---|
| 436 | 0,752 (86) | 0,484 (83) | 0,828 (64) |
| 437 | 0,731 (91) | 0,703 (91) | 0,594 (77) |
| 431 à 435, avant la 347 | 0,823 (90) | 0,925 (82) | 0,590 (64) |
| 431 à 435, avec la 347 | 0,718 (78) | **0,972** (78) | 0,594 (59) |

- **Quand** : à l'étape « morts 1 ». Le banc y met les PV des monstres à 1, et lance une technique de niveau 30 toutes les dix images.
- C'est donc l'étape des morts en masse. Mais 78 monstres vivent avant comme après : peu de morts, ou des morts pas encore comptées.
- **Pas relevé** : l'image exacte, la position de la caméra et ce qui était dessiné. La sonde ne garde que le pire volume de l'étape.
- Le chiffre varie beaucoup d'un passage à l'autre. Les deux plus hauts viennent des images avec les règles 36 à 43. Elles n'ajoutent aucun
  dessin, mais changent le combat (Megid, rayons). Un passage ou deux par image ne suffisent pas pour les mettre hors de cause.
