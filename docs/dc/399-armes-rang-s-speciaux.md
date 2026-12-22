# 399 — Armes de rang S : spéciaux, sources, option ep/gc (phases 278 et 279)

_2026-12-22. Étude : doc 394. Phases 275 à 277 : docs 395, 397, 398. Code : `tools/dc/srank278.py`,
`ext/srank278/`, `tools/dc/srank279.py`. Tests : `tests/test_srank278.py`, `tests/test_srank279.py`._

## 1. Spéciaux de rang S (phase 278)

### Faits du GC

Lus dans le C décompilé du DOL (hors dépôt) et vérifiés sur le code machine.

- Base des armes de rang S : constructeur 8012AA5C (vtable 804A4DC8), appelé par les 19 fabriques de rang S. Contrepartie
  Ver.2 : `TItemWpnOriginalName` (8C24C67C), base des 25 `TItemWpnOn*`.
- Le constructeur range data1[2] (le spécial de rang S, k) en +0x1F8. Puis, table de sauts 804A4EC4 (17 entrées) :

| k | Nom (newserv) | GC |
|---|---|---|
| 0 | — | rien |
| 1, 2 | Jellen, Zalure | drapeau +0x1B8 \|= 0x400000 (effet propre), spécial 0x1A |
| 3, 4 | HP-Revival, TP-Revival | rien ici |
| 5 à 16 | Burning, Tempest, Blizzard, Arrest, Chaos, Hell, Spirit, Berserk, Demon's, Gush, Geist, King's | spécial 0x1A, 0x1E, 0x12, 0x16, 0x26, 0x22, 0x0D, 0x0E, 0x28, 0x04, 0x08, 0x0B |

- L'effet propre suit le drapeau 0x400020 (8011E420, 80357DEC : sinon, table des spéciaux 804F249C).
- Slot 52 (8012A88C, attaque) et slot 61 (8012A7C0, touche, genre 2) : effet propre seulement pour k = 1 ou 2 ; sinon
  la base (8011F7B8, 8011F9A4). 8012A6E0 : k = 1 : effet {11, 16.0} ; k = 2 : {12, 32.0}.
- Slot 57 (8012A964) : k = 3 : minuterie vtable 804A0AC8, 90 ; k = 4 : vtable 804A0AA8, 90.
- **Pas de tirage au sort.** Le Ver.2, lui, tire un effet sur 9 à chaque attaque spéciale (8C24CB7C, 8C077580, 6x61)
  et crée les deux minuteries de regain (HP et TP, 150) à chaque fois (slot 54).
- Les slots du Ver.2 sont décalés de 1 : GC 52, 57, 61 = DC 51 (v49), 56 (v54), 60 (v58).
- Noms : aucun texte du GC ne nomme ces spéciaux (Jellen et Zalure n'y sont que des techniques). Le nom affiché d'une
  arme de rang S n'a pas de spécial, au GC comme au Ver.2 (8010E780, str_d_s.cpp). Rien à porter.

### Ce qui change

Cinq copies de `TItemWpnOriginalName.cpp`, avec détour (`ext/srank278/core.json`) ; table `ext278_specials`
(`srank278.cpp`). k = data1[2] (+0x138 de l'objet).

| Fonction | k = 1, 2 | k = 3, 4 | k = 5 à 16 | k = 0 ou > 16 |
|---|---|---|---|---|
| constructeur 8C24C67C | spécial 0x1A, effet propre gardé | spécial inchangé, effet propre ôté | spécial de la table, effet propre ôté | Ver.2 |
| v49 8C24C7A4 (attaque) | Ver.2 (effet propre sur les cibles) | chemin normal (8C0768DC) | chemin normal | Ver.2 |
| v58 8C24C8BC (touche) | effet propre | la base (8C07669C) | la base | Ver.2 |
| apply_special 8C24C8EC | {11, 16.0} ou {12, 32.0} | — | — | tirage du Ver.2 |
| v54 8C24C710 | aucune minuterie | HP ou TP seule, 90 | aucune | HP et TP, 150 |

- « Effet propre » = bit 0x20 de +0x1FC au Ver.2 (`weapon_set_owner_special` 8C077478), comme 0x400000 au GC.
- Les 7 classes qui ont leur propre v49 (tirs : MachineGun, RocketPunch, Shuriken, Slicer, SpreadGun, SpreadNeedle,
  TwinGun) passent par v58 à l'impact : couvertes.
- k = 0 garde le Ver.2 : les armes de rang S du Ver.2 (toujours k = 0, 8C1C9FDC) ne changent pas.
- Le spécial posé est rendu dans data1[4] par v31 (8C075F48, d'après l'analyse de decomp), comme au GC (+0x1D2). Un Ver.2 non patché verra donc
  un spécial ordinaire sur ces armes.

## 2. Sources (phase 279)

## 3. Option ep/gc des stats (phase 279)

## 4. Contrôles

- `tests/test_srank278.py` (4 tests) :
  - manifeste : motifs uniques, aucun autre crochet sur ces adresses, table `ext278_specials` égale à celle du GC ;
  - qemu, constructeur (base stubée), k = 0 à 17 et 0x90 : spécial et drapeau 0x20 ;
  - qemu, v58 genre 2 : k = 1 et 2, effet {11, 16.0} et {12, 32.0} (relevé sur la pile par une fausse v25) ; k = 0, le
    tirage du Ver.2 ; k = 3, 5, 16, la base ;
  - qemu, v54 : minuteries et durées selon k.
- v49 (k ≥ 3 : chemin normal) n'est vu que par la compilation et l'essai.
- Images : voir le journal.

## 5. Essais

Voir `docs/TODO-essais.md`.
