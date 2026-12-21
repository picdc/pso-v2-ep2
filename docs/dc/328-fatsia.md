# 328 — FATSIA (phase 210)

_2026-12-21. Spec : `specs/210-fatsia/`. Suite de [327](327-mags-niveau-100.md)._

## 1. Objet
- GC 005601 (classe 0x56, variante 1 ; id GC 0x1AB, modèle 85, texture 215) : PLANTAIN LEAF d'une autre texture.
- DC : variante 1 du groupe 0x56 (PLANTAIN LEAF), id 0x334, modèle et texture aux entrées 0x128 et 0x12F des archives.
- Liste `LATE_WEAPONS` de l'outil : armes ajoutées en fin d'ids et d'archives, pour garder les ids et entrées des phases
  d'avant (les armes de `WEAPONS` ont des ids au milieu de la liste).
- Table de `items176.cpp` : 55 armes ; la boutique ne tire que les 54 premières (`SHOP_WEAPONS`) : FATSIA, rare, n'est pas vendue.

## 2. Bonus de MST
- La fiche d'arme V3 a un champ « mst » ; la V2 non. Le DC donne la MST d'une arme par `stat_boost` (stat 5 = MST) :
  Wand (5, 0, 10, 0), PLANTAIN LEAF et STORM WAND:INDRA (5, 0, 20, 0). Le GC a vidé ces entrées (8, 15) et porte « mst ».
- L'outil traduit « mst » en une entrée (5, 0, n, 0) ; pour FATSIA : n = 20, entrée 15 du DC, déjà présente. Une arme GC avec
  « mst » et un autre bonus serait refusée.

## 3. Combinaison et butin
- Magic Water sur FATSIA équipée : PLANTAIN HUGE FAN (ligne écartée en phase 205, `COMBI_LATER`, maintenant vide). 151 lignes.
- FATSIA revient dans les rares de l'épisode 2 ; seul Parasitic gene "Flow" (030E01) reste retiré.

## 4. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_combinaisons`) | Magic Water sur FATSIA | permis (grisé avant) |
| Flycast, FOnewearl MST 650 | équiper FATSIA | MST 670, TP max 1273 → 1303 (comme PLANTAIN LEAF), MST requise 590, modèle du GC vu |
| Flycast | Magic Water | PLANTAIN HUGE FAN, équipée |

Pas vu : FATSIA au butin en jeu, jeu en ligne.

## 5. Contrôles
Image `zone193.py` (master 3779016) : « contrôle : OK », piste 3 sha1 `9f588d965297d3d804920e4ae79dc5c3c5b8d47b`.
Extension : 206 304 octets libres. ItemPMT : 30 528 octets sur 38 912.
