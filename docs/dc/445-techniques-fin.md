# 445 — Fin du bloc techniques : coût en PT, bonus de classe, MST (phase 326)

_2026-12-22. Lot R2 du doc 450. Option : `--equilibrage gc`, sans octet de règle. Code : `ext/equilibrage271/eq326.cpp`,
`eq273.cpp`. Outil : `tools/dc/equilibrage271.py`. Test : `tests/test_equilibrage271.py`._

## 1. Ce qui change

**Coût en PT.** GC : base + niveau × pourcentage / 100, tronqué (niveau de base 0). Ver.2 : base + niveau / 2.

| Technique | Ver.2, niveaux 1 / 15 / 30 | GC, niveaux 1 / 15 / 30 |
|---|---|---|
| Foie | 4 / 11 / 18 | 5 / 23 / 42 |
| Gifoie | 21 / 28 / 35 | 20 / 29 / 40 |
| Rafoie | 30 / 37 / 44 | 30 / 33 / 37 |
| Barta | 6 / 13 / 20 | 4 / 20 / 38 |
| Gibarta | 21 / 28 / 35 | 25 / 32 / 39 |
| Rabarta | 30 / 37 / 44 | 35 / 37 / 40 |
| Zonde | 4 / 11 / 18 | 6 / 21 / 37 |
| Gizonde | 21 / 28 / 35 | 25 / 33 / 42 |
| Razonde | 30 / 37 / 44 | 35 / 39 / 43 |
| Grants | 30 / 37 / 44 | 45 / 60 / 76 |
| Megid | 30 / 37 / 44 | 30 / 44 / 60 |
| Resta | 15 / 22 / 29 | 15 / 31 / 49 |
| Shifta, Deband | 10 / 17 / 24 | 10 / 24 / 39 |
| Jellen, Zalure, Anti | 10 / 17 / 24 | pareil |
| Ryuker, Reverser | 10, 20 | pareil |

**Bonus de classe**, ajouté à celui de l'arme et du bouclier : FOmarl, Grants + 50 % ; FOnewm, Gi et Ra + 30 % ; FOnewearl,
Foie, Barta et Zonde + 30 %. FOmar est dans la table, mais la classe n'existe pas au Ver.2.

**MST.** Dégâts = (puissance + MST) × (1 + bonus) pour un attaquant d'identifiant < 12, comme le GC. Le Ver.2 ajoutait MST/2.
Un monstre garde MST/2 : c'est aussi la formule du GC (doc 366).

## 2. Code

| GC | Ver.2 | Rôle |
|---|---|---|
| 8022D45C, table 804CC5BC (s16 +0x10, octet +0x23) | 8C0ADF80 `tech_get_level_params` | coût ; recompilée de sa preuve, détournée |
| 801AF94C, table 804C4EA0 | `ext326_class_gain`, dans `ext273_power` | bonus de classe |
| 80013194 | 8C047E80 `TObjAction_receive_attack` | part de la MST |

- 8C0ADF80 sert au lancer, au refus et à l'affichage : un seul changement suffit. Dans la preuve, le coût est le champ
  `speed` (+0x10) ; le champ nommé `cost` (+0x14) est autre chose.
- **8C047E80 n'est ni recompilée ni détournée** : sa preuve n'est pas exacte. Elle appelle 8C04AE60 avant chaque calcul, avec le même attaquant.
  Le mot 8C047F98 de cet appel mène à `ext326_set_attacker`, qui met la constante 8C0480A0 à 1,0 ou 0,5.
- Si une phase recompile 8C047E80, ces deux mots ne seront plus lus. `test_aucun_autre_detour_sur_ces_fonctions` échoue alors.
- Les tables sont contrôlées contre `PsoV3.dol` à chaque construction (`check_dol`).

## 3. Mesures : Dolphin contre Flycast

Forêt 1, Normal, technique lancée par la palette. Classe, niveau, MST (400) et PV de la cible écrits en mémoire, des deux côtés. Cible :
un loup sur GC, un Booma au Ver.2, mêmes résistances (feu 0, lumière 20).

| Technique | Classe | GC | Ver.2, image `gc` |
|---|---|---|---|
| Foie 30 | HUmar, FOmarl (sans bonus) | 440, 42 PT | 440, 42 PT |
| Foie 30 | FOnewearl | 572, 42 PT | 572, 42 PT |
| Grants 30 | HUmar, FOnewearl (sans bonus) | 566, 76 PT | 566, 76 PT |
| Grants 30 | FOmarl | 849, 76 PT | 849, 76 PT |
| Foie 1 | FOnewearl | 132, 5 PT | 132, 5 PT |
| Grants 1 | FOmarl | 379, 45 PT | 379, 45 PT |
| Foie 30, MST 0 | HUmar | 360 | 360 |
| Grants 30, MST 0 | HUmar | 502 | 502 |

- Grants 1 sur GC : dégâts et PT viennent de deux lancers différents.
- Au Ver.2, bas niveaux : joueur rendu invincible, car les coups des Booma coupaient l'incantation. L'image d'avant la 326 le fait aussi.
- Image d'essai : construite avant le rebase, « contrôle : OK ».

qemu : coût des 19 techniques aux 30 niveaux, reste de la fiche inchangé ; bonus des 12 classes ; 8C047E80 entière, attaquants 0, 3, 11,
12 et monstre, image d'origine et image modifiée.

## 4. Écarts gardés

- Bonus de classe de portée × 2 (Resta, Anti, Shifta, Deband) : pas repris, il suppose le rayon de 60 du GC.
- Bonus de Megid de la FOnewearl : pas repris. La puissance de Megid ne reçoit aucun gain sur GC (doc 393).
- **Soins, pas dans ce lot** : le GC rend puissance + MST/2 (80013AAC), le Ver.2 puissance + MST. Le soin reste celui du Ver.2.
- En ligne avec un Ver.2 d'origine : chaque console calcule les dégâts qu'elle applique. Les chiffres peuvent différer. Pas essayé.

## 5. Non vérifié

Technique d'un monstre en jeu (qemu seulement), autres techniques en jeu, affichage du menu, jeu en ligne.
