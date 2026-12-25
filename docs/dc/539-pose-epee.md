# 539 — SEALED J-SWORD posée avec son vrai compteur (phase 429)

Suite de [537](537-echanges-a-deux.md) §4, option 1, choisie par l'utilisateur. Descellement : [519](519-descellement.md).

## 1. Réponse

L'épée posée au sol porte maintenant le compteur du porteur, chez tous les joueurs et au serveur. **112 octets** de paquet en plus.
Les autres objets se posent comme avant.

## 2. Comment

Le jeu sait déjà envoyer un objet entier : il le fait pour une partie de pile (10 Photon Drops sur 40). Dans la file de pose, un
objet sans numéro (-1) part par 6x5D, avec ses 12 octets. Puis l'original est retiré (6x29). Un objet avec numéro part par 6x2A : le
numéro seul, et chaque console pose sa propre copie, donc l'ancien compteur.

`ext429_pose` (`ext/items176/descelle419.cpp`) met ce -1 pour une SEALED J-SWORD qui compte, puis laisse faire le jeu. C'est plus court
que l'essai du doc 537 (6x29, 6x2B, puis pose), et l'objet ne repasse pas par le sac.

| Mot changé | Fonction du jeu | Cas |
|---|---|---|
| 8C16C2E0 | `item_drop_queue_add` 8C16C24C | pose par le menu |
| 8C16C248 | `item_drop_queue_add_many` 8C16C190 | armes équipées, à la mort |

Les deux contenaient 8C16BD4C (`TItemDropFromPlayer_ctor`). L'arme posée prend un numéro neuf. Une épée à trois attributs, qui ne compte
pas, garde l'ancien chemin.

## 3. Essais

| Essai | Résultat |
|---|---|
| qemu (`test_descelle419`) | -1 pour cette épée seule, par les deux chemins ; cinq autres cas inchangés |
| Hors ligne, menu, arme équipée | 104 au sol, puis dans le sac |
| Trois consoles (`pose429.py`) | A pose par le menu : 104 vu par les trois. B ramasse, équipe, repose : 107 vu par les trois. C ramasse et équipe : 107 |
| Deux consoles, mort du porteur, image telle quelle | rien ne tombe ; le mort garde l'épée, 109 dans sa sauvegarde |
| Deux consoles, mort du porteur, `--chute` | l'épée tombe : 109 vu par les deux ; l'autre la ramasse ; plus rien dans le sac du mort |
| Autres objets (`echange427.py`) | comme en 427 : 40 Photon Drops, Heart Key, BLUE BARRIER, DARK FLOW reçus ; 59 Photon Drops refusés à 99, repris. L'épée arrive à 105 chez l'autre (100 avant) |

Le serveur note les mêmes nombres (« K:104 », « K:107 », « K:109 »). Le sol est vide partout après chaque ramassage.

**À la mort, l'arme ne tombe pas dans notre image.** C'est voulu : le lot PNJ (doc [437](437-pnj-image-commune.md), « armes ») fait
toujours rendre 1 à 8C02BBA0. `--chute` rend la règle d'origine, en mémoire seulement. L'accroche de la mort sert donc si ce choix change.

Dans ces essais, les victimes avancent par l'outil ; le comptage au combat est vu en phase 419. Un monstre porte le coup mortel, sur un
joueur mis à 1 PV, sans esquive ni défense.

## 4. Limites

- Entre 6x5D et 6x29, l'épée existe deux fois, le temps d'un message. Une coupure à cet instant pourrait la doubler. C'est déjà le cas
  des piles au Ver.2 ; pas essayé.
- Le jeu d'origine ne garde qu'une pose à la fois : la suivante est ignorée tant que la première attend. Inchangé.
- Pas vu : console, quatre joueurs, un joueur sur un disque d'origine, mort à trois consoles.

## 5. Mémoire

Banc de charge de la phase 343 (doc 542), image finale, quatre joueurs, quête 494, Jungle Est : 0 refus de syMalloc, tas au plus bas
106 304 octets, plus grand bloc libre 89 984. La règle (0 refus, 64 Ko, 32 Ko) est tenue. Il reste 4 576 octets à l'extension.
