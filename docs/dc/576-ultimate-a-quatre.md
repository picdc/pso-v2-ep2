# 576 — Ultimate de l'épisode 2 à quatre consoles (phase 444)

Demande : session de coordination. Spec : `specs/444-ultimate-a-quatre/spec.md`. Banc : `tests/jeu/quatre444.py`, par-dessus `quatre370.py` et
`boss371.py`. Image i444, construite depuis master 1ebbd9f. **Aucun changement du jeu ni du serveur.**

Conditions : A RAcaseal, B FOnewm, C RAcaseal, D FOmar, niveau 200. A crée la partie ; B, C et D arrivent en plein combat ; A s'éteint ensuite,
sauf pour Olga Flow. Résultats au §2.

## 1. Joueur caché et sans action à l'arrivée : défaut d'origine

Vu à l'étage 11 (`p444-e11-21`, `p444-e11-22`, `m462-gc1-1`, `ch41`) : A arrive, puis n'envoie plus ni pas (6x3E) ni attaque (6x43, 6x46).

Le bloc d'apparition du joueur (`+0x5B8`) porte un état en `+0x5BC` : 0 caché, 1 fondu, 2 apparu. Le fondu dure 20 images.

1. Le joueur change d'étage pendant le fondu. Le 6x22 du départ le cache.
2. À l'arrivée, `player_appear_ctrl_hide` (8C03C180) ne fait rien si l'état vaut 1. L'état n'est donc pas remis à 0.
3. `player_appear_ctrl_update` (8C03C1B8) finit le fondu et passe à l'état 2. `TObjPlayer_show` n'est appelé qu'en sortant de l'état 0 : le
   joueur reste caché, et ses attaques ne partent pas.

| Essai | État | Drapeaux de l'entité | Drapeaux du joueur | Bloqué |
|---|---|---|---|---|
| Cas naturel (`ch41`) | 2 | 0x12000000 | 0x6100000 | oui |
| Départ forcé à la première image du fondu | 2 | 0x12000000 | 0x6100000 ou 0x6101000 | 3 sur 3 |
| Vue de conversation (8C47FBA0) tenue à 1 à l'arrivée | 2 | 0x12000000 | 0x4100000 | 1 sur 1 |

Le bit 0x2000000 du joueur est ôté par le 6x22 et remis à la fin du fondu : il désigne le premier chemin. Les trois autres cas naturels n'ont que
la trace des paquets : même cause très probable, sans relevé mémoire.

Le banc attendait 240 images en ville ; dans une trace saine, il partait 11 images après la fin du fondu. `enligne.aller` attend maintenant l'état 2
(`enligne.apparu`). Le jeu n'est pas modifié (accord de la coordination) : un joueur devrait quitter l'étage dans le tiers de seconde après son apparition.

Piège du banc : `quatre444.py` et `butin438.py` écrivent l'étage du joueur (`+0x37C`) avant de partir. Écrit pendant l'état 0, il empêche
l'apparition pour toujours, car le jeu n'affiche qu'un joueur de l'étage courant. L'attente se fait donc avant cette écriture. Le troisième joueur
est encore à l'état 0 à la fin de `multi.rejoindre` ; il est apparu au relevé suivant, 600 images plus tard, avec ou sans combat (i443 et i444).

## 2. Résultats

| Essai | Image | Verdict | Fin | Tas au plus bas | Plus grand bloc |
|---|---|---|---|---:|---:|
| Étage 7 | i444 | réussi | 39 sur 39 | 303 072 | 256 448 |
| Étage 10 | i444 | réussi | 74 sur 74 | 174 560 | 174 560 |
| Étage 11, carte 21 | i444 | réussi | 78 sur 78 | 78 976 | 76 768 |
| Étage 11, carte 22 | i444 | réussi | 85 sur 85 | 140 416 | 140 320 |
| Gal Gryphon | i444 | réussi | vaincu | 267 360 | 189 888 |
| Olga Flow | i444 | réussi | vaincu | 277 888 | 169 696 |
| Gol Dragon | i443 | réussi | vaincu | 1 075 488 | 630 432 |
| Barba Ray | i443 | réussi | vaincu | 1 111 712 | 831 776 |

Les verdicts sont ceux du dernier essai de chaque ligne. Des essais d'avant ont échoué ; toutes les causes trouvées sont au banc (§1, 4, 5 et 6),
sauf la mort devant un Delbiter (§4), qui reste sans preuve.

- Butin (mode client) : sol et sacs identiques sur toutes les consoles, à chaque comparaison. 0 « Ignored error », 0 refus de `syMalloc`.
- La règle de mémoire (tas 64 Ko, bloc 32 Ko) est tenue partout. Le plus bas est la carte 21, quand D arrive. Sur l'ancienne image i443, avec le tampon
  des paquets de 56 Ko, cette carte tombait à 64 448 et 20 608.
- Gol Dragon et Barba Ray : essais sur i443 seulement. Ils y gardaient plus de 1 Mo libre ; ils n'ont pas été refaits.

## 3. Équilibre

Les joueurs gardent la défense et les PV normaux de leur classe. Leur attaque est renforcée (`--atp 1300`). Le banc remet les PV à chaque image
et tient un compte à part : soin complet sous la moitié des PV, une fois par seconde au plus, et mort simulée à 0. Ils encaissent plus que de vrais
joueurs, car ils restent au contact et n'esquivent pas.

Chaque case : pire perte en une image / soins par minute / morts simulées.

| Lieu | A (1 890 PV) | B (1 181 PV) | C (1 890 PV) | D (1 219 PV) |
|---|---|---|---|---|
| Étage 7 | 587 / 8,2 / 0 | 611 / 10,8 / 0 | 483 / 4,2 / 0 | 338 / 2,3 / 0 |
| Étage 10 | 909 / 5,4 / 0 | 918 / 6,5 / 10 | 906 / 4,4 / 0 | 943 / 5,6 / 10 |
| Étage 11, carte 21 | 923 / 10,1 / 0 | 964 / 10,4 / 19 | 913 / 7,2 / 1 | 1013 / 10,4 / 7 |
| Étage 11, carte 22 | 913 / 8,4 / 0 | 897 / 6,7 / 7 | 843 / 6,3 / 0 | 850 / 6,5 / 7 |
| Gal Gryphon | 1045 / 4,3 / 14 | 1237 / 3,8 / 16 | 1216 / 5,2 / 12 | 1216 / 3,8 / 10 |
| Olga Flow | 8563 / 3,4 / 12 | 8797 / 3,3 / 18 | 5125 / 4,0 / 7 | 8612 / 3,5 / 14 |

- Aux étages, aucun coup mesuré ne dépasse les PV d'un personnage de niveau 200 (1 025 au pire, étage 11). Les classes à 1 200 PV meurent si elles se
  soignent tard.
- Gal Gryphon : 1 216 à 1 237 au pire, donc mortel d'un coup pour B ; D n'y survit que de 3 PV.
- Olga Flow : l'onde d'épée fait 4 400 à 8 800, mortelle pour tous. C'est la valeur du GC, gardée par l'utilisateur (doc 574 §4).

## 4. Mericarol : la bombe tue aussi en Ultimate

Trois essais de l'étage 7 se sont arrêtés sur un joueur mort, PV pleins l'image d'avant. Relevé avec 30 000 PV : 30 000 puis 0 en une image, donc une
mort subite. Le même monstre a tué A, B et C en six secondes (6x89 nomme le tueur).

C'est voulu : en Ultimate, la bombe des trois variantes est une mort subite, comme au GC (doc 278 §3). Puissances : gaz 1 200, 1 050 et 1 420 ; bombe 860,
700 et 910. Une résistance de 100 ne l'arrête pas. `temple359.sans_mort_subite` ne retirait que le gaz ; `quatre444.py` retire aussi la bombe.
Une mort par cette bombe à quatre n'est donc pas couverte par les essais finis.

Une autre mort, devant un Delbiter (étage 11 carte 21, joueur D, 1 219 PV), n'a pas été revue. Au second essai, avec 30 000 PV, le pire coup sur D est
de 1 013 et aucune mort subite n'est apparue. Deux coups dans la même image l'expliqueraient ; ce n'est pas prouvé.

## 5. Écarts connus, d'origine

- **États** : en Ultimate, 8C012E2C ôte les six bits d'état du 6x0A et envoie chaque état une seule fois, en 6x9C. Il expire à l'heure de chaque
  console, et sa fin n'est pas envoyée. Le bit « confus » des Deldepth peut donc différer un moment. En épisode 1 aussi. Compté, pas jugé.
- **Réaction** (bit 0x100) : le dernier coup sur un Recon déjà mort des deux côtés peut laisser ce bit sur une seule console, à dégâts égaux. Sans effet.
- Avis : ne pas corriger ces deux points.
- **Coups croisés** : doc 603, laissés tels quels. Un cas de plus : un arrivant copie l'état du chef. Si le chef a l'avant-dernier total, deux consoles
  l'ont, et la règle de `quatre370.py` n'en attend qu'une. `quatre370.sans_croises` (phase 446) l'accepte seulement si l'arrivant a le total exact du chef et n'a
  jamais frappé ce monstre. Le coup suivant répare.
- **Coups croisés, drapeaux compris** : le 6x0A porte aussi les drapeaux du monstre (+8). Croisé, il laisse le total et les drapeaux de l'autre coup : vu à
  l'étage 7 (1 902, 0x20900200) contre (1 894, 0x20B00200). `quatre370.memes_drapeaux` l'accepte si chaque côté a exactement un des deux derniers paquets.
- **Olga Flow, arrivée après sa mort** : D a vu une forme 1 neuve, à l'état 0, qui ne démarre pas (un essai sur i443, consoles déconnectées ensuite).
- **Objet d'Olga Flow** : absent une fois sur 21. Normal : le taux le plus haut est de 87,5 %, comme au GC.

## 6. Pièges du banc

- `boss371.py` coupe la suite de B quand il éteint A. Une action de A commencée juste avant peut manquer chez B. Vu une fois (Gal Gryphon) ; rejugé avec
  l'action suivante de B : 67 actions communes, aucun écart.
- Un joueur renversé ne frappe pas pendant 300 images (phase 19) : des coups manqués isolés à l'étage 11.
- Ne pas envoyer d'ordre à une console pendant que le banc la pilote.

## 7. Pas vérifié

- Console et modem réels ; mort et retour de la ville en Ultimate à quatre ; butin fait par le serveur à quatre.
