# 397 — Armes de rang S : fiches, portées, variante 0 (phase 276)

_2026-12-22. Étude : doc 394. Socle : doc 395 (phase 275). Code : `tools/dc/srank276.py`, `ext/srank276/core.json`.
Test : `tests/test_srank276.py`. Toujours lié (ep et gc), comme la 275 : `srank275.configure` appelle `srank276.configure`
(liste `LATER`). Aucune version DC de ces armes : leurs stats sont celles du GC dans les deux options._

## Faits du GC (ItemPMT de GPOP8P)

- Groupes A5 à A9 : 17 variantes chacun, **identiques à l'octet**, id compris (455 à 459). Au GC, data1[2] porte le
  spécial de rang S, pas une variante de fiche.
- Fiches (variante 0) : SWORDS ATP 180, ATA 45, ATP requis 800 ; les cinq ont 12 étoiles.
- Genres GC : 15, 17, 18, 0, 1 → genres DC 3, 7, 5, 8, 1 (ceux de la 275, `KINDS`).
- Portées : table GC de 176 entrées, une par genre ; nos cinq en A5 à A9.
- Diviseur de vente : la table GC s'arrête à 0xA4 (165 entrées). Rien pour le rang S : on garde la copie du groupe DC (275).
- Sons (`weapon_effect`) : codage GC différent du DC. On garde la copie du groupe DC (275).

## Ce qui change

| Où | Avant (275) | Après (276) |
|---|---|---|
| ItemPMT, groupes 0x89 à 0x8D | 0 variante, renvoie « ???? » | 1 fiche chacun (GC, variante 0), ids 0x338 à 0x33C, 12 étoiles |
| Noms, descriptions (5 langues) | « ???? » | ceux du GC, par la règle commune de `build_text` (phase 176) |
| Portées | 143 entrées | 148 : GC A5 à A9 en 143 à 147 |
| `item_pmt_get_star_value`, mot 8C15894C | dernier id 0x337 | 0x33C |

- Trois copies de `unit_8C15838C.cpp`, avec détour, dans l'extension :
  - `item_pmt_get_weapon` 8C158550 : variante mise à 0 pour les groupes 0x70 à 0x8D. Sans ça, une arme dont data1[2] ≠ 0
    (spécial, 278) tomberait sur « ???? ». Les autres groupes ne changent pas.
  - `item_pmt_get_stat_boost` 8C158BC8 : contient 8C158550 en ligne. Même changement.
  - `item_pmt_get_weapon_range` 8C1585BC : groupes 0x89 à 0x8D → portées 143 à 147. Au DC, la portée suit le groupe
    (< 0x89) ; au-delà, le genre. Ces deux règles ne conviennent pas ici (genre DC ≠ genre GC).
- Les bornes 0x8E posées par la 275 sont reprises dans les copies (« ???? » en 0x8E). Les demi-mots de la 275 restent :
  ils ne servent plus pour 8C158550 et 8C158BC8, mais ne gênent pas.
- `items176` : `SRANK` (cinq armes à la fin des ids, après DARK METEOR), `KINDS` complété.
  `srank275.add_groups` passe avant la construction, et `check_pmt` relit avec la même forme (groupes et portées).

## Place

- ItemPMT : +5 fiches (120 o) et +5 portées (100 o). Reste sous le tampon de 0x9800 (`test_tampon_de_la_table`).
- Extension : trois fonctions recopiées, quelques centaines d'octets.

## Contrôles

- `tests/test_srank276.py` (5 tests) :
  - manifeste : motifs uniques, aucun autre crochet sur ces trois adresses ;
  - ordre des ids ;
  - qemu : variante 0 de 0x70 à 0x8D, variante lue ailleurs, « ???? » au-delà de 0x8D ; portées 143 à 147 ;
  - ItemPMT construit : champs du GC, 12 étoiles, 148 portées.
- `tests/test_items176.py` : 0x33C, cinq objets neufs.
- Images : voir le journal.

## Hors de cette phase

- Classes et modèles (AXE modèle 31 ; KNUCKLE sans modèle) : 277, doc 398. Sans elle, l'arme peut s'afficher mal
  ou ne pas s'afficher.
- Spéciaux 1 à 16 : 278. Option ep/gc pour les stats et sources : 279, doc 399.

## Essai dans Flycast (2026-12-22)

Image ep rebasée sur 6f8ebbb (piste 3 `0918d04f…`), hors ligne, Labo. Le Saber équipé devient l'arme 0x89, avec le nom
« PSOGC » (même écriture en RAM qu'au doc 395). Liste d'équipement : « PSOGC SWORDS » en rouge (rang S), fiche remplie :
« ATP Needed: 800 (922) », ATP total du joueur 977 et ATA 174 (avec le Saber : 922 et 144). L'arme se déséquipe ensuite
sans plantage.

Pas vus : les autres types (0x8A à 0x8D), une variante 5, le modèle (phase 277).
