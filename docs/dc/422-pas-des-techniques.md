# 422 — Pas de puissance des techniques : écrits au bon endroit (phase 302)

_2026-12-22. Corrige la phase 281 (doc 366). Parti de la remarque de la campagne 310 (doc 430) sur la règle 4 : Rabarta 16 (695) plus faible
que Rabarta 15 (960). Outil : `tools/dc/tec281.py`. Tests : `tests/test_tec281.py`. Brouillon : `../scratch/p302/`._

## 1. La règle 4 est juste

La formule haute du Rabarta donne 470 + 15 × niveau interne. Ce sont bien les valeurs du GC : `PsoV3.dol`, 804CC914 et 804CC916
(`sys/main.dol` n'est qu'un chargeur ; les valeurs n'y sont pas). C'est le niveau 15 qui était faux : 960 chez nous, 666 sur GC.

## 2. Cause

La puissance sous le niveau 16 vaut base + **pas** × niveau interne. Au DC, le pas est un immédiat dans `TTec*_init_params`. La 281 l'écrivait
là. Mais ces fonctions sont détournées vers des copies recompilées depuis les phases 183 à 187 (`ext/items176`), et 273 pour
Grants. Les huit pas de la 281 n'étaient donc jamais lus. Les bases et les formes hautes sont des tables : elles étaient bien prises.

## 3. Correction (en `--equilibrage gc` seulement)

- `tec281.recompiled_steps` ajoute une retouche à la source de chaque copie : `level * pas DC` → `level * pas GC`.
- GiFoie (8 → 26) et Megid (4 → 3), laissés de côté en 281, sont corrigés aussi. Megid n'avait pas de copie : une est ajoutée
  (détour 8C0B5A90, `ext302_megid_init_params`).
- Les huit mots morts ne sont plus écrits : 9 écarts dans l'exécutable au lieu de 17.

## 4. Vérifié en jeu

`tests/jeu/puissance302.py` crée chaque technique en jeu et lit sa puissance. Niveaux 1, 16 et 30 : égaux au GC avant et après. Niveau 15 :

| Technique | Avant | Après = GC |
|---|---:|---:|
| Foie | 460 | 810 |
| GiFoie | 372 | 624 |
| RaFoie | 518 | 658 |
| Barta | 190 | 750 |
| GiBarta | 622 | 566 |
| RaBarta | 960 | 666 |
| Zonde | 556 | 780 |
| GiZonde | 480 | 508 |
| RaZonde | 800 | 674 |
| Megid | 83 | 69 |

40 valeurs lues : 10 écarts avant, 0 après. Zonde : `init_params` appelée sur un objet de Foie (même classe de base).
Conséquence : en équilibrage gc, les techniques simples du joueur sont nettement plus fortes entre les niveaux 2 et 15.
Les mesures de la campagne 310 faites entre ces niveaux (Foie 15 à 460, 654,5 avec AGNI) datent d'avant.

## 5. Pour que cela ne se reproduise pas

- Audit de l'image : 202 écritures (mots et données), 83 détours. Seules les huit de la 281 tombaient dans une fonction détournée.
- `extension.py` (`dead_writes`) arrête la construction si une écriture tombe dans une fonction détournée.
- Tests : chaque valeur de la 281 est cherchée dans la copie que le détour appelle, après les retouches ; plus d'écriture morte.
- Limite : seules les écritures passées par le manifeste de l'extension sont vues.
