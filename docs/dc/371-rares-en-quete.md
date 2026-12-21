# 371 — Règle 16 : objets rares en quête, hors ligne (phase 251)

_2026-12-21. Bloc des règles : doc 370. Règle : doc 20 §2 (« Rares pendant une quête »)._

## Relu au GC (GPOP8P)

| Adresse | Rôle | Lecture |
|---|---|---|
| 80106344 | rare permis : `mode() != 1` et pas de tricheur (805D1688, mis à 1 par 801045E8) | relu |
| 80309B74 | mode : 1 si 805D1068 ≠ 0, ou si 8029282C ; sinon 2 si 805D1FAC > 0 ; sinon 0 | relu |
| 805D1068 | objet `TChallenge` (posé par 8007xxxx, `dc_TChallenge_create`) : défi | relu |
| 805D27BC, 805D27B0 | défi à 4 (80292864 met 27BC à 1 ; 27B0 = `TChallenge4P`, 80292874) | relu |
| 805D1FAC | bataille : octet +0x108 de la commande de début de partie (80136F14), ou 1 par `battle_rules_apply_to_players` (801B1044) | relu |

Conclusion : 80309B74 rend 0 (normal), 1 (défi, à 1 ou à 4), 2 (bataille). Le GC permet donc un rare partout sauf en défi
et pour un tricheur. **Ni la quête ni le réseau n'y comptent** : en ligne aussi, le GC tire des rares en quête.

## Relu au Ver.2

| Adresse | Rôle | Niveau |
|---|---|---|
| 8C21A284 `item_drop_rare_allowed` | permis si `is_in_quest == 0`, hors défi (`challenge_mode_ctrl` 8C527F40), sans tricheur (8C4EBD54) | prouvé (`TItemDrop.cpp`) |
| 8C21A2E8 `item_drop_apply_mode_restrictions` | copie dépliée : efface un rare tiré dans les mêmes cas | prouvé (même preuve) |
| appelants de 8C21A284 | 8C2199F0 (coffres), 8C219B04 (ennemis) : seuls mots de l'image qui la visent | mesuré |
| troisième copie | aucune : 8C4EBD54 n'est lu que par ces deux fonctions, 8C164318 et 8C172808 (anti-triche) | mesuré |
| 8C05BE5C `is_offline_game` | séquence courante 15 | prouvé (`gap_8C05BE44.cpp`) |

Les copies de l'extension (phase 202 : 8C219B04 ; phase 206 : 8C21979C) appellent 8C21A284 et 8C21A2E8 par leur
adresse : elles passent par les détours.

## Écarts avec le doc 20

- Doc 20 : « permis, sauf défi ». Juste. Il manque le tricheur, gardé des deux côtés.
- La note du doc 20 (« le code interdit aussi les rares en quête en ligne ») parle du Ver.2. Le GC ne l'interdit pas.
  Ici, on garde l'interdit en ligne, sur décision (doc 21 §2) : le butin en ligne est un autre chantier.

## Patch

- `ext/regles251/regles251.cpp` : `ext251_rare_in_quest()` = `regle(16) && is_offline_game()`.
- `ext/regles251/core.json` : 8C21A284 et 8C21A2E8 recompilées de leur preuve, avec une seule modification :
  `is_in_quest == 0 || ext251_rare_in_quest()`. Détours aux deux adresses.
- Le défi et le tricheur restent interdits. Hors quête, rien ne change.
- Lié par `tools/dc/regles250.py` (`MODULES`).

## Option

`--regle-off 16`, ou l'octet 8C2B7D50 à 0 en jeu : retour au Ver.2 (aucun rare en quête).

## Test

`tests/test_regles251.py` : les deux copies remplacées par la même modification ; pas de troisième copie dans l'image ;
`regle(16)` et `is_offline_game` dans la source.
