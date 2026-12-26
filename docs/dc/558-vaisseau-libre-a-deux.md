# 558 — Le Vaisseau en jeu libre, à deux (phase 360)

_2026-12-26. Étape 4 du doc [544](544-ep2-plusieurs-humains.md), suite du doc [549](549-temple-libre-a-deux.md).
**Extension : 0 octet. Aucun mot du jeu. Aucun fichier de disque.** Client de la phase 349 ; il reste 25 792 octets. Serveur : celui de la phase 359._

## 1. Résultat

Les étages 3 et 4 sont vidés à deux. A commence seul (40 % des monstres), B rejoint la partie, vient sur l'étage, et les deux finissent ensemble.
Même état sur les deux consoles à chaque relevé. Aucune « Ignored error » au serveur.

| Étage | Attaque | Monstres vaincus, A et B | Relevés | Écarts |
|---|---|---|---:|---|
| 3 | 6000 | 78 sur 78 | 4 | aucun |
| 3 | 1300 | 78 sur 78 | 5 | aucun |
| 4 | 6000 | 83 sur 83 | 4 | aucun |

L'attaque 6000 tue presque toujours en un coup : elle éprouve l'état commun. 1300 est un combat ordinaire, quatre à cinq coups par monstre.
Flycast, deux consoles, Hard. Banc : `tests/jeu/temple359.py IMAGE NOM --etage 3 --atp 1300`.

## 2. Ce qui a changé dans le banc

Aucun défaut du jeu trouvé ici. Les premiers essais échouaient à cause du banc :

- il téléportait mal (murs, sol absent), et des vagues ne sortaient pas ;
- il téléportait un joueur sans que l'autre console le voie approcher (Rappy en fuite, doc 549 §4) ;
- un joueur mort restait sans cible. Il joue maintenant un androïde, gardé à pleins PV.

Le détail est au doc 549 §6. Le banc pose aussi un piège à exceptions (`tests/jeu/piege.py`) : si le jeu plante, il garde les registres et la mémoire.

## 3. Écarts connus, mis à part

| Écart | Cause |
|---|---|
| Numéro d'objet d'un mort | le butin est déjà donné, une console l'a effacé |
| Coups croisés sur un mort | les deux l'achèvent dans la même seconde (doc 549 §4) |
| État croisé sur un mort | un message « réveillé, sans dégât » (6x0A) de l'autre console croise le coup fatal. Le monstre est vaincu et parti chez les deux |

## 4. Pas vérifié

- L'étage 4 à attaque 1300.
- Trois et quatre joueurs, modem et console réels, butin partagé.
