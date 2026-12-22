# 403 — Règles 26 et 27 : invincibilité et « PV bas » du mag (phase 291)

_2026-12-22. Spec : `specs/291-mags/spec.md`. Bloc des règles : doc 370. Règles : doc 20 §6._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 8011318C `mag_invincibility_start` | `((synchro + QI) / 3 + 40) * 30` en +0x1D0, puis « > 900 → 900 » (80113204) |
| 801134E8 `update_equipped` | sur le terrain seulement : 80112904 (déclencheurs), puis 801127C0 (choix de l'effet) |
| 80112904 | PV (+0x32C), PV max (80076AE0) ; coup = PV gardés (+0x1DC du mag) − PV, si les PV baissent ; PV gardés = PV. Drapeau 1 (PV bas) si `PV * 10 < PV max` et `PV max <= 5 * coup` |

Conséquence de la borne : le minimum de la formule est 40 × 30 = 1 200. Au GC, l'invincibilité dure donc toujours
900 images (30 s).

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C07DD04 `mag_invincibility_start` | même formule, sans borne : 1 200 à 4 380 images | prouvé (`TItemMag.cpp`) |
| 8C07E398 `mag_check_activation_triggers` | PV bas si `PV max / PV > 10` (PV > 0) ; pas de coup | prouvé |
| appelants | 8C07DD04 : `mag_effect_invincibility` ; 8C07E398 : `TItemMag::update_equipped` | mesuré |

## Écarts avec le doc 20

- Doc 20 : « PV ≤ 9 % environ » au Ver.2. Juste (division entière : 1000 / 91 = 10, pas de déclenchement).
- Le coup du GC n'est pas un coup : c'est la baisse des PV entre deux passages (une image). Deux coups dans la même
  image comptent ensemble.
- Au GC, le test se fait aussi à 0 PV : une mort par un gros coup lève le drapeau 1, choisi avant celui de la mort. On
  garde le test du Ver.2 (PV > 0) : la mort garde son effet.
- Vu en passant, hors du lot : au GC, la mort ôte 5 de synchro au mag (80112904, appel de 8011425C `mag_stats_add_synchro` avec -5). Pas repris.

## Patch, option, test

- `ext/regles291/` : 8C07DD04 recompilée, borne `ext291_frames_cap()` (900 avec `regle(26)`). 8C07E398 recompilée :
  `ext291_low_hp(mag, PV, PV max)` à chaque passage. Le mag du Ver.2 n'a pas de champ libre pour les PV gardés : une
  table de 8 cases (mag, PV) dans le bss de l'extension. Un mag inconnu prend une case, sans coup la première fois.
- Sans la règle 27, la fonction rend `PV max / PV > 10`, comme le Ver.2 (et suit quand même les PV).
- Détours aux deux adresses. Les fonctions de mag de la phase 209 (`ext/items176`) ne sont pas les mêmes.
- `--regle-off 26`, `--regle-off 27` ; octets 8C2B7D5A et 8C2B7D5B.
- `tests/test_regles28x.py` : `Mags` (forme, appelants), `MagsQemu` (durées ; suite de dix passages, deux mags).
