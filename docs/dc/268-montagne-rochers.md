# 268 — Rochers et herbe de la Montagne (phase 165)

_2026-12-19. Suite de `267-montagne-parcours.md`. Image : `pso/scratch/p165/gdi/disc.gdi`, piste 3 `4ee6ccf6…`.
Outil : `tools/dc/zone165.py`. Code : `ext/zone165/rocks165.cpp`. Essai console à faire._

## 1. Les rochers ne sont pas du décor

| Type GC | Objet | P1 | P2 | P3 | P4 | Rôle |
|---|---|---:|---:|---:|---:|---|
| 0x0206 | petit rocher | 2 | 4 | 1 | 5 | barre un passage, éclate quand l'interrupteur param4 est posé |
| 0x0207 | rocher moyen | 20 | 12 | 19 | 16 | idem |
| 0x0208 | grand rocher | 9 | 6 | 6 | 8 | fixe |
| 0x0209 | herbe | 80 | 57 | 64 | 70 | décor, au soleil ou à l'ombre (param4) |

L'interrupteur est posé par une vague vaincue, ou par une cible à frapper (parcours 4). Sans rochers, ces passages
étaient ouverts trop tôt : c'était le cas des images 152 à 164.

## 2. Réécriture

- Rochers : base `TObjColli`, vtable de `TORockCave` (8C28223C). `TORockCaveBrakable::run_task` (8C1CE65C) prend ses
  éclats dans le modèle des Grottes ; il est donc réécrit. Son : banque 3, 0x75 (GC 0x4BC19).
- Chaque rocher crée une boîte `TObjMapCsn` de 32 × 20 × 12. Elle peut disparaître avant lui à la sortie de la zone :
  `ext165_drop_wall` vérifie qu'elle est encore dans la liste `map_csn_ctrl` avant d'y toucher.
- Herbe : sur `TODecorBase`, affichée jusqu'à 400 unités.

Différence avec le GC : pas de fondu quand un rocher est contre la caméra.

## 3. Contrôles

- `tests/test_zone165.py` : 4 tests, vraies fonctions sous `qemu-sh4`. Suite : 264 tests, 0 échec, 15 sautés (tests longs).
- Image 164 refaite avec les outils modifiés : piste 3 `9586f549…`, identique.

Flycast, écran virtuel :

| Contrôle | Résultat |
|---|---|
| nombre (parcours 1) | 2, 20, 9 et 80, avec 31 boîtes : comme les placements GC |
| passage fermé | le joueur s'arrête devant l'amas (z = 594) |
| interrupteurs 103 à 105 posés par le pilote | les rochers éclatent, débris, puis le joueur passe (z = 627) |
| vraie vague (parcours 2) | 103, 104 et 105 posés ; 13 boîtes de moins, autant que de rochers liés |
| cible du parcours 4 | 9 coups : l'interrupteur 11 est posé et l'amas éclate |
| retour en ville, puis parcours 4 | pas de panne |
| tas libre | 573 760 octets au parcours 1, 573 696 au parcours 4 ensuite : pas de fuite vue |
| tas des objets | 266 088 octets libres au parcours 4 |

Coût : environ 37 Ko de tas. La marge du modèle de `docs/11` tombe à 12 028 octets ; il compte au plus large, le jeu
garde en fait plus de 570 Ko.

## 4. Pas vu

- Console, sons (essai muet), ralentissement éventuel dû aux 80 herbes.
- Laissés de côté : brouillard, icônes radar, capsule.
