# 497 — Vues des comptoirs du Labo (phase 337)

Défaut noté au doc 505 : au guichet de la guilde du Labo, l'écran montre un décor presque noir, en ligne et hors ligne.

## 1. Cause

À un comptoir, la caméra prend une vue fixe : œil et cible lus dans une table (8C290628, 0x18 octets par vue). Vues 0 à 6 : armes,
objets, protections, tekker, banque, guilde, soins. Elles sont calées sur Pioneer 2. Au Labo, l'œil tombait donc hors du décor.
**Les sept comptoirs** étaient touchés, pas seulement la guilde.

Le GC a une deuxième série pour le Labo : 80222DA4 choisit entre les index 8044C150 (Pioneer 2) et 8044C16C (Labo), dans la table
80437480. Le Labo y a les lignes 10 à 16, dans le même ordre de comptoirs.

## 2. Correction

`ext/zone194/zone194.cpp` : à chaque entrée en ville, `ext194_air_cars` remplit `ext337_talk_views` avec les vues de l'endroit, comme il
le fait déjà pour les points de retour. Pioneer 2 garde les vues du jeu.

Mots du jeu modifiés : **un**, 8C0A4D1C (8C290628 → `ext337_talk_views`), dans la réserve de `TCameraTalkView_run_task`.

## 3. Essais

Flycast, Labo de l'épisode 2 : les sept comptoirs ouverts un par un. Chacun montre son vendeur de face. Au guichet de la guilde,
l'image de la phase 335 montre un décor noir au même endroit. Hors ligne seulement ; en ligne, le guichet crée la même caméra
(genre 5, `THunterGuildSeqOnline_*`), pas rejoué.

Piège d'essai : la sonde de mesure du TA fait disparaître des murs du Labo. Faire les photos sans elle.

Tests : `tests/test_zone194.py` (`Vues` : chaque vue comparée au DOL, comptoir par comptoir).
