# 463 — Règles 15 et 30 : gel et choc reçus d'un ennemi (phase 353)

_2026-12-22. Lot R5 du doc 450, seconde partie (la première : doc 462). Code : `ext/regles353`. Tests : `tests/test_regles353.py`.
Brouillon : `../scratch/p353/`._

## 1. Règles

| N | État reçu par un joueur | Ver.2 | GC (lu dans `PsoV3.dol`) |
|---|---|---|---|
| 15 | Gel | 12,5 à 40 % selon la puissance (20 % au plus en Ultimate), résistance ignorée ; 150 images | 75 % − EIC, à toute difficulté ; 150 images (800103C0, 80015624) |
| 30 | Choc | 6,7 % (2,5 % en Ultimate), androïdes seuls, 210 images | 75 % − ETH, tous les joueurs, 300 images (800104D4, 800153F8) |

- À 75 de résistance ou plus, l'état ne vient jamais.
- Attaquant : un monstre (0x1000 à 0x3FFF) pour le gel ; toute entité à partir de 0x1000 pour le choc. Les autres cas gardent la chance
  du Ver.2, qui est aussi celle du GC : états infligés par un joueur, par exemple.
- La durée de 300 images vaut aussi pour les monstres choqués, comme sur GC.
- Les unités qui protègent d'un état (doc 293) passent avant : rien ne change pour elles.
- Hors ligne seulement, comme les règles 6 à 14.

**Le jeu devient plus dur.** Le gel et le choc sont bien plus fréquents, surtout sans résistance.

## 2. Code

`receive_attack` (8C047E80) reste celle du jeu. Le lot R2 y retouche deux mots, qui seraient perdus si on la recompilait.
- 8C048540 et 8C048728 : adresse de `entity_rand_float` lue pour le tirage du gel et pour celui du choc. Chaque tirage a son propre mot.
  Le nouveau code tire le même nombre, puis rend −1 (touché) ou 2 (raté) quand la règle décide. Le jeu compare ensuite comme avant.
- 8C046F74 (`inflict_shock`) : recompilée et détournée, pour les humains et la durée.
- Mots du jeu modifiés : ces deux mots et un détour. Extension : charge jusqu'à 8CFDAB20, bss jusqu'à 8CFE6B40 (+928 octets).
- Couper : `--regle-off 15`, `--regle-off 30`.

## 3. Vérifié

- qemu-sh4, vraie `receive_attack` : chance avec et sans résistance, Ultimate, humain et androïde, règle coupée, en ligne, joueur, piège et
  monstre comme attaquant ou cible.
- Flycast, hors ligne, HUmar : choc infligé par appel direct. Éclairs, icône d'état, attaque bloquée, un point de durée par image du jeu,
  guéri par le nettoyage d'état d'Anti (8C0470C8). Règle coupée : rien, comme au Ver.2. Tas sain.

## 4. Reste à voir

- Un vrai coup de glace ou de foudre reçu d'un monstre.
- La marche pendant le choc.
- Écart non repris : le gel du GC est aussi refusé quand le drapeau 0x1000000 est posé ; le Ver.2 ne le teste pas.
