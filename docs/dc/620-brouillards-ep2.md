# 620 — Brouillards du GC : Jungle Est, Tour, Fonds marins (phase 383)

_2026-12-29. Spec : `specs/383-brouillards-ep2/`. Suite du défaut n° 3 du doc [617](617-validation-dc-gc.md). Code : `tools/dc/fog383.py`,
`tools/dc/zone307.py`. Tests : `tests/test_fog383.py`. Banc : `tests/jeu/tour383.py`. Flycast et Dolphin seulement : pas d'essai sur console._

## 1. Résultat

- **Jungle Est** (salles 7 et 8), **Tour** (toutes les salles) et **Fonds marins**, haut et bas : le brouillard du GameCube est là, en Normal et en
  Ultimate. Les Fonds marins ont été ajoutés sur photos, avec l'accord de l'utilisateur (2026-12-29).
- L'image change par dix fichiers : `FOGENTRY.DAT`, `FOGENTRY_A.DAT` (même taille) et huit listes de décors `MAP_*D.DAT` (+8 092 octets).
  Aucun octet d'extension. Quêtes de l'image et 203 fichiers servis : identiques à l'octet.

## 2. Comment

Les cartes du GC posent des objets 0x07 (`TObjFogCollision`). Quand le joueur est dans leur rayon, le jeu passe à une autre entrée de la table de
brouillard. Le DC a cet objet et sa fabrique ; ils étaient retirés parce que leurs numéros dépassent la table du DC, qui a 64 entrées (doc 427 §3).

| Entrée GC | Place DC | Où | Couleur | Début, fin |
|---|---|---|---|---|
| 69 | 53 | Jungle Est, salles 7 et 8 | 0x152935 | −100, 300 |
| 76 | 54 | Tour, salle 30 | 0x627090 | −50, 700 |
| 78 | 55 | Tour, salles 3, 4, 10 et 20 | 0x1B2127 | −3000, 3300 |
| 79 | 56 | Tour, salles 1 et 2 | 0x0F1012 | −6000, 3600 |
| 101 | 48 | Fonds marins haut, salles 70, 71, 80, 81 | 0x16150E | −1000, 3000 |
| 102 | 49 | haut, salles 20, 21, 30, 40, 60 à 64 | 0x081420 | −70, 2000 |
| 103 | 51 | haut, salle 90 (cascades) | 0xBFEDF0 | −50, 1900 |
| 105 | 52 | Fonds marins bas, salles 70, 71, 80, 81, 90 | 0x1E1505 | 100, 1500 |
| 106 | 58 | bas, salles 20, 30, 31, 40, 41, 50 à 52 | 0x161309 | −70, 2001 |
| 107 | 59 | bas, salle 95 | 0x1E1304 | −900, 2200 |

- Le GC a un brouillard linéaire, du début à la fin. Le DC a une table de densité qui suit 1/profondeur, décrite par 8 clés au plus.
  `fog383.keys` cherche les 8 clés les plus proches de la droite : écart de 0,01 au plus.
- Un début négatif veut dire que le brouillard voile déjà le premier plan : 63 % à la salle 1 de la Tour. C'est ce qui l'assombrit.
- Jungle Est : le décor est coupé à 520 (doc 464). Ce brouillard est plein à 300, la coupe reste donc cachée.

**Ultimate : la même table.** `fogentry_a.dat` contient d'autres valeurs pour ces entrées, mais le GC ne s'en sert pas dans l'épisode 2. Son test
(80309A6C) est « Ultimate, et un drapeau à 0 », et la mesure en Ultimate rend les valeurs du Normal. Au DC, le jeu lit bien
`FOGENTRY_A.DAT` en Ultimate : les deux fichiers reçoivent donc les mêmes entrées. Une première image avait les valeurs de `fogentry_a.dat` ; la
comparaison avec Dolphin l'a montré.

## 3. Les places prises sont libres

Contrôle avant d'écrire (`../scratch/p383/places.py`) :

- **Contenu** : 48, 49, 51 à 60 sont identiques à l'entrée par défaut (47) dans les deux fichiers.
- **Code du jeu** : tous les appels de `fog_switch_entry`, `fog_push_entry` et `fog_entry_set` ont été relus dans la décompilation. Numéros écrits en dur :
  10, 11, 62 (chaîne de photons) et 63 (photon blast). La table par zone va de 0 à 17. Le reste vient des objets.
- **Objets du disque** (0x07, 0x18, 0x160 ; 216 fichiers, quêtes comprises) : entrées 1 à 17, puis 43 à 46. Aucune entre 47 et 63.
- **Quêtes du serveur** (707 fichiers, toutes versions) : aucune de 47 à 61.
- **Nos ajouts** : 57 (`ext/zone354`), 47, 42 et 14. Un test refuse tout recouvrement, et la construction s'arrête si une place n'est plus vide.

## 4. Comparaison avec le GC

Même carte, même point, même angle, Normal et Ultimate : 11 points, 22 mesures de chaque côté. Entrée active, couleur et fin lues en mémoire :
pareilles des deux côtés partout.

Photos (DC avant, DC après, GC) : `photos/brouillard-383/`, `jungle-est-et-tour-*.png` et `fonds-marins-*.png`.

Aux Fonds marins, l'effet est net dans la salle 90 du haut (voile bleu clair) et léger ailleurs : couleurs presque noires, longues distances.

Restent différents :
- le brouillard de base de la Tour au GC est l'entrée 75 ; au DC, aucun. On ne le voit que le temps d'entrer dans le rayon d'une salle ;
- le GC corrige la profondeur vers les bords de l'écran (`GXSetFogRangeAdj`), pas le DC ;
- Jungle Est : entrées 68 et 82 (salles 3 et 5), et Jungle Nord : 71 et 73, toujours retirées. Pas demandées.

## 5. Mémoire et TA

Jeu libre, un joueur, « avant » = image i448a (phase 448).

| Point | TA avant | TA après | Tas avant | Tas après |
|---|---:|---:|---:|---:|
| Jungle Est, salle 7 | 0,181 | 0,181 | 448 128 | 447 968 |
| Jungle Est, salle 8 (monstres présents) | 0,420 | 0,420 | 448 224 | 448 064 |
| Tour, salle 1 | 0,165 | 0,165 | 1 184 640 | 1 184 192 |
| Tour, salle 3 | 0,202 | 0,202 | 1 184 640 | 1 184 192 |
| Tour, salle 30 | 0,091 | 0,092 | 1 184 640 | 1 184 192 |

| Fonds marins haut, salle 71 | 0,459 | 0,440 | 340 768 | 339 552 |
| Fonds marins haut, salle 90 | 0,664 | 0,664 | 340 864 | 339 648 |
| Fonds marins bas, salle 20 | 0,418 | 0,418 | 222 912 | 221 568 |
| Fonds marins bas, salle 71 | 0,543 | 0,540 | 224 544 | 223 200 |

Coût en tas : 160 octets à la Jungle Est, 448 à la Tour, 1 216 aux Fonds marins hauts, 1 344 en bas. TA inchangé, aux monstres près. Même résultat en
Ultimate ; la salle 20 du bas n'y est pas comparable (le joueur du banc y meurt).

**Quêtes servies**, un joueur et trois PNJ, 0 refus partout. Image finale, sauf les 104 monstres de q502 (image sans les Fonds marins).
Régénérées avec le code final : 61 quêtes, 203 fichiers, tous identiques à ceux de la 448.

| Quête, étage | Monstres | Creux du tas | TA au plus |
|---|---|---:|---:|
| q494, 7 (Jungle Est) | 51 sur 95 (moitié demandée) | 150 016 | 0,541 |
| q494, 6 (Jungle Nord) | 56 sur 62, comme à la 447 | 125 568 | 0,649 |
| q494, 17 (Tour) | 24 sur 43 (moitié demandée) | 1 034 624 | 0,023 |
| q222, 17 (Tour), à un joueur | réussie, récompense reçue | 873 568 | 0,13 |
| q497, 5 | 171 sur 220 | 645 472 | 0,461 |
| q502, 10 (Fonds marins) | 104 sur 121, comme à la 447 (deux Recobox dans le mur) | 215 680 | 0,615 |
| q235, 10 (Fonds marins) | 158 sur 158, quatre essais de suite | 326 304 | 0,523 |
| q494, 10 (Fonds marins) | 108 sur 143, comme à la 447 | 138 624 | 0,573 |
| q087, 10 (Fonds marins) | 80 sur 81, comme à la 447 ; arrêtée là | 169 088 | pas refait |
| q211, 6 (Jungle Nord) | 58 sur 62 au mieux (59 à la 447) | 131 264 | 0,642 |

**q211 et q494, étage 6** : les deux Gi Gue rendus par la 447 sortent (salle 15, vagues 3 et 4 ; le second, 0x126E, vu vivant sur la nouvelle image).
La plupart des essais s'arrêtent à 56 : le banc colle le joueur au Gi Gue de la salle 15, en l'air vers (−500, −100, 224), et le joueur passe à l'étage 5
avant la fin de la vague 3. La vague 4 ne part alors pas. **Même sortie sur l'image d'avant la 383**, au même combat : c'est le banc, pas les brouillards.
La vague 2 de la salle 11 (trois Gi Gue) n'est jamais atteinte, comme à la 447. Le compte du banc prend pour morts les monstres laissés en quittant
l'étage : les nombres ci-dessus peuvent être trop hauts de deux.

**q235, coupure non expliquée.** Un essai, le premier, a été coupé par le serveur à 153 sur 158, 18 minutes après la connexion, après 60 s de silence
de la console. Les quatre suivants vont au bout, dont deux sous un guetteur de silence, qui n'a rien relevé pendant le jeu. La console envoie une
quinzaine de messages par seconde et son plus long silence normal est de 20 s. L'horloge du modem était corrigée, la mémoire bonne. Le journal du
serveur de l'essai coupé n'a pas été gardé. Cause inconnue ; pas reproduite.

**q494, étage 10** : plus de trois heures de jeu sans coupure. Deux Recobox (0xDF) de la salle 4, vague 1, restent debout et retiennent les 33 monstres des
vagues suivantes. Même nombre qu'à la 447. Même forme que q502 (doc 614 §5), mais leur place dans le mur n'a pas été vérifiée ici.
**Suite (phase 478, doc 624)** : elles sont bien dans le mur, comme au GameCube. Avec une technique, l'étage se finit (143 sur 143).

**Après fusion de master (449, 474)** : image refaite, comparée à une image de master : les dix fichiers du §1 changent, rien d'autre. Les 203 fichiers servis
sont ceux de la 449, à l'octet. Tournée des 22 points : mêmes entrées, même tas. q235 étage 10 : moitié demandée atteinte, creux 325 952. Suite complète : 1 509 tests, 0 échec.

## 6. Banc

- La Tour n'est pas dans le jeu libre du DC. `tour383.py` écrit aussi la zone de l'étage 17.
- Ses salles sont à 10 000 unités l'une de l'autre. Après un déplacement forcé, la caméra met jusqu'à une minute à rejoindre le joueur : l'écran
  est noir et l'entrée reste celle de base, sur les deux machines. Le banc attend que l'entrée change.
