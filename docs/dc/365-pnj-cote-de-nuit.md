# 365 — PNJ de la Côte de nuit (TObjNpcEnemy 0x33) pour q201 (phase 280)

_2026-12-22. Code : `ext/npc280/` ; outil : `tools/dc/npc280.py`, appelé par `tools/dc/zone249.py`. Suite du doc 364 §4._

## 1. Le GC

- `TObjNpcEnemy` (fabrique 802D7118, objet de 0x3BC octets) : un PNJ (`TObjNpcBase`) qui dessine le modèle d'un ennemi.
  Le modèle vient d'une table de 16 entrées (80542010) que les classes d'ennemis de l'épisode I remplissent en chargeant
  leurs ressources (802D6974 et voisines). Le numéro est la rotation x de la fiche (`+0x5C` de l'objet).
- q201 met le numéro 7 aux deux PNJ. Le 7 est enregistré par `TObjEneBm3Fly` (800B2368…). La Côte de nuit (zone GC 0x22,
  `analysis/gc-tables-creation.tsv`) ne crée aucun ennemi de l'épisode I : l'entrée 7 reste vide. Le PNJ ne se dessine
  pas (son rendu sort si l'entrée est nulle), mais il reste un PNJ : collision, présence par registre, parole.

## 2. Le DC

- Sur DC, seule la ville (zone 0) a des PNJ dans `enemy_create_tables` (8C2FA308, lu dans `pso-ram.bin`).
- `ext280_npc_enemy_create` appelle `TObjNpcMaleBase_create` (8C11FBC0, PNJ 0x08 de la ville). Elle lui donne une copie
  de sa vtable (8C275D38, 2 mots + 98 slots) où le rendu (slot 2) et les ombres (slot 3) ne font rien. Les champs du PNJ
  (présence, registres, mode de parole, étiquette) viennent de la fiche, comme au GC.
- Ressources : `TObjNpcMaleBase_load_assets` (8C11FB5C, `BM_N_EBM_I_BODY.BML`, 33 248 octets, fichier du disque) dans
  la variante 27 seulement. Ailleurs, la fabrique ne crée rien.
- Branchement : une entrée (0x33) dans `ext154_enemy_create` et une paire dans `ext154_enemy_assets` (fichier
  `zone154_tables.cpp` du dossier de travail, comme la phase 193).
- Hauteur : la fiche GC est gardée (`FLYING`). Le premier PNJ (étiquette 204) flotte à 178 au-dessus de la mer : aucun sol
  sous lui, au GC non plus (collisions identiques, doc 359).

## 3. Mémoire et mots

- Extension : 8CF80000 + 309 024 octets chargés + bss 29 088 = 338 112 sur 523 264 (marge 185 152) ; `npc280.cpp` :
  code et vtable copiée (400 octets de bss).
- Mots du jeu : aucun. Tables de la zone 0x12 de l'extension : une entrée de création, une paire de ressources.
- PNJ équipiers (`ext/npc170`, `TNpcPlayer`) : rien de commun. Code à part (page 0, 8C297680), mots 8C275084, 8C10CA0C,
  8C2F9178, aucun touché ici. Test : `tests/test_npc280.py` (classe `Equipiers`).
- Image : contrôle OK ; piste 3 sha1 `25d0d4ae9732ed7c49c5f632cb815a2f2aa3ac7f` (master fb0dfdc).

## 4. Essai dans Flycast (2026-12-22, écran virtuel :93)

| Geste | Vu |
|---|---|
| q201 acceptée, étage 16 demandé | les deux PNJ créés (`TObjNpcMaleBase`, vtable de l'extension), invisibles |
| PNJ 0 | (-1385, 178, 352), présent, mode 105, étiquette 204, registre de disparition 9 |
| PNJ 1 | (-1117, 34, 307), absent tant que R157 = 0 ; R157 forcé à 1 → présent ; étiquette 0 |
| A près du PNJ 0 (joueur posé à sa hauteur) | pas de dialogue : le joueur attaque |

Pas vu : un dialogue avec ces PNJ. Le PNJ 0 est hors d'atteinte à pied, comme au GC ; le script de q201 le fait sans doute
parler par ses propres opcodes, plus loin dans la quête. Il faut jouer la quête à pied (TODO-essais).
