# 447 — Les 20 recettes de Montague (phase 328)

_2026-12-22. Lot R6 du doc 450, suite du [446](446-armes-montague.md). Outil : `tools/dc/quest328.py`. Test : `tests/test_quest328.py`._

## 1. Le manque, langue par langue

| Script du Ver.2 | Recettes d'origine | Ajoutées | Total |
|---|---:|---:|---:|
| Anglais, quêtes 20 et 21 | 12 | 8 | 20 |
| Français, espagnol, japonais, quêtes 20 et 21 | 6 | 14 | 20 |
| Allemand, quête 20 | 6 | 14 | 20 |
| Allemand, quête 21 | 5 | 15 | 20 |

- **Écart de langues** : hors anglais, le Ver.2 n'a que les matériaux 030D00 à 030D05. Il y manque aussi 030E00 à 030E05.
- **Défaut d'origine** en allemand, quête 21 : le test de 030D05 (SHIELD OF DELSABER) range son résultat dans le registre 64 et lit le 204.
  L'échange n'a donc jamais lieu. L'instruction reste ; un test correct est ajouté plus loin.

## 2. Recettes ajoutées

| Matériau DC | Arme | Code DC | Ajoutée en |
|---|---|---|---|
| 030D05 | SHIELD OF DELSABER | 01021A | allemand, quête 21 |
| 030E00 | S-RED'S BLADE | 006200 | F, G, J, S |
| 030E01 | DRAGON'S CLAW | 006000 | F, G, J, S |
| 030E02 | HILDEBEAR'S CANE | 005300 | F, G, J, S |
| 030E03 | HILDEBLUE'S CANE | 005400 | F, G, J, S |
| 030E04 | BARANZ LAUNCHER | 006700 | F, G, J, S |
| 030E05 | BELRA CANNON | 004D00 | F, G, J, S |
| 030D09 | GI GUE BAZOOKA | 00070D | cinq langues |
| 030D0A | S-BERILL'S HANDS #0 | 00030C | cinq langues |
| 030D0B | G-ASSASSIN'S SABERS | 00030D | cinq langues |
| 030D0C | BOOMA'S CLAW | 000D06 | cinq langues |
| 030D0D | GOBOOMA'S CLAW | 000D07 | cinq langues |
| 030D0E | GIGOBOOMA'S CLAW | 000D08 | cinq langues |
| 030D0F | GAL WIND | 000519 | cinq langues |
| 030D10 | RAPPY'S FAN | 000518 | cinq langues |

## 3. Comment

- La chaîne de tests finit à l'étiquette 426, un saut vers « apportez-moi des matériaux ». Cette étiquette mène maintenant aux tests
  neufs, qui finissent par le même saut. **C'est la seule étiquette d'origine changée ; le code d'origine est gardé à l'octet.**
- Code neuf en fin de script, étiquettes neuves en fin de table : 3 par recette.
- Une recette neuve copie les deux blocs de la première recette du même script (matériau pris, puis fondu, dialogue et arme).
  Changent : le matériau, l'arme, et la fenêtre « arme reçue », prise au GC dans la même langue.
- L'outil lit quels matériaux le script échange déjà, et ajoute les autres. Il refuse un script qui n'arrive pas à 20.
- Taille : environ 5 Ko de plus en anglais, 9 à 10 Ko ailleurs. Le plus gros script fait 25 Ko environ.
- Comme à l'origine, le matériau est pris avant l'arme. Sac plein : message d'origine, et le matériau est perdu.

## 4. Contrôles

- `tests/test_quest328.py` joue la chaîne des dix scripts : chacun des 20 matériaux est pris et donne son arme ; rien dans le sac, le
  dialogue d'origine.
- Construction de l'image : les dix scripts sont relus, 20 recettes chacun.
- Suite complète sur copie propre : 1083 tests, 0 échec, 17 sautés.

## 5. Vu en jeu (Flycast, quête 20 anglaise)

- Les huit matériaux 030D09 à 030D10 sont échangés l'un après l'autre. La fenêtre « Got … ! » donne la bonne arme huit fois.
- Le matériau est bien retiré : le script passe au suivant à la conversation d'après.
- **Une seule arme par partie de quête**, comme à l'origine (registre 16). Pour l'essai, ce registre a été remis à 0 entre deux échanges.
- Trois raccourcis d'essai, en mémoire seulement : la quête lancée depuis une autre ligne du menu, le registre 15 (« déjà rencontré »)
  mis à 1, le registre 16 remis à 0.
- Pas vu : la quête 21, les autres langues, l'arme neuve dans le menu du sac, la console, le jeu en ligne.
