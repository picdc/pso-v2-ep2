# 271 — Invariants des objets (phase 160, lot 3)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

28 règles de plus (`tests/invariants_objets.py`), donc 60 en tout dans `tests/invariants.csv`. Elles tournent sur
l'original et sur toute image donnée à `run.py --image`, en 3 à 4 secondes sur un cœur.

| Règles | Sujet |
|---|---|
| SAC-1, 2 | 30 places, piles de 10, meseta porté borné à 999 999 ; un ajout trop grand est refusé en entier |
| SAC-3, 4 | ramasser puis jeter rend le même sac ; trier ou échanger ne change que l'ordre |
| TABOBJ-1 | table des objets vivants : triée, sans doublon |
| BANQUE-2, 4 | 60 places, piles de 10, déposer puis retirer, tasser, trier ; retrait par une quête |
| BANQUE-3 | meseta de banque : somme gardée, saisie bornée, annulation |
| EQUIP-1 | qui peut s'équiper : 9 classes × tous les objets, seuils au point près, interdictions de quête |
| EQUIP-2 | s'équiper puis se déséquiper rend les mêmes caractéristiques, pour toutes les armures, unités et mags, une arme par famille |
| PRIX-1, 2 | prix de chaque objet, achat, vente |
| BOUT-1 à 3 | tranches de niveau 1 à 200 ; les trois listes : objets qui existent, sans doublon, égales à l'original |
| OBJET-2, 3 | format V2 de chaque objet, aller et retour, forme pour la V1 ; code masqué et détection de triche |
| TEK-1 | expertise : 10 sections, arme favorite ou non |
| MAG-1 à 5 | nourrir, vie entière d'un mag, format, évolutions, cellules de mag |
| BUTIN-1 à 3 | objets laissés par ennemis et caisses, rares, règles de combat et défi |
| MEUL-1, MAT-1 | meuleuses et matériaux |

BOUT-3, MAG-4 et BUTIN-1 **comparent à l'original** : même graine, même résultat, même nombre de tirages. Une
modification voulue des boutiques, des évolutions ou du butin les casse : c'est leur rôle.

## 2. Le décor

`pso-ram.bin` contient un joueur vivant en ville, son sac, ItemPMT et les tables des boutiques, du tekker et du butin.
On n'invente donc presque rien : le joueur du vidage ramasse, s'équipe, achète et jette de vrais objets. Seules la
fenêtre de saisie et les messages de la banque sont remplacés.

## 3. Ce que fait l'original, vu en l'exécutant

**Bogues d'origine.** Les règles les connaissent et ne les corrigent pas.

- **Une place de banque perdue** (8C15BAA0 `bank_take_item_by_code`, appelée par une commande de quête) : l'objet est
  effacé, mais `bank_item_count` ne baisse pas. Mesuré : banque pleine, un objet retiré, le compte reste à 60 et le
  dépôt suivant est refusé. Tasser la banque ne le répare pas. BANQUE-4 accepte les deux comptes. Corrigé avec la
  banque de 200 places (phase 297, doc 412).
- **Le tekker plafonne à 60 %** (8C19D2DC ; peut-être voulu) : un bonus d'arme non identifiée au-dessus de 60 % est ramené à 60 %, quel que soit le
  tirage. Or la table du butin chargée (Normal, section 9) permet de 65 à 100 %.
- **Un mag perd ses points impairs** (8C1C92F8, 8C1C924C) : dans `ItemData`, le bit 0 de DEF, POW, DEX et MIND sert à
  autre chose. 501 devient 500 à chaque conversion. Jamais un niveau.
- **Un matériau de trop** (8C258C80) : à 249, le +2 donne 251. La lecture (8C04AB94) s'arrête à 250 : sans
  effet visible.

**Faits à connaître.**

- Un objet retiré du sac y reste visible jusqu'à la fin de l'image : le compte baisse tout de suite, la liste non.
  Un nouveau code ne doit pas se fier à la liste dans la même image.
- `mag_stats_add_*` peut dépasser le niveau 200 si un repas vaut plus de 100 points au niveau 199 (mesuré : 201). Les
  tables d'origine s'arrêtent à 50. À savoir avant d'inventer un repas.
- Le tekker ajoute aussi son delta aux bonus vides (genre 0). Sans effet connu : le genre décide. Il n'y a pas de
  borne basse.
- `bank_stack_tool` (8C15BB2C) ne borne pas la pile : deux dépôts de 9 donnent 18. Seul l'appelant demande la place.
- 999 999 meseta d'un coup est un objet « inconnu » pour 8C1CA500 (borne stricte) ; 999 998 est accepté.
- Les disques au-dessus du niveau 15 sont classés « version 1 » par cette même fonction, mais bien codés en V2.

**Soupçons écartés par l'exécution.**

- Le premier article de la boutique d'outils n'est jamais comparé (8C1905B8, 8C190628). Pourtant, aucun doublon en
  2 000 listes (200 niveaux × 10 sections).
- `s16_add_clamped` (8C025764) pourrait rendre trop après un malus borné à 0. Aucun objet d'ItemPMT ne le provoque,
  même avec des caractéristiques nulles.

Nos documents n'ont pas été pris en faute sur les points testés : 30 et 60 places, piles de 10, deltas de -10 à +10,
formules de prix.

## 4. Force des règles

Mutations vues dans les fonctions citées par chaque règle (`python3 tests/temoins.py`) : **2 768 sur 3 601**.

| Règle | Vues | Règle | Vues |
|---|---:|---|---:|
| SAC-1 | 58 / 77 | BOUT-3 | 389 / 478 |
| SAC-2 | 38 / 69 | OBJET-2 | 151 / 244 |
| SAC-3 | 45 / 61 | OBJET-3 | 38 / 40 |
| SAC-4 | 77 / 122 | TEK-1 | 38 / 55 |
| TABOBJ-1 | 55 / 67 | MAG-1 | 92 / 98 |
| BANQUE-2 | 187 / 228 | MAG-2 | 16 / 45 |
| BANQUE-3 | 46 / 116 | MAG-3 | 115 / 122 |
| BANQUE-4 | 13 / 16 | MAG-4 | 200 / 224 |
| EQUIP-1 | 121 / 144 | MAG-5 | 26 / 42 |
| EQUIP-2 | 37 / 48 | BUTIN-1 | 261 / 323 |
| PRIX-1 | 59 / 66 | BUTIN-2 | 7 / 8 |
| PRIX-2 | 17 / 27 | BUTIN-3 | 36 / 39 |
| BOUT-1 | 531 / 682 | MEUL-1 | 8 / 10 |
| BOUT-2 | 74 / 108 | MAT-1 | 33 / 42 |

Les mutations non vues ont été relues pour la plupart des règles. Surtout : arguments nuls jamais passés, branches
mortes du compilateur (OBJET-2), sons, messages et effets (BANQUE-3, MAG-2, MAG-5), bornes sans effet (« > 60 ? 60 »).

## 5. Limites

- Butin : seule la table Normal, section 9 est dans le vidage. Les 39 autres fichiers ne sont pas lus.
- Tekker : le sac de 100 tirages est vérifié par ses valeurs possibles, pas par ses fréquences.
- Boutiques : seules les listes des niveaux tirés (8 ou 23 sur 200) sont lues en entier.
- Les fenêtres (boutique, banque, sac, mag), les effets et les échanges en ligne ne sont pas joués.
- Nourrir un mag porté, qui peut faire lâcher une arme, n'est pas testé.
- Les mauvais réglages des disques en combat (niveau permis 0) ne sont pas essayés.
