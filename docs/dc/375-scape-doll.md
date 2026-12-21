# 375 — Règle 21 : Scape Doll, PV et PT pleins (phase 255)

_2026-12-21. Bloc des règles : doc 370. Règle : doc 20 §2 (« Scape Doll »)._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 801B19C8 | cherche la poupée (801B1A60 : objet 01 02 52, sinon 03 09), puis 801B49FC : 801AFA6C met PV = max (+0x2B8) et PT = max (+0x2BA), sans condition ; supprime l'objet |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C02AD64 `player_use_scape_doll` | cherche 03 09, appelle 8C02C998, supprime l'objet | prouvé (`TObjPlayer_8C01E5C0.cpp`) |
| 8C02C998 `player_revive_restore_hp` | 1 PV (PT inchangés) en Ultimate, hors quête, sur le terrain, hors bataille, sauf type 3 ; sinon PV et PT pleins | prouvé |
| appelant de 8C02AD64 | `LocalPlayer_death_update` seulement | mesuré |
| autres appelants de 8C02C998 | réanimation (`TObjPlayer_revive`, `Player_revive`), rechargement, 6x32 : non touchés | mesuré |

## Écarts avec le doc 20

- Doc 20 : « 1 PV en Ultimate hors quête ». Précision : aussi sur le terrain et hors bataille seulement ; et les PT ne
  sont pas rendus dans ce cas.
- Le GC accepte aussi l'objet 01 02 52 comme poupée. Absent du Ver.2 : pas repris.

## Patch, option, test

- 8C02AD64 recompilée de sa preuve : avec `ext255_full_restore()` (= `regle(21)`), PV = max et PT = max ; sinon
  8C02C998 comme avant. Détour en 8C02AD64. Source : `ext/regles255/`.
- `--regle-off 21`, ou l'octet 8C2B7D55 à 0.
- `tests/test_regles25x.py`, classe `ScapeDoll`.
