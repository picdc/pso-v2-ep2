# 329 — Parasitic gene "Flow" (phase 211)

_2026-12-21. Spec : `specs/211-flow/`. Suite de [328](328-fatsia.md) ; mécanisme des combinaisons : [295](295-combinaisons.md)._

## 1. Objet
- GC 030E01 (id GC 0x4C, prix 80) → DC 030E68, id 0x335, dans la seconde plage d'outils de `combi179.cpp` (0x5C à 0x68).
  Bit « Use » ajouté, comme les autres outils de combinaison. Pas vendu.

## 2. Combinaisons du GC (ItemPMT, faits)

| Arme équipée | Résultat | Grind min. | Niveau min. | Ici |
|---|---|---|---|---|
| Rod, Pole, Pillar, Striker (000B00 à 03) | DARK BRIDGE (GC 009F00, DC 000B07) | 75, 50, 30, 20 | 100, 110, 120, 130 | repris |
| Sword … Calibur (000200 à 04) | DARK FLOW (009D00) | 46, 32, 18, 16, 10 | 100 à 140 | plus tard (DARK FLOW) |
| 000904 | DARK METEOR (009E00) | 10 | 140 | plus tard (DARK METEOR) |

- `COMBI_LATER` = {DARK FLOW, DARK METEOR} : lignes écartées, à reprendre avec ces armes. 155 lignes.
- Comme pour toute combinaison, le joueur doit pouvoir équiper le résultat (DARK BRIDGE : MST 900).

## 3. Butin
- 030E01 revient dans les rares de l'épisode 2. Plus aucun rare du GC n'est retiré (« retirés : [] »).

## 4. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_combinaisons`) | Rod +75 niveau 100 ; +74 ; niveau 99 ; Sword | permis ; grisé ; grisé ; grisé |
| Flycast, FOnewearl MST 650 | Flow sur Rod +75 | grisé (DARK BRIDGE demande MST 900) |
| Flycast, FOnewearl MST 900 | Flow sur Rod +75 | DARK BRIDGE, équipée, modèle vu |

Pas vu : Flow au butin en jeu, jeu en ligne.

## 5. Contrôles
Image `zone193.py` (master 9ef36fd) : « contrôle : OK », piste 3 sha1 `305af8747255408db0e619936fe15fcf699c828e`.
Extension : 206 272 octets libres. ItemPMT : 30 528 octets sur 38 912.
