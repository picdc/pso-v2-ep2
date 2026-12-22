# 402 — Règle 25 : objets rares vendus 10 mésètes (phase 290)

_2026-12-22. Spec : `specs/290-prix-rares/spec.md`. Bloc des règles : doc 370. Règle : doc 20 §6._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 8010E180 `item_compute_price` | arme non identifiée : 8 ; arme rare (8010E14C, étoiles >= 9) : 80 ; armure, bouclier ou unité rare : 80 ; mag, outil : pas de cas rare |
| vente | la boutique paie le huitième (doc 20 §6, « déjà pareil ») : 1 et 10 mésètes |

Le doc 20 dit « vendus 10 » : juste, c'est le prix de vente. Le prix calculé est 80.

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C1C8370 `item_compute_price` | non identifiée : 1 (vendue 0) ; rares : formule complète | prouvé (`item_8C1C82B0.cpp`) |
| appelants de 8C1C8370 | trois listes d'achat (8C1067xx, armes, armures, outils), 8C164128, 8C074CDC | mesuré |
| 8C164128 `entity_item_get_price` | prix d'un objet de l'inventaire ; appelée par la seule liste de vente (8C106E34, `/ 8`) | prouvé (`gap_8C164128.cpp`), mesuré |
| 8C074CDC `item_object_compute_price` | mésètes ramassés (type 4) et interrupteur de quête : pas de vente | prouvé |

## Choix : la vente seule

Nos boutiques vendent des armes rares du GC (phase 176 : `ext176_sell_weapons`). Changer 8C1C8370 mettrait leur prix
d'achat à 80. On ne touche donc que le prix de vente, 8C164128. Le GC n'a pas ce cas : ses boutiques ne vendent pas de
rare.

Avec la règle, le GC est suivi aussi pour l'arme non identifiée (8 au lieu de 1, vendue 1 au lieu de 0) : même fonction,
même lecture.

Restent différents, hors du lot : prix d'une armure commune (GC : 70 × (emplacements + 1) × (niveau + 1) en plus), disques
de technique (GC : prix × (niveau + 1) ; Ver.2 : prix × (niveau + 1)² + 500).

## Patch, option, test

- `ext/regles290/` : 8C164128 recompilée, `ext290_sale_price(&item)` au lieu de 8C1C8370 : avec `regle(25)`, arme non
  identifiée 8, arme ou armure rare (8C1C8564 `item_is_rare`) 80 ; sinon 8C1C8370.
- Détour en 8C164128. 8C1C8370 n'est pas touchée.
- `--regle-off 25`, ou l'octet 8C2B7D59 à 0.
- `tests/test_regles28x.py` : `Prix` (forme, appelants) et `PrixQemu` (neuf cas).
