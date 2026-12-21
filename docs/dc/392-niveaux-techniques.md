# 392 — Niveaux max de technique par classe (phase 272)

_2026-12-21. Option : doc 377 (`gc_any()`). Code : `ext/equilibrage271/eq272.cpp`._

## Le jeu

| | GC | Ver.2 |
|---|---|---|
| Règle | table de l'ItemPMT (racine +0x40), 19 techniques x 12 classes, base 0, 255 interdit (8011C3A0) | hors force : niveau > 15 refusé |
| Utilisation (8010D218 / 8C1C93B8) | refusé si 255 ou niveau > max | `!force && lv > 14` |
| Exigences (801051BC / 8C16380C) | idem, sans test d'androïde pour les disques | androïde refusé ; `!force && lv > 14` |

Exemples GC : Anti HUmar 5, HUnewearl et forces 7 ; Ryuker niveau 1 seulement ; Grants, Megid, Reverser : forces seules ;
HUnewearl et RAmarl jusqu'à 20 ; RAmar sans Jellen ni Zalure ; HUmar sans Deband ni Shifta. Androïdes : 255 partout.

## Ce qui change (`--equilibrage gc` seulement)

- `ext272_refused(p, tech, niveau)` : classe par `TObjPlayer_get_class` (8C02C320), table du GC (contrôlée contre
  l'ItemPMT à la construction, `equilibrage271.check`).
- 8C16380C (`player_check_item_requirements`) : nouveau détour, le test `lv > 14` remplacé. Le test d'androïde reste.
- **8C1C93B8** (code commun, copie `ext179` d'ext/items176) : un motif de plus, **dans la copie de travail seulement**
  (`items176-equilibrage271.json`) : la ligne `if (!player_matches_equip_flags(p, 0xFC) && lv > 14)` devient
  `if (ext272_refused(p, d->data1[4], lv))`. Plus une déclaration. Toujours un seul détour ; la règle 20 et les cas 6, 14
  ne bougent pas. En `ep`, le manifeste d'origine est lié tel quel.
- La copie est faite au moment de lier (`zone154.MANIFEST_EDITS`), donc après la fusion du Rabarta de Lieux.

## Écarts

- `player_set_technique_level_cap` (8C02CBB0, plafond 15 ou 30 du mode bataille) : gardé.
- `player_learn_technique` (8C075444) accepte jusqu'à 30 : gardé ; seul le disque est filtré, comme sur GC.
- Une classe hors 0..11 : lue comme HUmar.

## Tests

`test_niveaux_max` (qemu : 12 classes x 19 techniques, niveau max permis et suivant refusé), `test_copie_d_items176`,
`test_copie_apres_le_rabarta`, `test_tables_du_gc`.
