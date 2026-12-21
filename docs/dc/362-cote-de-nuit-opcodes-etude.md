# 362 — Côte de nuit : opcodes des 7 quêtes (étude, phase 247)

_2026-12-21. Étude seule : ni code ni patch. Accord de l'utilisateur (relayé par la coordination, 2026-12-21) : les quêtes
`events` q201, q216, q229, q232, q239 et `vr` q222, q494 de newserv servent de source, en local seulement. Script (comptes
seulement, hors dépôt) : `../scratch/p247/ops.py`._

## 1. En bref

- Ces quêtes emploient **115 opcodes** que le traducteur (`tools/dc/quest216.py`, 18 quêtes du Labo) ne connaît pas.
  **59** n'ont pas d'équivalent sur DC : 29 de la page F9xx (absente du DC), 30 de la page de base ou F8xx.
- Même la plus petite (q229, 11 Ko) demande 27 opcodes neufs, dont 19 sans équivalent DC. Le Labo en demandait un seul
  (`get_player_room`, ext/zone216).
- Coût : **L à XL** pour les 7 ; **M à L** pour une seule. Proposition : une quête d'abord, q229 (§4).

## 2. Méthode

- Table des opcodes du GC : 804C6E78 dans `PsoV3.dol`, 768 paires {décodeur, gestionnaire}, indice `op`, `0x100 + xx` pour
  F8xx, `0x200 + xx` pour F9xx. C'est la même forme que la table du DC (8C3235C8, 512 paires, sans page F9xx).
- Format des arguments en ligne : déduit du décodeur, d'après les opcodes que `quest216` connaît déjà.
- Balayage linéaire du code de chaque quête (version anglaise, `-gc-e.bin`).

**Limite.** Le balayage déraille dans 4 quêtes (q216, q239, q222, q494) : il tombe sur un opcode sans décodeur. Un format
déduit est donc faux quelque part (par exemple un décodeur partagé dont la forme diffère). Les comptes de ces 4 quêtes sont
des minima.

## 3. Comptes

| Quête | Taille du code | Décodage | Opcodes neufs | Sans équivalent DC |
|---|---|---|---|---|
| q229 Resting at the Beach | 11 084 | complet | 27 | 19 |
| q232 Festivity On The Beach | 31 912 | complet | 39 | 27 |
| q201 Dream Messenger | 32 832 | complet | 38 | 18 |
| q216 Singing by the beach | 45 084 | interrompu | ≥ 32 | ≥ 15 |
| q239 Beach Laughter | 18 924 | interrompu | ≥ 38 | ≥ 21 |
| q494 MAXIMUM ATTACK 2 Ver2 | 37 916 | interrompu | ≥ 53 | ≥ 28 |
| q222 Seat of the Heart | 132 968 | interrompu | ≥ 76 | ≥ 42 |

Ensemble (opcodes, occurrences) :

| Catégorie | Opcodes | Occurrences |
|---|---|---|
| présents au DC (même indice) | 56 | 947 |
| absents du DC, page de base ou F8xx (0x27, 0x43 à 0x45, 0x4C, F8C7 à F8F3) | 30 | 728 |
| page F9xx | 29 | 1 608 |

Les plus fréquents : F8F3 (450 fois), F903 (404), F940 (238), F901 (157), F908 (119), F902 (98), F89A (91).
Un « présent au DC » n'est pas forcément identique : il faut vérifier, opcode par opcode, que les gestionnaires GC et DC
font la même chose et lisent les mêmes arguments.

## 4. Proposition

1. **Phase 248 : q229 seule.** Décodage sûr des 27 opcodes (formats lus dans les décodeurs du GC, sans recopier newserv),
   traduction des 8 présents au DC, gestionnaires d'extension pour les 19 autres (sur le modèle d'`ext216_op_get_player_room`).
   Changement de `quest216.py` (table `GC_OPS`, traduction) : la coordination prévient Objets.
2. **Phase 249 : la carte.** Variante 27 de la zone 18 = rendu, collisions et radar de la Côte (`jungle05_00`), ciel,
   lumière et brouillard de la zone 0x22, objets de `gsl_jungle06` (doc 359 §3). Essai : q229 de bout en bout dans Flycast.
3. Les 6 autres quêtes ensuite, une à une, si l'utilisateur le veut : chacune ajoute 10 à 40 opcodes, et q222 (133 Ko) est
   à elle seule un grand chantier.

Taille : 248 **M à L**, 249 **M**.

**Question pour la coordination.** Faut-il viser une quête (q229, la plus petite), ou les 7 d'emblée ? Je propose q229 :
c'est le moyen le plus court de rendre la Côte de nuit visible.
