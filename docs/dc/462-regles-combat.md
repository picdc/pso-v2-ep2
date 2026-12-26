# 462 — Règles 10 à 14 : combat (phase 352)

_2026-12-22. Lot R5 du doc 450, première partie. Code : `ext/regles352`, `ext/regle236` (règle 11). Tests : `tests/test_regles352.py`.
Brouillon : `../scratch/p352/`._

## 1. Règles

| N | Règle | Ver.2 | GC (lu dans `PsoV3.dol`) |
|---|---|---|---|
| 10 | Bonus % natif, bête, machine, sombre | sur toute l'attaque | sur l'ATP minimale de l'arme seule (80014180) |
| 10 | Shifta, Jellen | sur l'ATP propre, l'arme et son écart | sur l'ATP propre et l'écart, pas sur le minimum de l'arme (80018A08) |
| 11 | Jellen, Zalure | −(niveau + 10) % | −(1,3 × niveau + 10) % (80014EEC) |
| 12 | Poison, toutes les 45 images | PV / 450 | PV / 150, plus 0, 2, 5 ou 10 selon la difficulté (80017218) |
| 13 | Précision à distance | −distance / 500 | −distance / 300 ; Rangers : aucune perte (80015E60, classe 0x40 en 801B5958) |
| 14 | Piège d'androïde, dégâts | 700 × zone × (1, 3, 5, 7) selon la difficulté | 1 400 × zone × (0,1 + 0,01 × niveau) (8017035C, table 80441F90) |

- Les règles 10 à 13 valent pour les monstres aussi, comme sur GC. Le poison ne tue pas.
- « PV » : PV courants, sur les deux jeux.
- **Défaut du portage corrigé par la règle 14** : le Ver.2 ne connaît pas les zones de l'épisode 2 et y donne 0 dégât. La table du GC
  les couvre (Temple 1 ; Vaisseau 1,15 ; Montagne, Jungle et Côte 1,3 ; Fonds marins, Tour et Côte de nuit 1,45 ; arènes et Labo 0).
  Ici ces zones ont un seul numéro (0x12) : le facteur suit la variante de carte. Corrigé le 2026-12-24 : les variantes 23 à 26 (cartes
  `_02` du Temple et du Vaisseau, quêtes 5-3 et 6-3) avaient 0 ; elles ont 1 et 1,15, comme leur zone sur GC. Règle coupée ou en ligne : 0 en épisode 2 jusqu'à la phase 369, qui donne la formule du Ver.2 avec ces facteurs (doc [567](567-regles-de-zone.md)).

## 2. Écart au GC, voulu

Hors ligne seulement, comme les règles 6 à 9. En ligne, chaque console refait les tirages et les dégâts.

## 3. Code

- Cinq fonctions recompilées et détournées : 8C043D18, 8C0477B8, 8C045908, 8C04686C, 8C0FE010. Une ou deux lignes changent dans chacune.
- Règle 10 : tous les calculs de Shifta et Jellen partent de `base_atp` (+0x1A2). Il suffit d'y mettre l'ATP propre. L'ATP
  courante sans effet ne change pas. L'octet agit au prochain calcul des stats (équipement, niveau), pas tout de suite.
- Règle 11 : dans les deux copies de la règle 0 (8C047288, 8C0473EC). La comparaison « plus faible » suit la même formule.
- Couper une règle : `--regle-off N`, ou 0 dans l'octet 8C2B7D40 + N.
- Mots du jeu modifiés : cinq détours. Extension : charge jusqu'à 8CFDA620, bss jusqu'à 8CFE6640 (+5 216 octets sur la phase 351).

## 4. Vérifié en jeu (Flycast, hors ligne, HUmar niveau 200)

| Essai | Règle active | Règle coupée |
|---|---|---|
| Poison, 1 420 PV, Normal | −9 | −3 |
| Poison, 1 420 PV, Ultimate | −19 | −3 |
| Base de Shifta (ATP propre 912, arme 45) | 912 | 957 |
| Piège au Temple | 2 926 | 0 |
| Piège à la Jungle Est | 3 803,8 | 0 |

Les pièges ont été créés par un appel direct à 8C0FE5BC : le personnage d'essai n'est pas un androïde.

## 5. Vérifié sous qemu-sh4 seulement

- Règle 10, dans la vraie fonction de dégâts : ATP propre 600, arme 400, bonus 50 % : 240 au lieu de 300. Avec Shifta 50 % : 1 300 au lieu de 1 500.
- Règle 11 : −47,7 % au lieu de −39 % (puissance 29). Règle 13 : perte par unité, Ranger, autre joueur, monstre.
- Pas de relevé Dolphin : formules et tables lues dans le code du GC.

## 6. Suite du lot

Gel et choc reçus d'un ennemi (règles 15 et 30) : phase 353, doc 463.
