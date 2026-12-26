# 559 — Le CCA et les Jungles en jeu libre, à deux (phase 361)

_2026-12-26. Étape 4 du doc [544](544-ep2-plusieurs-humains.md), même essai que le doc [558](558-vaisseau-libre-a-deux.md).
**Extension : 0 octet. Aucun mot du jeu. Aucun fichier de disque.** Client de la phase 349 ; il reste 25 792 octets._

## 1. Résultat

| Zone | Étage | Attaque | Monstres vaincus, A et B | Relevés | Écarts |
|---|---|---|---|---:|---|
| CCA | 5 | 6000 | 19 sur 19 | 3 | aucun |
| CCA | 5 | 1300 | 18 sur 18 | 3 | aucun |
| Jungle Nord | 6 | 6000 | 36 sur 36 | 3 | aucun |
| Jungle Est | 7 | 6000 | 39 sur 39, Mericarol compris | 4 | aucun |
| Jungle Est | 7 | 1300 | 38 sur 38, Mericarol compris (gaz sans mort subite, §3) | 3 | aucun |

Le second joueur arrive en cours de partie. Aucune « Ignored error » au serveur.

## 2. Une carte du CCA a trois monstres de trop

Sur la carte `map_jungle01_02_off`, 3 monstres sur 18 ne sortent jamais. Leurs vagues (salle 5, vagues 4 et 5) partent de l'événement 0x35, et rien ne
l'appelle : ni un des 11 déclencheurs de l'étage, ni une autre vague. C'est dans le fichier du GameCube. On ne corrige pas (doc [561](561-fonds-marins-libre-a-deux.md) §6).
Un premier essai à 1300 est tombé sur cette carte : 15 sur 18, soit tout ce qui peut sortir. Le banc comptait encore les trois autres.

## 3. Le Mericarol, piège du banc

- Son corps est gros (rayon 25) : un joueur posé trop près est dedans, et ses coups ne portent pas.
- Son gaz de mort subite a tué le joueur du banc deux fois. Sa puissance en Hard est de 520 (390 et 650 pour ses deux variantes), et la résistance
  de 100 que pose le banc ne l'arrête pas. Le banc met donc cette puissance à zéro sur les deux consoles : le gaz part, mais ne tue plus. Le jeu n'est pas changé.
- La mort d'un joueur par ce gaz, à deux, n'est donc pas couverte par ces essais.

## 4. Pas vérifié

- La Jungle Nord à attaque 1300.
- Trois et quatre joueurs, modem et console réels, butin partagé.
