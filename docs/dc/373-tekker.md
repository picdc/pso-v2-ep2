# 373 — Règles 18 et 19 : le tekker (phase 253)

_2026-12-21. Bloc des règles : doc 370. Règles : doc 20 §2 (« Tekker »)._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 802150E8 `dc_tekker_adjust_bonuses` | tirage, trois % changés du même écart, puis « > 100 → 100 » pour chacun |
| 80215244 `dc_tekker_adjust_grind` | si 8010E14C (étoiles de l'objet, 8010EDBC, >= 9 : rare), rien : ni tirage, ni grind, ni écart de jugement ; sinon comme le Ver.2 |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C19D2DC `tekker_adjust_bonuses` | même tirage, « > 60 → 60 » | prouvé (`str_TJudgeItem.cpp`) |
| 8C19D198 `tekker_adjust_grind` | tirage pour toute arme, borné par le grind max | prouvé |
| appelant | 8C19CFE4 `tekker_judge_weapon` seulement (un mot de pool chacune) | mesuré |
| 8C1C8564 `item_is_rare` | étoiles >= 9 (armes : ItemPMT), comme 8010E14C | prouvé (`item_8C1C82B0.cpp`) |

## Écarts avec le doc 20

Aucun sur le fond. Précision : au GC, une arme rare ne compte pas dans l'écart de jugement (le message du tekker) et
ne consomme pas de tirage. On fait de même.

## Patch, option, test

- 8C19D2DC recompilée : plafond `ext253_bonus_max()` = 100 avec la règle 18, 60 sans.
- 8C19D198 recompilée : sortie immédiate si `ext253_keep_grind(item)` = `regle(19) && item_is_rare(item)`.
- Détours aux deux adresses. Source : `ext/regles253/`.
- `--regle-off 18`, `--regle-off 19` ; octets 8C2B7D52 et 8C2B7D53.
- `tests/test_regles25x.py`, classe `Tekker`.
