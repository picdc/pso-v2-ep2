# 564 — Barba Ray à deux en ligne (phase 366)

_2026-12-26. Étape 5 du doc [544](544-ep2-plusieurs-humains.md), deuxième boss. **Extension : 0 octet, il reste 25 472 octets.** Le code est dans
le module de l'arène, `ZONE173_CODE`. Un fichier de carte change (§3). Version du disque (0x2A) et sauvegarde : inchangées._

> **Image et cartes du serveur vont ensemble.** À partir de cette phase, les anciennes cartes du serveur (`system/maps/dc-v25-ep2`) ne vont plus avec
> la nouvelle image, ni l'inverse : les identifiants du Gol Dragon seraient décalés de 28. À refaire avec `newserv_export.py --maps`,
> à contrôler avec `newserv_export.py --verifier DOSSIER`.

> **Pas d'image des phases 365 ou 366 pour jouer les boss à plusieurs** : le chef qui sort de l'arène et revient soigne le boss. Corrigé en phase 366b (§8).

## 1. Principe

Comme le Gol Dragon (doc [563](563-gol-dragon-a-deux.md)) : le chef de l'étage choisit chaque action et l'envoie en **6x19**, l'autre la joue. Le relais
`ext365_boss_net` est le même. Hors ligne, rien n'est envoyé.

Ce qui change avec ce boss :

- **Ses points ne voyagent pas.** Il a 20 000 PV fictifs, remis au plus haut après chaque coup, comme De Rol Le. Un 6x0A ne porte donc que le dernier
  coup. Le chef joint à chaque action les points du corps et de la carapace, et les articulations brisées.
- **Certaines actions sont longues.** Le chef rappelle l'action en cours toutes les 150 images. Celui qui arrive la prend ; les autres n'en gardent que
  les points.
- **Écrevisses.** Leur identifiant était « le plus haut libre ». S'il en restait une sur une seule console, les suivantes n'avaient plus le même. Il
  dépend maintenant du rang dans le script et de la place.
- **Joueur d'un autre étage.** Il garde sa place dans la liste des joueurs. Le boss ne le vise plus, et ses pointes, son onde et ses écrevisses l'ignorent.

## 2. Le paquet

| Octets | Contenu | Au GC (6xA9, 6xAA) |
|---|---|---|
| 4, 5 | phase, rang dans le script | oui |
| 6 | couloir ; cible | cible seulement |
| 7 | graine de hasard : point visé sans joueur vivant | non |
| 8 à 11 | points du corps, de la carapace | non |
| 12, 13 | articulations brisées, tentacules rentrées, carapace brisée, rappel, motif des balles | non |
| 14, 15 | une articulation par envoi : numéro, points en seizièmes ; numéro du chef (phase 366b) | non |

## 3. La fiche du boss : 47 enfants

Le boss utilise 46 identifiants après le sien : 10 articulations, puis les écrevisses de +12 à +46.

| Source | Enfants |
|---|---|
| Fiche GC, placements hors ligne (`MAP_BOSS07E.DAT`) | 0 : le jeu prend sa table |
| Table de création du GC (`PsoV3.dol`) | **47** |
| Notre fiche avant (copiée de De Rol Le) | 19 |
| Notre fiche maintenant | **47** |

Le jeu (`map_sets_assign_entity_ids`) prend le nombre de la fiche s'il n'est pas nul, sinon celui de sa table. newserv fait pareil avec nos cartes.
Mesuré dans le jeu en ligne :

| | Barba Ray | Gol Dragon | Réservés |
|---|---|---|---:|
| avant | 0x167E | 0x1692 | 20 |
| après | 0x1684 | 0x16B4 | **48** |

(Les débuts dépendent des variantes tirées.) Avant, le serveur ignorait les coups sur les écrevisses : au moins 40 « Ignored error » par combat. Et leurs états
tombaient sur ceux du Gol Dragon. Ses identifiants montent de 28. C'est le seul étage touché en jeu libre : la Tour (17) n'y a aucune fiche d'ennemi. Une quête
apporte ses propres fiches.

## 4. Essais en jeu

`tests/jeu/barba366.py`, deux Flycast et newserv local, Hard (3 200 points de corps, 2 400 de carapace), au pistolet depuis le radeau. Les actions du
boss et la sortie de chaque écrevisse sont notées à l'image près.

| Cas | Attaque | Actions et sorties comparées | Écarts | Distance au plus | Boss vaincu |
|---|---:|---:|---|---:|---|
| Entrée ensemble | 1300 | 75 | aucun | 2,8 | les deux |
| Entrée ensemble | 6000 | 26 | aucun | 0,2 | les deux |
| B entre dans l'arène en plein combat | 1300 | 27 | aucun | 91, à l'arrivée | les deux |
| B rejoint la partie en plein combat | 1300 | 15 | aucun | 1,8 | les deux |
| A, le chef, rentre en ville | 1300 | 28 avant son départ | aucun | 0,2 | B seul le finit ; A reçoit le drapeau |
| A, le chef, s'éteint | 1300 | 28 avant | aucun | 0,2 | B seul le finit |
| B meurt, ranimé, meurt, revient du Labo | 1300 | 18 avant la ville, 23 après | aucun | 30, au retour | les deux |
| Seul, hors ligne, Ultimate | 6000 | – | – | – | oui |

Le cas « meurt » a été jugé une seconde fois sur les mêmes relevés : le banc coupait mal la suite de A à la mort de B.

- « Error » ou « Ignored error » au serveur : **0** dans tous les cas (dix parties, Gol Dragon et Tour compris).
- Dans le cas « meurt », le boss tue B lui-même. A le ranime (6x33). Tué encore, B choisit « Yes » au menu, passe par le Labo, revient dans l'arène.
- La distance de l'arrivant vient d'une action qu'il commence en retard ; elle disparaît à l'action suivante.

Hors jeu : cas 41 à 48 de `selftest_barba.cpp`, six mutations, `test_newserv_export` (une fiche changée se voit, avec son décalage).

## 5. Après le changement de carte

| Étage | Essai à deux | Résultat |
|---|---|---|
| Gol Dragon | `gol365.py`, entrée ensemble, attaque 6000 | 28 actions, 0 écart, vaincu |
| Gol Dragon | `gol365.py`, B en plein combat, attaque 1300 | 12 actions, 0 écart, vaincu |
| Tour | `deux346.py --etages 17` | accord, 0 erreur ; **ne prouve rien** : aucun ennemi en jeu libre |

## 6. Mémoire

Règle du doc [542](542-charge-memoire.md) : creux d'au moins 64 Ko, plus grand bloc d'au moins 32 Ko, aucun refus.

| Mesure | Creux du tas | Plus grand bloc | Refus |
|---|---:|---:|---:|
| Arène à deux en ligne, B rejoint en plein combat | 1 134 016 | 1 133 088 | 0 |
| `charge343.py` 11:21:0, équipe la plus lourde | 110 272 | 105 408 | 0 |
| `charge343.py` 7:4:0, équipe la plus lourde | 338 368 | 303 680 | 0 |

## 7. Pas vérifié

- La fluidité et les délais d'un vrai modem ; la console.
- Ultimate à deux ; la mémoire dans l'arène avec l'équipe la plus lourde ; trois et quatre joueurs (étape 6).
- Une arrivée pendant la rotation du tunnel : l'arrivant ne voit pas le tunnel tourner avant la charge suivante (lu dans le code).

## 8. Le chef qui revient (phase 366b)

**Défaut des phases 365 et 366.** `boss_is_floor_leader` donne le rôle au chef de la partie dès qu'il est à l'étage. S'il sort en plein combat puis
revient, son boss est neuf, et c'est lui qui mène. Mesuré avec l'image de la phase 366 :

| Boss | Points avant | Points après son retour |
|---|---:|---:|
| Barba Ray (corps) | 2 442 | 3 200, le plein |
| Gol Dragon | 3 313 | 4 905, et une copie figée chez l'un |

Les essais des deux phases ne faisaient revenir que l'autre joueur.

**Règle** (`include/chief.h`, le même fichier pour chaque boss) :

- Celui qui mène garde le rôle tant qu'il est dans l'arène. Le jeu ne choisit que s'il n'y a personne.
- Chaque paquet porte le numéro du chef. Si deux consoles se croient chef, le plus petit numéro reste.
- Pendant la démo d'entrée, une console ne prend pas le rôle.

**Second défaut, trouvé en essayant la règle.** Le Gol Dragon recevait les points du combat pendant sa démo d'entrée. Il se croyait à la moitié, coupait
sa démo et lançait son propre script, avant tout paquet du chef. Maintenant, ni palier ni mort pendant la démo. Et le chef se signale toutes les
150 images : une action peut durer plus longtemps que la démo. Barba Ray le faisait déjà.

**Essais en jeu** (attaque 1300 sauf mention ; points du boss et des copies relevés sur les deux consoles toutes les 300 images) :

| Boss | Cas | Actions comparées | Écarts d'action | Points : écart au plus | Écart qui dure |
|---|---|---:|---|---:|---|
| Barba Ray | le chef sort et revient | 24 | aucun | 109 | non |
| Barba Ray | le chef sort sans revenir | 28 | aucun | 0 | non |
| Barba Ray | les deux sortent et reviennent | 77 | aucun | 109 | non |
| Barba Ray | B meurt, ranimé, revient du Labo | 22 | aucun | 0 | non |
| Barba Ray | entrée ensemble (6000) | 26 | aucun | 0 | non |
| Barba Ray | B entre en plein combat | 23 | aucun | 109 | non |
| Gol Dragon | le chef sort et revient | 17 | aucun | 222 | non |
| Gol Dragon | le chef sort sans revenir | 13 | aucun | 33 | non |
| Gol Dragon | les deux sortent et reviennent | 42 | aucun | 31 | non |
| Gol Dragon | entrée ensemble | 39 | aucun | 1 | non |
| Gol Dragon | B entre en plein combat | 10 | aucun | 2 | non |
| Gol Dragon | le chef s'éteint | 13 | aucun | 123 | non |

- Boss vaincu dans tous les cas. « Error » ou « Ignored error » au serveur : 0. Gol Dragon seul, hors ligne, en Ultimate : vaincu.
- Le chef qui sort et revient : points rendus au boss chez celui qui est resté, au plus 108 (Barba Ray : la valeur d'un coup, recalée ensuite) et 0 (Gol Dragon).
- Au retour, le Gol Dragon affiche chez l'arrivant 222 points de trop pendant quelques secondes : il est neuf, donc bloqué à son palier (3 540). L'autre
  console ne change pas, et la première action reçue recale tout.
- Quand les deux sortent, l'arène est vide : le combat recommence au plein, comme prévu.
- Les essais du Barba Ray ont tourné sur l'avant-dernière image ; son module est le même à l'octet près dans la dernière.
- Pas remesuré : la mémoire (aucun module résident ne change, la marge est la même).

Hors jeu : cas 49 et 50 des deux programmes d'essai, où le numéro 0 revient dans le combat du numéro 1. Remettre l'ancienne règle les fait échouer
(mutations de `test_enemy173.py` et `test_enemy174.py`). `test_chef` vérifie que les fichiers `chief.h` sont identiques.

Le format des paquets change : deux consoles doivent avoir la même image. Les cartes du serveur de la phase 366 restent valables.
