# 544 — Étude : l'épisode 2 à plusieurs humains sur newserv (phase 345)

_2026-12-25. Demande de l'utilisateur, relayée par la coordination. **Étude seulement : aucun code de jeu, rien n'est essayé à deux.**
Suite de [../22-ep2-en-ligne-pnj.md](../22-ep2-en-ligne-pnj.md) §4 (chemin B) et de [../18-choix-episode.md](../18-choix-episode.md),
étape 4. newserv n'a pas de licence : faits seulement._

## 1. Conclusion

**C'est faisable, et plus proche que prévu.**

- L'indexation des ennemis est **déjà la même** que celle du GC, donc du serveur, sur 24 jeux de placements sur 28. Les quatre autres
  (Fonds marins) ont une seule cause, connue.
- Les monstres ordinaires n'ont presque rien à ajouter : ils suivent déjà le modèle du jeu.
- Il manque trois choses : que l'invité sache qu'il est dans l'épisode 2, que les cartes soient les mêmes partout, et que les boss
  s'accordent sur leurs actions.
- Taille **estimée** : 1,7 à 2,8 Ko, pour 4 576 octets libres (image de la 429). Ça tient, sans grande marge.

## 2. Comment le jeu synchronise les monstres

- **Pas de position envoyée.** Chaque console fait vivre ses monstres. Leur hasard est semé par leur identifiant et la graine de la partie
  (`game_random_seed`), qui vient du serveur. Il faut donc le même identifiant partout.
- **Ce qui passe** : dégâts et états (6x0A, 6x9C), mort, butin demandé au chef de partie (6x60), interrupteurs et vagues. Un joueur
  qui arrive reçoit du chef le tableau de tous les états (6x6B).
- **Les boss** ont en plus leurs commandes : le chef choisit l'action et l'envoie (6x10 à 6x19 dans l'épisode 1).

De petits écarts de position entre consoles sont donc normaux : c'est ainsi dans l'épisode 1.

## 3. Indexation : mesurée

Comparaison fiche par fiche de l'image 344 et des placements hors ligne du GC, enfants compris (`scratch/p345/index.py`).

| Étages | Fiches | Identifiants réservés, DC et serveur |
|---|---|---|
| CCA, Jungles, Montagne, Côte (16 jeux) | identiques | **identiques** |
| Temple (4), Vaisseau (4) | identiques | **identiques** |
| Fonds marins (4) | mêmes ennemis, hauteur de quelques Sinow Zoa changée | **différents** : 228 à 265 sur DC, 184 à 213 au serveur |

- **Fonds marins : corrigé en phase 363** (doc [561](561-fonds-marins-libre-a-deux.md)). Mesuré dans le jeu, étages 10 et 11 : le client ne réserve **aucun**
  enfant au Sinow Zoa. Avec nos fichiers de placement, serveur et consoles comptent les mêmes identifiants. Rien à corriger ; la ligne du tableau vient
  d'un calcul fait sur la table de création seule, et il était faux.
- **Barba Ray.** Notre fiche disait 19 enfants, notre table 47. **Mise à 47 en phase 366** (doc [564](564-barba-ray-a-deux.md)) : cartes du serveur à refaire.
- **Limite** : la partie la plus chargée réserve 1 842 identifiants, sur 2 896 possibles. Le tableau 6x6B tient dans son tampon.
- **Quêtes** : les placements viennent du fichier envoyé par le serveur. Ils sont les mêmes pour tous ; reste le compte des enfants.

## 4. Côté client

| Lot | Travail | Taille estimée |
|---|---|---:|
| C1 | L'invité apprend que la partie est de l'épisode 2 ; aujourd'hui, rejoindre remet l'épisode 1 (`ext196_join_wait`) | 100 à 200 |
| C2 | Variantes de carte lues dans la commande 64 ; aujourd'hui, chaque console **tire les siennes** (`floors_apply`) | 100 à 150 |
| C3 | Nombre d'enfants : Barba Ray (Sinow Zoa : sans objet, phase 363) | 0 à 50 |
| C4 | Socle des boss : réception, choix du bon boss, envoi par le chef seulement | 200 à 300 |
| C5 | Cinq combats : Gal Gryphon, Barba Ray, Gol Dragon, Olga Flow formes 1 et 2, avec le contrôleur d'Olga | 250 à 350 chacun |
| C6 | Relecture des monstres qui utilisent le hasard global ou le joueur local | 0 à 300 |

Total : environ **1,7 à 2,8 Ko**. Ce sont des estimations, d'après du code semblable ; seule la construction le dira.

- **C1 sans changer le format.** La commande 64 de la V2 n'a pas d'octet « épisode » ; celle du GC l'ajoute à la fin. Mais elle porte les variantes
  de 16 étages, et l'étage 15 est le salon : jamais joué. Sa case peut servir de marque.
- **C4 sans toucher à la table.** La table des sous-commandes du jeu s'arrête à 6x9D ; celles des boss Ep2 du GC vont de 6x9F à 6xAA. L'agrandir
  coûterait environ 1,2 Ko. Mieux : **réutiliser les numéros des boss de l'épisode 1** (6x10 à 6x19), que ni leur boss ni le nôtre
  n'utilisent en même temps. Quelques mots de la table à détourner. Le serveur les relaie déjà, avec une taille fixe à respecter.
- **C5 est préparé.** Gol Dragon et Olga Flow ont déjà deux fonctions séparées, « envoyer » et « recevoir », appelées l'une après l'autre. Gal Gryphon
  et Barba Ray demandent plus de travail : leurs choix sont faits sur place.
- **Hasard.** Les monstres ordinaires, Barba Ray et Gal Gryphon tirent leurs choix du générateur synchronisé. Olga Flow et l'élément de Gol
  Dragon utilisent le hasard global : il faut envoyer la valeur tirée.

## 5. Côté serveur

Branche locale `feature/dc-v25`. Rien n'est poussé.

| Lot | Travail |
|---|---|
| S1 | Une partie Ep2 V2.5 à plusieurs : aujourd'hui elle est fermée aux autres joueurs. La laisser ouverte aux seuls disques V2.5 |
| S2 | Charger les placements **hors ligne** du GC, ceux que notre image utilise. Le dossier actuel n'a que ceux du jeu en ligne |
| S3 | Table étage → zone de l'image : 18 étages, Gol Dragon à 0x10, Tour à 0x11. L'ordre du GC est différent |
| S4 | Variantes tirées par le serveur dans cette table, marque de l'étage 15 dans la commande 64 |
| S5 | Sans objet : le Sinow Zoa n'a pas d'enfant, ni chez nous ni au serveur (phase 363) |
| S6 | Ne plus ignorer les erreurs de sous-commande une fois la carte exacte. Pendant la mise au point, les noter : ce sont nos meilleurs signaux |
| S7 | Drapeaux d'histoire 6x75 de l'Ep2, à ne pas mêler à ceux de l'Ep1 dans la fiche |

Pour les fichiers de placement (S2), garder la règle actuelle : hors du dépôt, produits par un outil à partir du disque de l'utilisateur.

## 6. Risques

| Risque | Gravité | Réponse |
|---|---|---|
| Un boss diffère entre consoles : phases, copies de Gol Dragon, formes d'Olga | forte | boss en dernier, un par un |
| Changement de chef pendant un boss | forte | essai dédié, comme `multi.py --depart` pour le Dragon |
| Joueur qui arrive en cours de combat : phase du boss inconnue | moyenne | sans doute la même limite dans le jeu d’origine (non vérifié) ; à observer |
| Place : 1,7 à 2,8 Ko restants seulement pour la suite | moyenne | mesurer à chaque lot ; s'arrêter avant les boss est possible |
| Monstres à groupe ou à enfants (Gibbons, Recobox, Epsilon) | moyenne | premier jalon fait pour les voir |
| Mémoire à quatre vrais joueurs | faible | règle déjà mesurée à quatre personnages (doc 542) |
| Lenteur du réseau par modem | inconnue | Flycast en local ne la montre pas ; console seulement |
| Disques différents dans la même partie | forte | exiger le même numéro de version d'image, pas seulement « V2.5 » |

## 7. Étapes proposées

L'ordre « deux Tours, zone simple, le reste » est bon, **avec une marche avant** : les Tours ont les monstres les plus complexes (Epsilon,
Recobox et leurs enfants). Un échec y serait dur à lire si la connexion elle-même n'est pas sûre.

| Étape | Contenu | On sait que c'est bon quand |
|---|---|---|
| 0 | Banc : `multi.py` pour l'Ep2, qui compare les deux consoles (identifiants, PV, états, interrupteurs) | deux consoles comparées dans l'épisode 1, sans écart |
| 1 | S1, S4 (marque), C1 : deux humains au Labo | les deux se voient au Labo, dans la même partie |
| **2** | **Premier jalon jouable : The East Tower (9223) à deux**, puis The West Tower (9224) | quête finie à deux, mêmes ennemis morts, aucune erreur au serveur |
| 3 (faite, doc [549](549-temple-libre-a-deux.md)) | S2, S3, C2 : jeu libre au Temple Alpha, dont les ennemis sont presque tous ceux de l'épisode 1 | une zone vidée à deux, mêmes états |
| 4 | Les autres zones : Vaisseau, CCA, Jungles, Montagne, Côte, puis Fonds marins (docs 558 à 561) | idem, zone par zone |
| 5 | Boss, du plus préparé au plus dur : Gol Dragon (fait, doc [563](563-gol-dragon-a-deux.md)), Barba Ray (fait, doc [564](564-barba-ray-a-deux.md)), Gal Gryphon (fait, doc [565](565-gal-gryphon-a-deux.md)), Olga Flow (fait, doc [566](566-olga-flow-a-deux.md)) | combat fini à deux, départ du chef essayé |
| 6 | Trois et quatre joueurs : zones (doc [568](568-ep2-a-quatre.md)) et boss (doc [569](569-boss-a-quatre.md)) essayés ; console et modem à faire | partie longue sans écart |

Pourquoi les Tours avant une zone libre : ce sont des quêtes. Le serveur envoie les placements, personne n'arrive en cours de route, et il n'y a pas de
boss d'arène. Les lots S2, S3 et C2 peuvent donc attendre. À lever pour l'essai : la condition « un seul joueur » des deux quêtes.

## 8. À trancher par l'utilisateur

1. Lancer ou non les étapes 0 à 2.
2. Accepter que l'épisode 2 à plusieurs utilise environ la moitié de la place libre de l'extension.
3. Les boss : les faire tous, ou s'arrêter à l'étape 4 et garder les arènes au jeu seul.

## 9. Pas vérifié

- Rien n'a tourné à deux dans l'épisode 2. Les tailles sont estimées.
- Le compte des enfants dans les deux quêtes des Tours, comparé à celui du serveur.
- Les scripts des quêtes des Tours à deux joueurs (attentes sur un seul joueur).
- Le hasard des monstres (C6) : relevé par recherche dans le code, pas relu ligne à ligne.
