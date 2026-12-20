# 300 — Trouver ce qui ralentit : l'afficheur de temps (phase 180, lot 1)

Plan : `specs/180-optimisation/plan.md`. Code : `ext/chrono180/chrono180.cpp`. Outil : `tools/dc/chrono180.py`.
C'est un outil de mesure : il n'accélère rien et ne change pas la logique du jeu.

## 1. Lire l'écran

Les chiffres portent sur les 30 dernières images, en millisecondes.

```text
FPS 29.9  LOST 0  OBJ 160          images par seconde ; images en retard sur 30 ; objets et monstres chargés
CPU 19.7  MAX 20.2  (5.1 + 11.8)   processeur : moyenne, pire image, (logique + dessin)
GPU 7.5  MAX 7.5  WAIT 0.0         puce graphique : moyenne, pire image ; attente du processeur
WORST  FPS 28.5  CPU 19.8  GPU 7.5 pires moyennes depuis l'entrée dans la zone
```

La première ligne passe au rouge quand au moins une image est en retard.

| Quand le jeu ralentit | Coupable |
|---|---|
| `CPU` proche de 33 ou plus, `WAIT` près de 0 | le processeur. La parenthèse dit si c'est la logique ou le dessin |
| `GPU` proche de 33 ou plus, ou `WAIT` élevé | la puce graphique |
| `CPU` et `GPU` bas | autre chose (disque, réseau) : à chercher |

Limites : `logique` et `dessin` débordent à 65 ms (compteurs d'origine sur 16 bits) ; `CPU` n'a pas ce défaut. `CPU` compte
aussi les interruptions. L'afficheur dessine quatre lignes de texte : il coûte lui-même un peu de temps.

## 2. D'où viennent les chiffres

- `njWaitVSync` (8C38D456) termine les fonctions de trame, toutes différentes. Il note son entrée (8C58D144) et sa sortie (8C58D148).
  `CPU` = de la sortie à l'entrée suivante.
- Il attend ensuite la fin du rendu précédent (`_nj_eor_flag_`), puis appelle `kmRender`. `WAIT` = cette attente.
- Le pilote Kamui mesure déjà le rendu : départ réel en 8C5B92B4, durée en 8C5B92B8. `GPU` = cette durée.
  Mesurer depuis `kmRender` serait faux : l'attente de l'écran y serait comprise (33 ms tout le temps).
- Logique et dessin : mesures d'origine du jeu, `main_task` +0x1C et +0x1E.

Deux mots changés : 8C38D590 (appel de `kmRender`) et 8C280B70 (rendu de la fenêtre principale). Code en
8C298280..8C298A04, état en 8C298E80. La règle des débuts de page est respectée (docs/dc/290 §5).

## 3. Scènes chargées

`tests/jeu/scenes.py` crée 3 PNJ en ligne (Hard), cherche la salle la plus peuplée d'une zone, lit les temps et vide la
mémoire. Le vidage est ensuite rejoué sur le banc, avec des caches simulés (200 MHz, 24 cycles par défaut).

| Scène, 3 PNJ | Monstres proches | Flycast : logique + dessin, CPU | Banc : logique + dessin |
|---|---:|---:|---:|
| Ville | 0 | 2,0 + 9,3 ; 13,5 | — |
| Forêt 2 | 5 | 3,6 + 7,0 ; 13,2 | 5,7 + ? |
| Grottes 2 | 14 | 5,7 + 6,6 ; 17,3 | **9,9 + 12,6** |
| Mines 1 | 9 | 5,2 + 11,8 ; 19,7 | **8,2 + 17,4** |
| Ruines 1 | 5 | 5,0 + 5,9 ; 13,6 | ? |

`?` : copie de la mémoire incohérente. Corrigé, avec des mesures plus sûres, dans docs/dc/301 §1-2.

- Flycast ne ralentit jamais : le ralentissement **n'est pas reproduit**.
- Le banc donne environ 26 ms aux Mines, sans le son, le réseau ni les interruptions. Il en reste 7. Une salle plus
  chargée peut donc dépasser 33 ms : **le processeur est le premier suspect**.
- Ce n'est pas une preuve. Le banc simplifie le processeur, et la durée de rendu de Flycast (7,5 ms, presque fixe) ne
  dit rien de la vraie puce. **Seule la console peut trancher.**

Où va le temps, sur le banc :

| | Grottes 2 | Mines 1 |
|---|---:|---:|
| Logique : collisions avec le décor (murs et sols) | 37 % | 37 % |
| Logique : les 3 PNJ, collisions comprises | 19 % | 27 % |
| Logique : collisions entre personnages | 13 % | 15 % |
| Dessin : monstres, joueurs et PNJ | ~70 % | ~43 % |
| Dessin : décor | 10 % | 28 % |

Les lignes se recoupent : ne pas les additionner.

## 4. Un compilateur plus récent ?

Essai sur le test des murs (8C011960), la fonction la plus chère aux Mines, dont la source est prouvée. Le jeu tourne six
images avec chaque version, puis toute la mémoire est comparée : seuls des restes de pile diffèrent.

| Version | Temps de la fonction (Grottes, Mines) | Logique entière |
|---|---:|---:|
| Originale | 100 % | 100 % |
| Même source, SHC 5.1r13 (Hitachi, le plus récent ici) | 96 %, 95 % | 99 % |
| Source réécrite sans appels, compilateur d'origine | 94 %, 95 % | 99 % |
| Source réécrite sans appels, SHC 5.1r13 | 79 %, 78 % | 95-96 % |
| Réécrite + rejet rapide, compilateur d'origine | 75 %, 78 % | 95 % |
| **Réécrite + rejet rapide, SHC 5.1r13** | **67 %, 68 %** | **93 %** |

- **Changer de compilateur seul ne sert presque à rien** (5 % de la fonction, 1 % de la logique).
- Réécrire aide, et le compilateur Hitachi en profite mieux.
- Rejet rapide : chaque triangle a un cercle englobant que cette fonction n'utilise pas. Les 22 159 triangles des quatre
  cartes tiennent dans leur cercle, à 0,0003 près ; la marge prise est 0,1.
- Le dessin ne profiterait pas d'une recompilation : il passe surtout par la bibliothèque Ninja de Sega, fournie compilée.
- Non essayé : un GCC moderne. Il faudrait le télécharger. Le gain attendu est du même ordre que SHC.
- Le banc compte une instruction = un cycle. Il ne voit ni les attentes entre instructions ni les doubles émissions :
  ces écarts sont à confirmer sur console.
- Les versions réécrites remplacent `fipr` par des multiplications : l'arrondi peut différer. Pour le niveau A (même
  résultat au bit près), il faudra garder `fipr`, ou le prouver sur des millions de cas (T3).
- **Corrigé par docs/dc/301 §4** : ces versions réécrites, et celles de SHC, diffèrent bien d'un bit sur certaines entrées.

Rien de tout cela n'est dans un disque. Brouillons : `pso/scratch/p180/` (`prof.py`, `comp/`, `vidages/`).

## 5. Vérifications

- `tests/test_code_chrono.py` (8 essais) : moyennes, pires valeurs, images perdues, changement de zone, chargement ignoré,
  tour du compteur, texte, et rien d'autre écrit en mémoire.
- Comparaison à l'original : `tests/changements/180-chrono.json`.
- Vu dans Flycast, disque avec les phases 156, 157 et 170.
- `patches/newserv/FrameTimes.s` : envoyé par un newserv local à un disque sans afficheur, en ville ; mêmes temps (Flycast).
- Suite complète : 360 tests, 0 échec, 32 sautés (surtout des fichiers GC absents de ce worktree).
