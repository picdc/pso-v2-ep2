# 549 — Le Temple Alpha en jeu libre, à deux (phase 359)

_2026-12-25. Étape 3 du doc [544](544-ep2-plusieurs-humains.md), suite du doc [546](546-ep2-a-deux.md).
**Extension : 0 octet. Aucun mot du jeu. Aucun fichier de disque.** Le client est celui de la phase 349 ; il reste 25 792 octets._

## 1. Résultat

Les étages 1 et 2 sont vidés à deux en jeu libre. Le second joueur arrive en cours de partie et retrouve le même état. Le serveur connaît
maintenant nos cartes : il n'écrit plus aucune « Ignored error » dans ces essais.

## 2. Ce qui change

| Lot | Où | Changement |
|---|---|---|
| S2, S3 | serveur | il lit les cartes de l'épisode 2 de notre disque (`system/maps/dc-v25-ep2`) et prend celles des variantes qu'il a tirées |
| S3 | serveur | en DC v2, une Barba Ray a autant d'enfants que le dit sa fiche (19 à cette phase ; 47 depuis la phase 366, doc [564](564-barba-ray-a-deux.md)) |
| C2 | client | rien : fait en phase 347 |
| Outil | `tools/dc/newserv_export.py` | exporte aussi les ennemis (`e.dat`), les vagues (`.evt`) et le Labo : 121 fichiers, 138 caisses fixes comme avant |

Sans ces fichiers, le serveur écrit un avertissement et marche comme avant.
**Serveur** : newserv local, branche `phase359-ep2-maps`, commit `0f793c0a2`, partie de 2bd0b495. Jamais poussé.

## 3. Essais

Flycast, deux consoles, Hard. A commence seul, B rejoint, puis les deux frappent en même temps. Banc : `tests/jeu/temple359.py`.

| Étage | Attaque | Monstres morts, A et B | Écarts |
|---|---|---|---|
| 1 | 6000 | 81 sur 81 | aucun ; un passage d'avant : coups croisés seulement (§4) |
| 2 | 6000 | 84 sur 84 | coups croisés seulement (§4) |
| 2 | 1300 | 79 sur 79 | un Rappy resté chez B (§4) |
| 2 | 1300 | essai arrêté par la limite de temps, 13 monstres restants | aucun, en 3 comparaisons |
| Forêt 1, épisode 1 (témoin) | 1300 | 64 sur 64 | coups croisés : 2 |
| Forêt 2, épisode 1 (témoin) | 1300 | 81 sur 81 | coups croisés : 1 |

L'attaque 6000 tue presque toujours en un coup : ces essais portent sur l'état commun, pas sur la difficulté.
Aussi : étage 2, B passe en ville et revient, dalles et boutons compris (`deux346.py --ep2 --etages 2`), 6 comparaisons, accord.

## 4. Deux écarts de plus, venus du jeu d'origine

| Écart | Cause | Ce qui l'établit |
|---|---|---|
| Quelques bits d'état d'un monstre mort (masque 0xF00000) | les deux joueurs l'achèvent dans la même seconde ; chacun garde le 6x0A de l'autre | journal du serveur, 4 monstres sur 4 ; vu aussi en épisode 1 |
| Un Rappy présent chez un seul joueur | touché, il fuit tout de suite si **cette** console croit l'attaquant à 100 unités ou plus. Abattu, il se relève et s'enfuit quand elle ne voit pas de joueur à 120 unités, ou après 900 images. Le cap est tiré au hasard. Il ne disparaît que contre un obstacle | code d'origine (`TObjEneLappy` : 8C051518, 8C050480, 8C051850, 8C050D10) et essai (phase 360) |

Le Rappy est déjà compté vaincu : le serveur l'a noté et les vagues suivantes sortent. Un Rappy en fuite (1 PV) a été vu en épisode 1, mais pas
l'écart entre deux consoles. Le banc compte à part les coups croisés, et tient pour vaincu un Rappy à 1 PV.

**Corrigé en phase 360.** Cet écart était surtout fait par le banc : il téléportait B d'un coup, donc A croyait encore B loin quand son attaque arrivait.
Le joueur du banc fait maintenant un vrai pas près du Rappy avant de frapper. Étage 2 refait à 1300 : 79 monstres sur 79, aucun écart de Rappy.

## 5. La caméra loin du joueur, en vraie partie

Question restée du doc [548](548-pointe-ta.md) : un cas réel met-il la caméra aussi loin que le banc (trajet jusqu'à 1,067) ?
Jungle Est, quatre joueurs, 38 ou 39 monstres.

| Cas | Images avec la caméra loin | TA au plus |
|---|---|---|
| Arrivée sur l'étage | 2 | 0,001 pendant, 0,476 ensuite |
| Téléporteur interne de la zone | 1 | 0,614 pendant, 0,742 ensuite |

Aucun cas mesuré n'approche 0,9. Telepipe, retour à la vie et arrivée dans une foule : mesurés en phase 364 (doc [562](562-telepipe-ep2.md) §5), 0,746 au plus.

## 6. Pièges du banc

- **+0x11C du joueur est une adresse du GameCube** (masque des unités Cure). L'écrire sur Dreamcast fige le jeu. Le doc 293 le décrit dans son §2, « ce que fait le GC ».
- Une Poison Lily tuée n'a pas toujours le bit « mort » : un monstre vu vivant puis absent compte comme mort.
- Un monstre laissé hors d'atteinte bloque les vagues suivantes de sa salle : le banc y repasse.
- Une dalle demande un vrai pas. Un joueur seulement déplacé en mémoire est cru ailleurs par l'autre console, et les deux se renvoient « posé » et « relâché ».
- **Téléportation refusée** (phase 360) : le jeu vérifie le trajet depuis l'ancienne position (+0x48) et s'arrête aux murs. Il faut écrire +0x3C et +0x48. Sans
  cela, des déclencheurs de vagues n'étaient jamais atteints.
- **Salle du joueur** : +0x32 aux zones 1 et 2, +0x2C aux autres.
- **Joueur mort ou paralysé** (Poison Lily) : il n'a plus de cible et l'essai continue pour rien. Le banc joue un androïde et s'arrête si le joueur meurt.
- **Gros corps** (Mericarol, rayon 25) : un joueur posé à 12 unités est dedans, et aucun coup ne porte.

## 7. Pas vérifié

- Un Rappy en fuite chez un seul joueur dans une vraie partie : possible d'après le code si un joueur est vu à plus de 100 unités, à cause du retard du réseau.
- Le banc de mémoire 343 n'est pas relancé : aucun octet du client ne change depuis la phase 349.
- Les étages de boss, et la fiche de Barba Ray en combat à deux. Le filet « Ignored error » du serveur est gardé pour eux.
- Le butin partagé, trois et quatre consoles, modem et console réels.
