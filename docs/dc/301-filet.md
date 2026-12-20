# 301 — Scènes de référence et filet des optimisations (phase 180, lots 2 et 3)

Plan : `specs/180-optimisation/plan.md` §3. Aucune optimisation n'est faite ici : seulement de quoi les juger.

## 1. Les scènes (T1)

`tests/jeu/scenes.py` joue en ligne (Hard) sur un newserv local et copie les 16 Mo de mémoire : ville, quatre zones à
l'entrée et dans la salle la plus peuplée trouvée, avec 0 ou 3 PNJ, plus la mine avec 1 PNJ et le Dragon avec 3.

- Copie **d'un seul coup**, pendant que le jeu attend l'écran. Les copies du lot 1 se faisaient en 64 morceaux pendant que
  le jeu tournait : certaines étaient incohérentes, d'où les arrêts du banc aux Ruines et en Forêt. C'est corrigé.
- Le code d'origine est remis à la place de nos patchs.
- Ces fichiers contiennent du code du jeu : ils restent hors du dépôt (`pso/scratch/p180/scenes/`). Leurs sommes et leurs
  coûts sont dans `tests/scenes.csv`. Sans eux, les tests sont sautés.

## 2. Le profileur

`python3 tests/profil.py` : coût de chaque scène. `python3 tests/profil.py SCENE` : fonctions les plus chères.

Le coût est **simulé** : 1 cycle par instruction, 1 de plus par saut pris, 11 pour une division ou une racine, 24 par
défaut de cache (8 Ko d'instructions, 16 Ko de données, comme la console). Il ne compte ni son, ni réseau, ni
interruptions, ni attentes entre instructions. Il compare deux versions ; il ne donne pas le temps réel.

Logique + dessin, en ms simulées (33,3 par image) :

| Scène | 0 PNJ | 1 PNJ | 3 PNJ |
|---|---:|---:|---:|
| Ville | 2,2 + 12,5 | — | 3,7 + 16,9 |
| Forêt 2, entrée | 2,1 + 9,3 | — | 3,1 + 13,7 |
| Forêt 2, foule | 4,0 + 19,0 | — | 5,9 + 17,5 |
| Grottes 2, entrée | 2,3 + 5,5 | — | 3,6 + 11,4 |
| Grottes 2, foule | 7,0 + 6,1 | — | 7,6 + 6,9 |
| Mines 1, entrée | 2,0 + 11,9 | 2,5 + 11,0 | 3,3 + 17,0 |
| Mines 1, foule | 3,0 + 11,3 | 4,2 + 11,5 | 8,2 + 13,0 |
| Ruines 1, entrée | 3,0 + 9,0 | — | 4,8 + 14,5 |
| Ruines 1, foule | 5,6 + 6,1 | — | 13,1 + 9,0 |
| Dragon | — | — | 2,1 + 17,4 |

Les colonnes ne montrent pas exactement la même vue ni les mêmes monstres : ce sont des parties différentes.

**Première piste nette.** Ruines 1, foule, 3 PNJ : 13,1 ms de logique contre 5,6 sans PNJ. 61 % de cette logique est
`TNpcPlayer_navigate_to_anchor` (8C10E1E8) : chaque PNJ cherche à chaque image si un mur le sépare du joueur, puis un
détour. Presque tout ce temps est dans le test des murs (8C011960, 57 % cumulés, 12 appels). C'est le candidat du lot 4.

## 3. Les trois contrôles

| | Question | Outil |
|---|---|---|
| **Jumeaux** (T2) | l'original et la version modifiée jouent la même scène, même manette : la mémoire et les ordres au matériel sont-ils égaux après chaque étape ? | `python3 tests/jumeaux.py --image X.bin` |
| **Budget** (T5) | une scène ralentit-elle de plus de 2 % ? | même commande |
| **Ombre** (T3) | à chaque vrai appel d'une fonction, l'ancienne et la nouvelle partent du même état : mêmes effets ? Puis les entrées sont bousculées, bords de polygones compris | `jumeaux.ombre(...)` dans un test |

Comme la mémoire contient aussi les sommets préparés pour la puce graphique, les jumeaux vérifient aussi le dessin (T4, pour
les niveaux A et B quand l'image doit rester identique).

## 4. `fipr`, l'angle mort corrigé

Le banc calcule `fipr` comme trois multiplications et des additions. La vraie puce l'arrondit autrement. Une version qui
remplace `fipr` par `fmul` et `fadd` passait donc tous les contrôles, à tort. Dans les scènes, le dernier bit de `fipr`,
`ftrv` et `fsrra` est maintenant faussé exprès : seule une version qui garde l'instruction reste identique.

Cela corrige une conclusion de docs/dc/300 §4 : les versions réécrites y semblaient identiques sur six trames. L'ombre
montre qu'elles **ne le sont pas au bit près**, ni celles qui abandonnent `fipr`, ni celles du compilateur Hitachi, qui
fusionne multiplication et addition. Les gains mesurés restent valables, mais une version livrable devra garder les mêmes
calculs flottants, dans le même ordre.

## 5. Le filet attrape-t-il les pannes ? (T8)

Une instruction est abîmée à la fois :

| Contrôle | Abîmées | Vues |
|---|---:|---:|
| Ombre, test des murs (8C011960) | 58 | 56 |
| Ombre, recherche du sol (8C011B94) | 98 | 93 |
| Jumeaux, 59 fonctions au hasard, une scène, 25 trames | 59 | 38 |

- Murs : les 2 survivantes ne changent rien (résultat jamais lu, test toujours faux).
- Sol : 2 ne changent rien. Les 3 autres touchent des cas absents de ces cartes : sols de type 8 et 16, sols verticaux.
  **À compléter par des polygones inventés avant de réécrire cette fonction.**
- Jumeaux : ils voient la panne seulement si la scène s'en sert. Un écart d'un bit dans `njInnerProduct` est vu par
  6 scènes sur 9 en 200 trames, parfois après la 120e. Donc : **toutes les scènes, et l'ombre pour chaque fonction réécrite**.

`tests/test_code_jumeaux.py` garde tout cela : copie d'une fonction acceptée, pannes refusées, version plus lente refusée,
`fipr` remplacée refusée, coûts de l'original exacts au cycle près.

## 6. Ce que le filet ne voit pas

- Le réseau entre deux consoles (T6) et une longue partie (T7) : à faire avant une livraison.
- Le son, les chargements, les interruptions, la durée réelle et la puce graphique.
- Les monstres et les boss absents des scènes.
