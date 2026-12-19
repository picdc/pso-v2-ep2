# 263 — Invariants de la sauvegarde et de la progression (phase 160, lot 4)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

16 règles de plus (`tests/invariants_sauvegarde.py`), donc 32 en tout dans `tests/invariants.csv`. Elles tournent sur
l'original et sur toute image donnée à `run.py --image`, en 3 à 5 secondes sur un cœur.

| Règles | Sujet |
|---|---|
| FICHE-1 à 3 | fichier identique à celui de l'original, relu identique, refusé si un octet est abîmé ; fiche neuve |
| FICHE-4, 5 | bornes d'une fiche importée ; conversion d'une fiche de la version 1 |
| FICHE-6 | fichier des Guild Cards |
| SAUVE-1 à 4 | les cinq chemins de sauvegarde en jeu, et la sauvegarde hors ligne entière |
| BANQUE-1 | banque vers fiche et retour |
| DRAP-1, 2 | les 1 024 drapeaux × 4 difficultés, un par un ; numéros hors bornes |
| ZONES-1, DIFF-1, QUETES-1 | zones, difficultés et quêtes ouvertes par les drapeaux |

## 2. La fausse carte mémoire

Deux routines SH-4 de 40 octets remplacent `buLoadFile` et `buSaveFile` : elles copient un fichier en mémoire. Le jeu
enchaîne donc lui-même lecture, contrôle, chiffrement et écriture. La présence de la carte et du fichier est choisie
par l'essai. Le pilote de la carte, l'horloge et l'écriture physique **ne sont pas testés**.

La fiche de départ vient de `pso-ram.bin` : une vraie partie, avec son joueur en mémoire.

## 3. Ce que fait l'original, vu en l'exécutant

- **En ligne, le fichier contient 0 meseta porté** et la marque « partie en cours » (bit 0). C'est la protection
  contre la copie d'objets : couper la console en ligne fait perdre ce meseta.
- **Hors ligne**, `char_file_update_vmu_image` enlève la marque et garde le meseta.
- Un fichier d'un autre personnage (date de création), un fichier plus récent (compteur) ou un fichier vide n'est
  jamais écrasé. Un fichier **plus ancien** l'est par trois chemins : `char_file_force_save`,
  `char_file_save_reload_check`, `char_file_save_inventory_only`.
- Ces contrôles ne regardent que l'en-tête. Un fichier du bon personnage dont la somme est fausse est remplacé.
- **Hors ligne, au sixième refus de suite, le jeu écrit quand même** (`TAdVmuSaveCheck_run_task`,
  `vmu_save_check_counter`), même sur le fichier d'un autre personnage. À savoir si l'on change de carte.
- La somme du fichier Guild Card ne couvre que 0x16FC octets sur 0x3314 (la taille de la fiche, sans doute recopiée).
  Une carte abîmée plus loin n'est pas détectée. Les règles ne l'exigent donc pas.

Ce sont des faits d'origine : les tests les figent, ils ne les corrigent pas.

## 4. Force des règles

Mutations vues dans les fonctions citées par chaque règle (`python3 tests/temoins.py -j 4`) :

| Règle | Vues |
|---|---:|
| FICHE-1 | 145 / 259 |
| FICHE-2 | 29 / 33 |
| FICHE-3 | 11 / 17 |
| FICHE-4 | 60 / 108 |
| FICHE-5 | 55 / 119 |
| FICHE-6 | 75 / 183 |
| SAUVE-1 | 68 / 262 |
| SAUVE-2 | 63 / 217 |
| SAUVE-3 | 234 / 730 |
| SAUVE-4 | 71 / 366 |
| BANQUE-1 | 11 / 17 |
| DRAP-1 | 104 / 126 |
| DRAP-2 | 34 / 126 |
| ZONES-1 | 11 / 18 |
| DIFF-1 | témoin seul |
| QUETES-1 | 64 / 67 |

Chaque ligne se lit seule : une même fonction est souvent citée par plusieurs règles, qui se complètent (DRAP-1 et
DRAP-2, SAUVE-1 et SAUVE-2). Une mutation non vue n'est pas toujours un trou : certaines ne changent rien de visible,
par exemple la préparation d'un tampon aussitôt recouvert.

## 5. Limites

- `TAdVmuSaveCheck` est joué sans ses fenêtres (remplacées) ; les menus d'erreur ne sont pas parcourus.
- Les essais de coupure pendant l'écriture ne sont pas possibles ici.
- Les caractéristiques d'une fiche de la version 2 ne sont pas bornées au chargement par l'original : seule la
  conversion depuis la version 1 appelle `char_file_clamp_stats`.
