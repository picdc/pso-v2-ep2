# 584 — Quêtes joignables (phase 378)

_2026-12-27. Lot 7 du doc [590](590-quetes-gc-en-ligne-etude.md). **Aucun changement du jeu : 0 octet d'extension. Aucun code newserv changé.**_

## 1. Résultat

- Un joueur peut rejoindre une quête en cours. Il suffit de `"Joinable": true` dans la fiche de la quête.
- Au GC, 15 de nos 24 quêtes servies le sont : q421 à q423, q425, q426, q428, q430 à q438. `quest452.py` reprend maintenant ce choix.
- **q437 reste non joignable** (décision de l'utilisateur, 2026-12-27) : à quatre, étage 11, une arrivée ne laisse que 52 000 octets libres, la règle en demande 65 536 (§4). L'outil nomme les 14 quêtes mesurées (`JOINABLE`) ; une quête nouvelle n'y entre qu'après mesure.
- q201 n'est pas joignable au GC ; elle a servi d'essai seulement.

## 2. Ce qui se passe à l'arrivée

Même chemin au GC et au DC ; seul BB suit un autre ordre.
1. L'arrivant charge la partie. Il reçoit l'état des objets, ennemis, drapeaux et joueurs, comme sans quête (6x6B à 6x70).
2. À sa commande 99, newserv lui envoie le `.bin` et le `.dat`, puis attend la fin du chargement.
3. newserv renvoie alors l'état de la partie, tiré de sa propre copie. En V2, pas de barrière AC.

Une fiche peut aussi fermer la quête en cours de route par un registre (`LockStatusRegister`). Aucune fiche du GC ne s'en sert.

## 3. Registres du script

Le serveur ne les envoie pas à l'arrivant ; au GC non plus. L'arrivant commence le script au début et rattrape l'état par les interrupteurs et les salles vidées.
- Propres à chaque console, donc différents : r250 (numéro du joueur), r251 (nombre de joueurs au démarrage) et sa copie r239, r80 (compteur d'attente) dans q421 ; r250 et r252 dans q201.
- q201 : r4 retient la scène d'entrée. L'arrivant la voit pour lui-même ; r4 est égal au contrôle suivant.
- q421 : r12 (« salle vidée ») est relu toutes les 150 images, chacun à son rythme.
- **q421 jouée à deux jusqu'à sa vraie fin, B arrivé en cours, rien de forcé** : salle vidée (r245) et réussite (r254) à 1 chez les deux.

## 4. Mesures

Image de la phase 377 (terminaux et Gi Gue corrigés, avant la phase 445), consoles en ligne, règle du doc [542](542-charge-memoire.md).

**À deux, les 15 quêtes** (`quete453.py --arrivee` : B arrive après la première moitié des étages ; réussite forcée par le registre 255) : 15 sur 15, 0 refus, 0 « Ignored error ».
La sonde des consoles déjà en jeu perd **environ 65 Ko**, le temps de l'arrivée.

**À quatre**, arrivées pendant le combat, puis départ du chef :

| Quête | Étage | Creux du tas | Plus grand bloc | Refus | TA au plus haut |
|---|---:|---:|---:|---:|---|
| q201 | 16 | 402 304 | 400 704 | 0 | 0,694 (4 points) |
| q421 | 1 | 623 904 | 620 896 | 0 | 0,424 (5 points) |
| q061 (épisode 1) | 8 | 1 030 144 | 544 640 | 0 | 0,400 (3 points) |
| q435 | 7 | 114 784 | 109 376 | 0 | non mesuré |
| q432 | 7 | 120 160 | 112 960 | 0 | non mesuré |
| **q437** | 11 | **52 000** | 48 960 | 0 | non mesuré |

q437, étage 11 (carte 21) : 66 816 octets libres quand le deuxième arrive, 60 416 pour le troisième, 52 000 pour le quatrième ; la règle demande 65 536.
Sans arrivée, à quatre sur l'étage, il en reste plus de 131 000.

## 5. Écarts vus entre consoles, sans rapport avec la quête

- **Coups croisés.** Deux joueurs frappent le même monstre au même instant : chacun garde le total de l'autre (6x0A, le dernier message l'emporte). Défaut d'origine, gardé (doc [603](603-degats-croises.md)). Prouvé dans les
  paquets sur un Bulclaw de q061 (573 contre 188). Trois écarts de q421 et un de q432 (un point de dégât) y ressemblent ; tous avaient disparu au contrôle suivant.
- **Griffes de Bulclaw.** Une griffe tuée pendant qu'un joueur est hors de l'étage renaît chez lui avec tous ses PV : `TObjEneBalClawClaw_init` (8C127B00) met les PV au
  maximum sans relire l'état partagé. Code d'origine. Vu dans q061, griffe morte alors que D avait déjà fini de charger la quête. Une autre fois, quatre griffes vues par
  un seul joueur : pas reproduit en trois autres essais à deux, cause non prouvée.
- **« Set flags / Game flags from client … do not match »** au journal : à une arrivée, newserv compare l'état envoyé par un client au sien, note l'écart, puis prend celui du client.

## 6. Limites

- Le texte « Job can be joined while in progress » du GC avait été retiré des descriptions de l'image (`zone216.py`) ; les quêtes servies ne l'affichent donc pas.
- Les étages des 11 autres quêtes joignables n'ont pas été essayés à quatre avec des arrivées ; à deux, leur creux le plus bas est de 189 024 octets (q436).
- Rien n'a été joué sur console réelle.
