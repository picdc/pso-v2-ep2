# 372 — Règle 17 : mesetas perdus à la mort en bataille seulement (phase 252)

_2026-12-21. Bloc des règles : doc 370. Règle : doc 20 §2 (« Mesetas à la mort »)._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 801B8B08 `dc_player_drop_items_on_death` | hors bataille (`dc_is_battle_mode` = 0) : armes équipées seulement (ou retrait de l'arme si le drapeau 801B0BEC). En bataille : armes, puis le tas de mesetas (`dc_item_make_meseta`). |

## Relu au Ver.2

| Adresse | Lecture | Niveau |
|---|---|---|
| 8C023950 `player_drop_items_on_death` | armes (sauf drapeau « pas d'arme »), puis le tas de mesetas, toujours | prouvé (`TObjPlayer_8C01E5C0.cpp`) |
| appelant | `player_die_and_send_6x89_6x4D` seulement (mot 8C1EF430) ; pas de copie dépliée | mesuré |
| autres tas de mesetas | `item_make_meseta` 8C1C7A68 n'est appelée que par 8C023950 et `player_drop_meseta` (lâcher volontaire) | mesuré |
| 8C02B2A4 `is_battle_mode` | `ver2_features_enabled` et règles de bataille actives | prouvé |

## Écarts avec le doc 20

Aucun : « perdues en bataille seulement » au GC, « toujours lâchées » au Ver.2. Le GC a un autre écart, hors de cette
règle : hors bataille, il retire l'arme au lieu de la lâcher quand le drapeau 801B0BEC est posé. Pas repris.

## Patch, option, test

- 8C023950 recompilée de sa preuve : le tas seulement si `ext252_drop_meseta()` = `!regle(17) || is_battle_mode()`.
  Détour en 8C023950. Source : `ext/regles252/`.
- `--regle-off 17`, ou l'octet 8C2B7D51 à 0 : retour au Ver.2.
- `tests/test_regles25x.py`, classe `Mesetas`.

## Essai dans Flycast (2026-12-21)

Image `../scratch/p251` (règles 16 à 21), hors ligne, étage 1 de l'épisode 2. Le joueur meurt (PV mis à 0 en RAM, puis contact
d'un ennemi) ; « Do you wish to return to Pioneer 2? » s'affiche.

| Octet 8C2B7D51 | Objets apparus à la mort |
|---|---|
| 1 (règle GC) | `TItemWpnSaber` seul (l'arme équipée) |
| 0 (Ver.2) | `TItemWpnSaber` et `TItemMoney` (le tas de mesetas) |

Pas vu : la bataille en ligne.

## Correction (phase 293, 2026-12-22) : le compte était perdu

Défaut vu par la campagne 310 (doc 430) : avec la règle, le tas ne tombait plus, mais le compte passait quand même à 0.

| Adresse | Lecture | Niveau |
|---|---|---|
| DC 8C1EF6B8 `player_mark_dead` | met le mot +0x20 des stats (mésètes) à 0, sans condition ; appelants : `player_phase_death_enter`, `sub6x4D_handler` | prouvé (`TObjWarpBoss_8C1E7C88.cpp`) |
| GC 801CA8A0 (même rôle : drapeau 0x800, PV à 0) | ne touche pas aux mésètes | lu (Ghidra) |

Patch : 8C1EF6B8 recompilée de sa preuve ; le compte passe à 0 seulement si `ext252_drop_meseta()`, donc quand le tas
tombe. Test sous qemu : `tests/test_regles293.py`, classe `Mesetas`.

**Flycast (2026-12-22)**, image `../scratch/p293/defaut` (gc), vraie mort (PV à 0) en Forêt 1, Normal, 123 456 mésètes :
octet à 1, le compte reste à 123 456 et seul le Saber tombe ; octet à 0, le compte passe à 0 et un tas tombe.
