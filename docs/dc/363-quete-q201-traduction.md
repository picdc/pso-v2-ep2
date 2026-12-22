# 363 — q201 « Dream Messenger » : traduction (phase 248)

_2026-12-21. Décision de la coordination : q201 d'abord, sans le chat (doc 362). Scripts d'étude hors dépôt :
`../scratch/p247/blocs.py`, `classe.py`, `flott.py`, `refs.py`. Gestionnaires GC lus dans l'export Ghidra (adresses
seulement) ; aucun code de newserv._

## 1. Décodage par étiquettes

Le traducteur du Labo lit le script d'un seul trait. q201 a des **données** entre ses fonctions : six tables de flottants
(étiquettes 704, 716, 729, 743, 756, 773 ; 384 à 980 octets), lues par F8DB (trajet de caméra).

Nouveau découpage : chaque bloc [étiquette, étiquette suivante) se décode seul. S'il se décode jusqu'à sa fin exacte, c'est du
code ; sinon ce sont des données, recopiées telles quelles. q201 : 904 blocs de code, 6 de données. Les 18 quêtes du Labo
n'ont aucun bloc de données : leur traduction ne change pas (test `test_quest248`).

Autres quêtes (pour plus tard) : q216 a 8 blocs de données, q239 et q494 en ont 2. **Correction du doc 362** : q216 emploie
aussi F940 (le chat), une fois.

## 2. Les 36 opcodes neufs de q201

**Vers un opcode du DC (traduction seule)** — arguments empilés au GC, en ligne au DC :

| GC | Fois | DC |
|---|---|---|
| 0x78, 0x92, 0xCC, 0xEB | 1, 1, 2, 1 | même opcode, `L` : p_talk_guild, playbgm_epi, clear_quest_board_handler, enable_bgmctrl |
| 0xC8, 0xD5, 0xD7, 0xED, 0xF2, F80B, F80C | 2, 1, 2, 1, 2, 2, 1 | même opcode, sans argument |
| 0xCB | 2 | set_quest_board_handler `L L S` |
| 0xD6 | 2 | disp_msg_qb `S` |
| F82C | 3 | lock_door2 `L L` |
| F82E | 14 | if_switch_pressed `B` (même forme) |
| 0xA1 | 1 | set_qt_failure : `W` au GC, `L` au DC (comme 0xA2) |
| 0x84, 0xF1 | 1, 1 | cam_pan, leti_fixed_camera : registre de base `B` au GC, `L` au DC |
| F903 | 8 | `let` 0x08 (même gestionnaire GC que let) |
| F94B | 10 | particle_id 0xCD (même gestionnaire GC) |

**Vers l'extension (opcodes neufs du DC)** :

| GC | Fois | Effet (gestionnaire GC) | Au DC |
|---|---|---|---|
| 0x42, 0x43 | 5, 5 | empile, dépile un registre (801F2290, 801F2258) | petite pile de l'extension ; le 0x42 du DC ne fait rien |
| F902 | 39 | registre entier ← flottant (801E8EF8) | gestionnaire F8BF |
| F908 | 2 | fadd registres (801E8EC4) | gestionnaire |
| F909, F90B | 18, 22 | fadd, fsub immédiat (801E8E90, 801E8E28) | gestionnaires |
| F928 | 3 | quatre registres = présence des joueurs 0 à 3 (801E7DDC) | gestionnaire |
| F8DB | 2 | point d'un trajet (table de données, temps) vers 4 registres (801E98B0) | **F8E8** (phase 305, doc 425) ; retiré avant, ce qui bloquait la scène |
| F8C7, F8C8, F8DA, F8DD, F8F1 | 1 chacun | effets ponctuels (801E9FDC, 801E9FAC, 801E9BEC, 801E99F0, 801EBBA4) | **sans effet** si visuels ; vérifiés en phase |
| F91B, F91C | 6, 5 | autour des scènes : sous-système du joueur +0x550 (801AF4B8, 801AF468) | **sans effet** à vérifier |
| F94C | 1 | particule sur une entité, avec hauteur (801F0BB0) | **sans effet** (visuel) |

Les « sans effet » sont listés dans TODO-essais.

## 3. Les flottants

q201 tient de vrais flottants dans ses registres : un compteur avance par pas de 0,1 et 0,2 (F909, F90B), puis F902 le
convertit en entier pour un test. Le Labo arrondissait F904 (fleti) en entier : ce serait faux ici.

Règle : F904 écrit les **bits du flottant** quand son registre est lu par un opcode flottant (F902, F908, F909, F90B) ; sinon il
reste arrondi, comme au Labo. Les 18 quêtes du Labo n'ont aucun opcode flottant : rien ne change pour elles.

## 4. Registres lus à l'exécution

Au GC, un argument empilé peut être la valeur d'un registre (`arg_pushr`). Au DC, ces arguments sont en ligne. Le Labo les
résolvait tous à la traduction. q201 en a trois sortes que la traduction ne peut pas résoudre :

| Cas | Fois | Traduction |
|---|---|---|
| `va_call` avec registres empilés | 52 | `let r_k, r` au lieu de `leti r_k, v` (r1..rn sauvés d'abord, comme au Labo) |
| `sync_register2 n, registre` | 9 | `EF n, r` : le DC lit justement un numéro de registre |
| `p_dead r, joueur dans un registre` | 1 | opcode neuf F8C4 (`qop_6A_p_dead(r, R[q])`) |

Le repli n'agit que si la résolution échoue : le Labo n'est pas touché.

## 5. Où va le code

`ext/quest248` : huit gestionnaires (F8BD à F8C4), **résidents**. Ils sont petits (quelques centaines d'octets) : un module
(phase 192) coûterait plus en chargeur et en relais. Un module ne se charge aujourd'hui qu'à l'init d'une variante de zone,
alors que q201 emploie ces opcodes dès le Labo.

Mots du jeu : 16 mots de la table des opcodes 8C3235C8 (entrées F8BD à F8C4, décodeur puis gestionnaire), tous à zéro avant.
Décodeurs du jeu : `B` 8C16C704, `B B` 8C16C730, `B L` 8C16C770.

## 6. Résultat

- q201 : 32 832 octets GC → 34 000 octets DC, 5 761 instructions, 912 étiquettes ; relue sans opcode inconnu.
- Les 18 quêtes du Labo : traduction identique à l'octet près (sommes dans `tests/test_quest248.py`).
- Branchement dans l'image et essai : phase 249, avec la carte (variante 27).
