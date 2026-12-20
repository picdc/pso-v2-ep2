# 302 — Test des murs plus rapide (phase 180, lot 4)

Outil : `tools/dc/murs180.py`. Code : `ext/murs180/murs180.s`. Tests : `tests/test_code_murs.py`.

## 1. Résultat

`csn_vector_test_cell_polys` (8C011960) dit si un segment touche un mur. Elle sert aux PNJ, aux monstres, à la caméra et
aux tirs. Elle est réécrite sur place : 548 octets sur 564, aucune zone libre prise sur le disque.

Le jeu reste **le même au bit près**. Temps simulés (doc 301), sur les scènes où l'écart compte :

| Scène | Logique avant | après | Image entière |
|---|---:|---:|---:|
| Ruines 1, foule, 3 PNJ | 13,1 ms | 8,3 ms | −21 % |
| Mines 1, foule, 3 PNJ | 8,2 | 6,0 | −10 % |
| Ruines 1, foule, sans PNJ | 5,6 | 4,7 | −8 % |
| Grottes 2, foule, sans PNJ | 7,0 | 6,0 | −7 % |
| Grottes 2, foule, 3 PNJ | 7,6 | 6,6 | −7 % |
| Mines 1, foule, 1 PNJ | 4,2 | 3,6 | −3 % |
| Ville, 3 PNJ | 3,7 | 3,2 | −2 % |
| Forêt 2, foule, 3 PNJ | 5,9 | 5,5 | −2 % |

Ailleurs : moins de 2 %. Aucune scène ne ralentit. Le banc ne simule pas tout : seule la console donnera le vrai gain.

## 2. Ce qui change dans le calcul

- Plus d'appel de fonction par triangle : les nombres restent dans les registres.
- Nouveau rejet : vu de dessus, un triangle dont le cercle est à plus d'une unité de la ligne du segment est écarté. Il
  écarte 47 à 77 % des triangles ; avec le test « de dos », il en reste bien moins à diviser.
- Un impact plus loin que le meilleur est écarté avant le calcul des trois arêtes.
- `fipr`, `fmac`, `fdiv` reçoivent les mêmes nombres dans le même ordre : pas d'écart d'arrondi (doc 301 §4).

## 3. Les hypothèses, et leur preuve

**Le cercle couvre le triangle.** Vrai pour les 580 480 triangles des 124 cartes : 0,001 unité de dépassement au pire.

**Sauf pour la porte du salon.** `TObjCityDoor_Lobby_build_geometry` (8C1C29D8) calcule le rayon depuis le mauvais sommet :
deux fois trop petit. L'original ne lit jamais ce rayon. Les boîtes `TObjMapCsn_init_shape` (8C1A19AC) y rangent le carré
d'une demi-largeur. Ce sont les deux seuls objets qui ajoutent des murs, par groupes de 8 triangles. Le rejet est donc coupé
dans toute cellule de 8 triangles ou moins. Aucune des 21 scènes ne montrait ce défaut : il vient de la relecture. Le test
construit porte et boîtes avec le code du jeu, et échoue si on retire l'exception.

**Personne ne relit les vecteurs de travail** 8C4800A0 à 8C48013F, qui ne sont plus écrits. Lu dans les sources des 18 autres
fonctions qui les citent : chacune écrit avant de lire.

**Les distances restent raisonnables.** À des milliards d'unités, les flottants n'ont plus de précision et le rejet peut se
tromper. Les cartes tiennent dans quelques milliers d'unités ; la marge de 1 tient jusqu'à des centaines de milliers. Deux
écarts sur 346 889 essais au hasard, avec des segments partis de x = 16 et 66 milliards : déclarés dans `180-murs.json`.

**L'arrondi. Le processeur peut arrondir vers zéro ou au plus proche. Les tests jouent les deux.

## 4. Un reste de pile envoyé à la puce graphique

`kmSetUserClipping` (8C3CAD4A) envoie huit mots, dont trois (1 à 3) jamais remplis : des restes de pile. Le matériel ne lit que
les mots 4 à 7. Ces restes changent dès qu'une fonction appelée avant change. Le filet ignore ces trois mots, et eux seuls.

## 5. Essayer

```
python3 -I tools/dc/murs180.py build --cdi $CDI --gdi GDI_DIR --chrono --with-156 --with-157
```

Patch newserv : `patches/newserv/FastWalls.s` (2OEF), essayé en ligne sous Flycast. Il pose le code en 8C298A80 et change un seul mot, 8C011284.
Il s'ajoute aux autres patchs du dépôt.

Pour comparer sur la console : même salle, d'abord le GDI du lot 1 (afficheur seul), puis celui-ci.

## 6. Suite possible

Dans la scène des Ruines, les PNJ cherchent toujours leur chemin à chaque image. Le faire une image sur deux, à tour de rôle,
gagnerait encore, mais **changerait un peu leur marche** : niveau B du plan, à décider par l'utilisateur.
