# 551 — Règles GC mineures : étude, critique et invincibilité (phase 431)

2026-12-25. Suite du doc 20 §3 et §4. Une option par règle, dans le bloc du doc 370.

## 1. Les neuf règles, par rapport effet / coût

Tailles : prototypes compilés par `mwshc`, sans les branchements. Les tailles finales sont mesurées sur l'image (doc 555).

| Ordre | N | Règle | Octets | Effet pour le joueur | Risque |
|---:|---:|---|---:|---|---|
| 1 | 36 | Critique d'un joueur sur 500, toutes difficultés | 76 | 2,5 fois moins de critiques avant Ultimate | faible |
| 2 | 38 | Resta : puissance + MST / 2 | 108 | soin plus faible, surtout pour une Force | faible |
| 3 | 39 | Rayon 60 de Shifta, Deband, Resta et Anti | 148 + 100 | il faut se grouper ; aujourd'hui 476 ou 420 au niveau 30 | faible |
| 4 | 41 | Megid arrêté à la première cible | 124 | Megid ne traverse plus un groupe, sauf bonus | faible |
| 5 | 42 | Portée × 2 des bonus d'équipement et de classe | 164 | rend 120 de rayon à certaines classes et armes | faible, n'a de sens qu'avec 39 |
| 6 | 43 | Techniques interdites par classe | 180 | des techniques déjà apprises ne se lancent plus | moyen |
| 7 | 40 | Anti limité par son niveau | 372 | un Anti faible ne soigne pas tout | moyen |
| 8 | 37 | Invincibilité en ligne : 60, 60, 30, 1 pas | 120 | en Ultimate en ligne, plus de répit après un coup | faible |
| — | — | Angle de vue de 77° | 44 | vue plus large | **abandonné** |

Total sans l'angle : 1 392 octets. Tout tient : il reste 27 488 octets après la phase 437.

## 2. Angle de vue de 77° : abandonné

Mesure du TA à quatre personnages, Labo 431, Jungle Est (`tests/jeu/ta340.py`, angle changé en mémoire) :

| Angle | Pire vue | Vues au-delà du seuil de l'outil |
|---|---:|---:|
| 65° (0x2E38, Ver.2) | 0,936 de la zone du TA | 11 sur 355 |
| 77° (0x36C1, GC) | **1,050** | 70 sur 352 |

La zone déborde. Décision de l'utilisateur : ne pas le porter.

## 3. Le bloc d'options

48 octets au lieu de 32 : numéros 36 à 47 en plus. Les numéros 32 à 35 sont refusés, car le mot 8C2B7D60 sert à la règle 28.
`regle(n)` ne change pas.

## 4. Règle 36, critique

- GC 80014180 : un joueur tire sur 500 dans les quatre difficultés, un monstre sur 200.
- Ver.2 8C0477B8 : sur 500 pour un joueur en Ultimate seulement, sinon 200.
- Une seule condition changée dans la copie de la phase 352. Hors ligne.

## 5. Règle 37, invincibilité en ligne

- GC 804490D4 : 60, 60, 30 et 1 pas en Normal, Hard, Very Hard et Ultimate.
- Ver.2 : 60, et 30 en Ultimate.
- En ligne seulement, hors bataille. Hors ligne, c'est la règle 6 (60 pas).
- Chaque console compte pour son propre joueur : rien ne change pour les autres.

## 6. Tests

- `tests/test_regles352.py` : vraie `take_physical_damage` sous qemu, tirage de 0,15, chance de 50 ; joueur, monstre, en ligne, règle coupée.
- `tests/test_regles303.py` : les quatre difficultés, en ligne, hors ligne, en bataille.
- `tests/test_regles250.py` : bloc étendu, numéros 32 à 35 refusés.
