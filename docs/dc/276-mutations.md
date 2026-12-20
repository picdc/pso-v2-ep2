# 276 — Force des tests : campagne de mutations (phase 160, lot 10)

_2026-12-20. Tout est mesuré dans le banc d'essai, hors du jeu._

## 1. Principe

On abîme une instruction, puis on regarde si un test échoue. Chaque instruction mutable des 671 fonctions citées par
les 169 règles est essayée une fois. Elle est vue par une règle, par la comparaison automatique avec l'original, ou par rien.

    python3 tests/campagne.py -j 4              # tout, 22 minutes sur 4 cœurs ; écrit tests/campagne.csv
    python3 tests/campagne.py -j 4 reseau       # un domaine, sans écrire le fichier
    python3 tests/campagne.py --resume          # relire le dernier résultat

`tests/campagne.csv` donne, par fonction, les adresses que rien ne voit (`jamais_vues`).

## 2. Résultat

| Domaine | Fonctions | Mutations | Règles | Comparaison | Ensemble |
|---|---|---|---|---|---|
| combat | 82 | 3 675 | 86,6 % | 44,6 % | **89,1 %** |
| quêtes | 212 | 1 763 | 84,7 % | 59,6 % | **88,4 %** |
| objets | 110 | 3 447 | 77,9 % | 45,6 % | **84,1 %** |
| moteur | 50 | 1 291 | 79,0 % | 39,0 % | **83,7 %** |
| réseau | 57 | 1 421 | 72,9 % | 46,2 % | 77,6 % |
| socle | 21 | 354 | 73,2 % | 55,9 % | 77,4 % |
| sauvegarde | 40 | 2 340 | 70,1 % | 14,7 % | 73,8 % |
| menus | 112 | 3 768 | 51,9 % | 46,7 % | 70,3 % |
| **total** | 671 | 17 362 | 73,3 % | 43,0 % | **80,7 %** |

Une fonction de deux domaines compte dans les deux, mais une seule fois au total.

Objectif du plan : 80 % en combat, objets, sauvegarde et réseau. **Atteint pour combat et objets.** En brut, pas pour
le réseau ni pour la sauvegarde :

- **Réseau** : 65 mutations non vues sont dans 8C02D368, qui recopie une table sans effet. Sans elles : 81,3 %.
- **Sauvegarde** : 149 sont dans la construction de fiches temporaires, effacées aussitôt. Sans elles : 78,8 %.
  Une partie du reste n'a pas d'effet non plus : codes d'erreur intermédiaires réécrits, pointeurs jamais nuls.
  Ce tri a été fait par lecture, sur quelques fonctions seulement.

## 3. Ce que le chiffre ne dit pas

- Il porte sur les **671 fonctions citées**, pas sur tout le jeu.
- Une mutation change une seule instruction. Un patch réel peut casser autrement.
- 35 fonctions n'ont aucune instruction mutable : elles ne comptent pas.
- Les nouvelles règles de sauvegarde comparent surtout avec l'original. Une modification voulue de la sauvegarde les
  fera échouer : c'est à relire, pas forcément une erreur.

## 4. Trous connus

- Menus : clavier logiciel (8C1DF814, 127/300), touches tenues (8C01DAF0), raccourcis (8C21A600), journal (8C1DA5C0),
  menu de départ (8C1CAA0C, 4/42).
- Combat : coups reçus (8C048F80, 431/589 ; 8C047E80, 382/438). Les trous n'ont pas été triés un par un.
- Objets : chiffrage des objets pour la version 2 (8C1C9980, 8C1C9C98).

## 5. Règles ajoutées pendant ce lot (sauvegarde : 48,2 % → 73,8 %)

| Règle | Sujet |
|---|---|
| SAUVE-5 | carte occupée ; carte retirée à chaque contrôle possible |
| SAUVE-6 | fichiers écrits avec une autre clé de la console, ou par la version 1 |
| SAUVE-7 | sauvegarde coupée, erreur de salon, fiche absente |
| SAUVE-8 | sauvegarde hors ligne, étape par étape |
| SAUVE-9 | tâche de fond de la carte |
| SAUVE-10 | image préparée hors ligne |
| FICHE-7 | fichiers Guild Card anciens |
| FICHE-8 | fiches anciennes relues en entier |

**Bogue d'origine trouvé** (8C17EC58) : au salon, le compteur de sauvegardes avance en mémoire même si l'écriture n'a pas
pu commencer. La sauvegarde suivante en ligne voit deux compteurs différents et refuse (code 2). Prouvé dans le banc ;
il faut que la carte refuse juste à ce moment.
