# 553 — Rayon de 60 et portée × 2 (phase 433)

2026-12-25. Règles 39 et 42 du doc 370. Code : `ext/equilibrage271/eq433.cpp`. Hors ligne, et seulement avec `--equilibrage gc` (le défaut de
l'image), car les gains d'arme et de classe viennent de là.

## 1. Règle 39 : rayon de 60

- GC 804CC5BC : Deband, Shifta, Resta et Anti ont un rayon de 60 à tous les niveaux. Ver.2 : il grandit, jusqu'à 476 ou 420 au niveau 30.
- **Effet fort** : il faut se grouper pour soigner ou renforcer l'équipe.
- Deux endroits : le curseur de visée, qui choisit les cibles d'un joueur (8C0D98CC), et le rayon de la technique (+0x80), pour les lancers sans
  liste de cibles.
- Les gains d'arme et de bouclier de portée (phases 183 et 273) s'appliquent au rayon de 60 : 120 avec MADAM'S PARASOL.
- Star Atomizer lit les données de Resta par une autre branche du curseur : inchangé.

## 2. Règle 42 : portée × 2 des classes

GC 804C4EA0. FOmarl : les quatre techniques. FOnewearl : Resta et Anti. FOmar : Deband et Shifta. Les gains s'ajoutent : FOmarl avec
MADAM'S PARASOL, 180. Sans la règle 39, la règle 42 ne fait rien.

## 3. Tests

- `tests/test_equilibrage271.py` : dix cas (classe, arme, technique), niveaux 1 et 30, dans la technique et dans le curseur ; en ligne, inchangé.
- `equilibrage271.py check` compare le rayon et les bonus à `PsoV3.dol`.
