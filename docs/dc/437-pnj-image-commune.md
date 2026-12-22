# 437 — PNJ équipiers dans l'image commune (phase 317)

_2026-12-22. Phase 170 : [doc 290](290-pnj.md). Constat de départ : [doc 470 §2](470-essais-pas-vus.md). Code :
`tools/dc/pnj317.py`, une ligne dans `tools/dc/image260.py`. Test : `tests/test_pnj317.py`._

## 1. Ce qui change

Les patchs de la phase 170 sont maintenant dans l'image de `zone249.py`, **par défaut** : `equipiers`, `experience`,
`armes`, `ranimer`. `infini` reste éteint. Avant, il fallait `npc170.py build`, à part.

| Option | Effet |
|---|---|
| (aucune) | equipiers, experience, armes, ranimer ; 3 atomiseurs par PNJ |
| `--pnj off` | rien de la phase 170 : la piste 3 est celle d'avant la phase, à l'octet |
| `--pnj LISTE` | patchs choisis, séparés par des virgules, ou `tout` |
| `--pnj-atomiseurs N` | 0 à 10 atomiseurs lunaires par PNJ (avec `equipiers` seulement) |

Comme `--temoin-ta` : `image260.py` appelle `pnj317.configure()`, qui retire les options de la ligne de commande. Le
choix est écrit dans le journal (« phase 317 : … ») et dans `DOSSIER_DE_TRAVAIL/pnj.json`.

## 2. Où va le code

**Une unité de l'extension**, et non plus le dictionnaire japonais. Le manifeste est écrit par l'outil dans
`DOSSIER_DE_TRAVAIL/pnj317/ext.json`, puis ajouté à `zone154.INCLUDES`.

- `ext/npc170/npc170.cpp` est lié tel quel dans l'extension (8CF80000). Avec un autre nombre d'atomiseurs, une copie
  modifiée est écrite à côté.
- Les trois trampolines en assembleur (ExpShare, NpcRevive, NpcInfiniteItems) sont assemblés par l'outil, à deux
  adresses. Les octets sont les mêmes : ce code ne dépend pas de son adresse. Ils sont posés comme tableaux de mots
  (`tramp317.cpp`, généré). Le talon vide les caches sur toute la charge : du code en données s'exécute.
- Les octets changés dans le code du jeu viennent de `npc170.OLD` et `npc170.HOOKS`, sans copie. Ils deviennent des mots
  du talon, avec `expect`. Le mot qui visait un trampoline du dictionnaire vise celui de l'extension.

| Patch | Mots écrits par le talon |
|---|---|
| equipiers | 8C275084 (vtable TNpcPlayer), 8C10CA0C (pool), 8C2F9178 (table 6x69) |
| experience | 8C012980, 8C012984, 8C012988 (saut vers `npc317_exp`) |
| armes | 8C02BBA0 |
| ranimer | 8C0D9EE8, 8C03B94C (demi-mot 8C03B94E), 8C1EF654, 8C1EF5C4 (vers `npc317_spark`) |
| infini | 8C0E76D4, 8C0E76D8, 8C0E76DC (vers `npc317_infinite`) |

Image par défaut : **11 mots** de plus (655 au lieu de 644), **1 760 octets** de plus dans l'extension.

## 3. Conflits cherchés

| Où | Résultat |
|---|---|
| Dictionnaire (CODE_AT 8C297680, trampolines 8C296BA0..8C296CB0) | plus utilisé. Dans l'image, la zone ne change qu'au talon 8C296D00..8C296DDC, comme avant |
| Extension 8CF80000 | marge 98 592 → 96 832 octets (sur 61b8cec) ; **95 040** après la 354 (9391d4c) |
| Mots des autres manifestes de `ext/` | aucun ne prend ces 14 mots (test) |
| Détours : règle 6 (8C1EEA7C), 17 (8C1EF6B8), 21 et 29 (8C027910, 8C02C998, 8C029A04), demo142 (8C012884) | aucun ne recouvre nos mots ; l'outil d'extension refuse un mot dans une fonction détournée, il n'a rien dit. demo142 n'est pas dans la chaîne |
| quest323 (pool 8C10DA00 de `TNpcPlayer_execute_mode`) | autre mot ; npc170 appelle la fonction, sans la changer |
| npc280, npc313 | PNJ de quête parlants (TObjNpcEnemy, TObjNpcLappy) : autres classes |
| sauve296, banque297, temoin316 | aucun mot commun |
| `expect` | tous vérifiés par l'outil d'extension sur le relink A |

**newserv.** Le fork de l'utilisateur écrit ses trampolines en 8C296BA0..8C296CB0 et repointe les mêmes mots. Cette
zone est libre dans l'image : sa version remplace la nôtre sans casse. Même chose pour `NpcCompanions.s`, qui pose le
code d'equipiers en 8C297680 et repointe les trois mots.

## 4. Atomiseurs du PNJ et règle 29

Le PNJ ranime le joueur par 6x33 : la réanimation passe par 8C02C998, détournée par la règle 29 (doc 444).

| Image | Hors quête, sur le terrain | En quête |
|---|---|---|
| commune, règle 29 active (défaut) | **moitié des PV**, les quatre difficultés | tout (le jeu ramène en ville avant) |
| `--regle-off 29`, ou `npc170.py build` | tout ; 1 PV en Ultimate | tout |

Vu dans Flycast : 812 PV sur 1 624, en Normal et en Ultimate. Le doc 290 est corrigé.

Un PNJ ranimé par le joueur (Reverser ou atomiseur) retrouve tout : la règle 29 ne touche pas les PNJ.

## 5. Essais

**Banc** (`tests/test_pnj317.py`, 16 tests) : option (défaut, off, liste, erreurs), mots de chaque patch seul,
`expect` lus dans l'original, mêmes octets que `npc170.py`, trampolines identiques à ceux du dictionnaire. Puis
l'extension construite par `extension.py`, jouée sur le banc de `test_code_pnj.py`. Défaut contre `--pnj infini` :
recharge en ville, atomiseurs (le PNJ relève le meneur), ExpShare (80), arme gardée, NpcRevive (lueur et masque), infini.

**Image** : `zone249.py build`, équilibrage gc. « contrôle : OK ».

| | Piste 3 | Extension |
|---|---|---|
| défaut | `653230ecedab718c3769ba997922ab1cb3e78387` | 426 432 sur 523 264, marge 96 832 |
| `--pnj off` | `3bfa8c6de2b932263dd906379dee74e2b97be628` | marge 98 592 |
| défaut, sur master 9391d4c (après la 354) | `f7808849bcd9544e70fc9c05506e16f8d029a6c9` | 428 224 sur 523 264, **marge 95 040** ; 664 mots |

Les deux premières lignes : sur master 61b8cec. `--pnj off` y donne la même piste 3 que l'image du doc 470 (master 49dad6c).
Les essais Flycast ci-dessous sont faits sur l'image par défaut de 61b8cec.

**Flycast**, image par défaut, hors ligne, HUmar 1 624 PV. PNJ créé par la vraie commande 6x69 (modèle 10, « ASH ») en
Forêt 1, jeu libre. Mort par `player_phase_dispatch`.

| Essai | Vu |
|---|---|
| Mots dans la mémoire | les 11 mots posés par le talon |
| Création | le PNJ a 10 mates, 10 fluids, 3 atomiseurs |
| Mort du joueur, PNJ à 25 | relevé après 320 images, **812 PV** (moitié), le PNJ a 2 atomiseurs ; il marche ensuite |
| Idem, Ultimate | relevé, **812 PV** ; le PNJ a 2 atomiseurs |
| Arme, mort | Saber gardée ; avec le mot d'origine remis en mémoire : TItemWpnSaber au sol, plus dans le sac |
| Reverser sur le PNJ mort | lueur et curseur sur le corps ; 20 PT ; relevé, 166 PV sur 166 |
| Moon Atomizer (menu Items, Use) sur le PNJ mort | curseur rouge sur le corps ; relevé, 166 PV ; 5 → 4 atomiseurs |
| Réserve | 7 mates et l'atomiseur retirés : rien en Forêt 2 ; retour à Pioneer 2 par la fenêtre de mort : 10, 10, 3 |
| Quête 21, mort près d'un PNJ | retour en ville après 160 images ; le PNJ n'a rien fait (limite du doc 290 §6, vue) |

Photos : `pso/scratch/p160/flycast/parties/p317-a/` (hors dépôt). Commandes : `pso/scratch/p317/`.

## 6. Pas vu

- ExpShare en jeu (un ennemi achevé par le PNJ seul) : banc seulement.
- Un PNJ qui court de loin vers le joueur : en Ultimate, un PNJ créé à 700 de distance n'a pas bougé. Posé à côté,
  il a relevé le joueur. Banc : 110 de distance, bon. À revoir en vrai jeu, avec un PNJ qui suit.
- Un PNJ de quête (MOME, quête 21) après un changement d'étage forcé : il n'était plus là. Essai fait avec un PNJ 6x69.
- Console, en ligne avec le fork de newserv.
