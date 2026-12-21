# 391 — MST des armes à deux bonus (phase 271)

_2026-12-21. Étude : doc 376. Option : doc 377 (`gc_any()`). Code : `ext/equilibrage271/eq271.cpp`._

## Le jeu

| | GC | Ver.2 |
|---|---|---|
| MST d'une arme | champ `mst` de la fiche (+0x14), ajouté à part (8010C510) | pas de champ |
| Bonus de stats | entrée (stat_a, stat_b, a, b) ; 8010BC8C ne lit que la **première case** | 8C1C85FC : idem, première case seulement |

Lu dans les deux jeux : la seconde case des entrées du disque (4, 5, 13, 26, 36) n'a d'effet ni sur GC ni sur Ver.2.

La phase 259 met la MST d'une arme GC en bonus 5 quand l'arme n'en a pas d'autre. Sept armes ont les deux :
002300, 004F00, 005000, 005100, 005300, 005400, 005800 (MST 30 à 55, bonus EVP ou DFP).

## Ce qui change (`--equilibrage gc` seulement)

- Données : `items176.boost_with_mst` met la MST dans la **seconde case** : (stat, 5, a, mst). Aucune entrée du disque
  n'a stat_b = 5.
- Code : `ext271_mst` rend la seconde case si c'est 5. La copie de 8C1C85FC (`item_compute_stat_bonuses`, preuve
  `unit_8C1C85FC.cpp`) l'ajoute à la MST, après l'ATA de l'arme. Un seul détour ; aucun autre manifeste ne touche 8C1C85FC.
- En `ep` : rien n'est lié, l'ItemPMT ne change pas.

## Écarts

- La MST passe par le bonus de stats, comme pour les armes ajoutées (phase 176) : même endroit, même champ (`x->s2`).
- Le reste des entrées à deux cases du disque : ignoré, comme sur les deux jeux.

## Tests

`tests/test_equilibrage271.py` : `test_boost_with_mst`, `test_tables_du_gc` (les sept armes, disque sans stat_b = 5),
`test_mst_seconde_case` (qemu : `ext271_mst`, et la copie de 8C1C85FC sur SUMMIT MOON : EVP +45, MST +55).
