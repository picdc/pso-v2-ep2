# 378 — Butin de l'épisode 1 du GC : ItemPT et ItemRT (phase 258)

_2026-12-21. Étude : doc 376 §2, §3. Option : doc 377 (`gc(difficulte)`). Outils repris de la phase 202 (doc 320)._

## Ce qui change

- `tools/dc/items176.py`, `build_loot`. Pour chaque entrée Ep1 k (0 à 39) dont la difficulté k // 10 est en gc,
  l'entrée DC est refaite depuis le GC `ItemPT{n,h,v,u}{section}.rel` et `ItemRT…`. Les fonctions sont celles de la 202 :
  `build_item_pt` et `build_item_rt`.
  - ItemPT : disposition DC, tables du GC (u16 permutés), valeurs des bonus du DC (même table GC en Ep1 et Ep2).
  - ItemRT : rares GC avec codes DC (`loot_code_map` : ids des phases 176 à 211, puis même code ou même nom).
- En `ep`, les 40 entrées sont celles du disque, à l'octet près. Les 40 entrées Ep2 ne dépendent pas de l'option.
- Même taille d'AFS. Aucun code, aucune mémoire.

## Rares GC sans équivalent DC

**Corrigé en phase 411** ([511](511-butin-ep1-corrige.md)) : ces trois objets existent en Ver.2 sous le même code, avec un autre nom.
Plus aucune case n'est vidée.

Case vidée (chance 0) et listée dans le journal : « rares GC sans équivalent DC, cases vidées : […] ».

| Code | Objet | Note |
|---|---|---|
| 010232 | RICO'S EARRING | bouclier GC, absent du DC ; réserve des phases 275 à 279 |
| 030D04 | Bringer's Right Arm | objet de quête GC |
| 030D05 | Delsaber's Left Arm | objet de quête GC |

## Effet (doc 376 §2)

Chance moyenne d'une case de monstre, disque → GC : N × 3,4 ; H × 1,3 ; VH × 1,45 ; **U × 0,55**. En Ultimate, les
caisses changent toutes ; les taux par ennemi baissent sur 180 cases sur 1000 ; les mesetas des caisses baissent.

## Tests

`tests/test_butin258.py` (3) :
- en `ep`, les entrées Ep1 sont celles du disque ;
- en `gc:HU`, N et V viennent du disque ; pour H et U, chaque table de l'ItemPT et chaque case de l'ItemRT (monstres,
  zones et rares des caisses) suit le GC, ou est vide pour un rare sans équivalent ;
- en `gc`, les trois rares sont listés.

## Essai dans Flycast (2026-12-21)

Image image260 en `--equilibrage gc` (piste 3 `4b1d47f6…`). Épisode 1, Ultimate, Forêt 1. Le banc frappe 34 caisses.
Tombés : 5 tas de mesetas, une arme (`TItemWpnBlade`), un bouclier, un disque, une unité.
Montant des tas (mot +0x140 de `TItemMoney`) : 132, 134, 79, 71 et 73. Tous dans la plage GC des caisses en Ultimate (60–150),
aucun dans celle du disque (280–320).

Pas vu : un drop de monstre en Ultimate (pas de vague déclenchée), un rare.

## Essai dans Flycast, image commune zone249 (phase 286, 2026-12-22)

Image zone249 en `--equilibrage gc` (piste 3 `af78bcd8…`). Épisode 1, Ultimate (difficulté 3), Forêt 1 : 6 monstres tués.
Tombés : 2 tas de mesetas (132 et 107) et une arme (`TItemWpnSaber`). Les drops de monstre marchent en gc. Pas de rare en
6 morts, ce qui est attendu à ces taux : un rare n'est pas observable en un essai court.
