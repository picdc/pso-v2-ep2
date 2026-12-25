# 546 — Deux humains dans une partie d'épisode 2 (phase 347)

_2026-12-25. Étape 1 du doc [544](544-ep2-plusieurs-humains.md). Banc : [545](545-banc-a-deux.md). Code : `ext/zone190/zone190.cpp`.
**Extension : +160 octets. Aucun mot du jeu en plus. Aucun fichier de disque en plus.**_

## 1. Résultat

Deux consoles jouent ensemble au Labo et aux étages 1 à 11 : mêmes cartes, mêmes monstres, mêmes PV, mêmes interrupteurs.
Un disque d'origine ne voit pas la partie. Les étages de boss (12 à 15) ne sont pas essayés à deux.

## 2. Comment

| Côté | Changement |
|---|---|
| Serveur | la partie n'est plus « un joueur » : elle est ouverte aux consoles V2.5 (numéro 0x2A), refusée aux autres |
| Serveur | la commande 64 porte un nombre au hasard (15 bits) par étage de 0 à 14, et la marque 2 dans la case du salon (étage 15) |
| Client | si la marque est là, l'épisode 2 est mis, même chez l'invité qui n'a rien choisi |
| Client | la carte d'un étage vient du nombre reçu, au lieu de `rand()` ; les étages 16 et 17 n'ont qu'une carte |
| Client | au début d'une quête, `srand` reçoit le nombre de l'étage 0 : les étages que la quête ne fixe pas sont les mêmes chez tous |

Le serveur n'a pas besoin de connaître nos cartes : chaque console a sa table. Le paquet garde sa taille.
Adresses : variantes de la commande 64 en 8C43B9F0 ; `srand` 8C12B3C8.

**Serveur** : newserv local, branche `phase347-ep2-multi`, commit `2bd0b495`, partie de 312b02db. Jamais poussé. Sans lui, rien ne change.

## 3. Défaut trouvé et corrigé

Au début d'une quête, la phase 190 retirait les cartes de l'épisode 1 avec le hasard de chaque console. Seul, sans effet. À deux, un étage que
la quête ne fixe pas aurait eu deux cartes différentes. Vu par le banc dans The East Tower, puis absent après la correction.

## 4. Écarts gardés : le jeu d'origine fait pareil

Le banc les compte à part (« connus »). Aucun n'est corrigé.

| Écart | Cause |
|---|---|
| PV et présence des Mothmants | le nid les refait avec les mêmes identifiants ; leur constructeur (8C054CEC) ne lit pas l'état partagé |
| PV d'un Recon chez un joueur qui revient | même principe, sur GC aussi (8031D8D0) ; le prochain coup envoie le total des dégâts (6x0A) et remet les deux d'accord |
| Dégâts de Pan Arms chez un joueur qui revient | le constructeur (8C15E12C) efface l'état partagé |
| Numéro d'objet d'une fleur morte (0x61) | comme au doc 545 §4 ; son état garde les drapeaux du dernier coup, sans le bit « mort » |
| Mur à casser du Temple (0x01A7) | la moitié « numéro d'objet » n'est jamais remplie par le jeu (8C258000) ; l'état, lui, est égal |
| Interrupteurs de l'étage 17, numéros 0xC0 et plus | le jeu coupe les 8 derniers octets de 6x6E ; vu aussi en épisode 1 |

Le nid et Pan Arms sont **lus dans le code**, pas revus en épisode 1 : aucun des deux n'est sorti pendant les passages de contrôle.

## 5. Vérifié

Flycast, serveur local, Hard, deux consoles.

| Quoi | Résultat |
|---|---|
| Étages 5 à 8 | 21 comparaisons, accord |
| Étages 9, 10, 11, 1 et 4 | 26 comparaisons ; seul écart, un Recon (§4) |
| Étages 2 et 3, image avec la correction du §3 | 11 comparaisons ; seul écart, une fleur morte (§4) |
| Étage 2, image rebasée sur la 436 | 6 comparaisons, accord |
| B arrive en cours de partie ; B passe au Labo et revient | accord |
| Disque d'origine (0x26), `tests/jeu/version.py --ep2` | ne voit pas la partie ; un ami V2.5 la rejoint |
| Bancs | `tests/test_zone190.py`, 19 tests ; `tests/test_deux346.py`, 5 tests |

Le serveur écrit « Ignored error » pour 6x6B, 6x6C, 6x6E et 6x76 : il n'a pas les cartes de l'épisode 2 et compare avec les siennes. Il transmet les
messages tels quels. Corrigé en phase 359 : le serveur a nos cartes (doc [549](549-temple-libre-a-deux.md)).

## 6. Pas vérifié, et un risque

- **Toutes les images doivent contenir la phase 347.** Le serveur ne le contrôle pas : elles annoncent toutes 0x2A. Une image plus ancienne
  pourrait rejoindre et jouerait l'épisode 1. Décision de l'utilisateur, 2026-12-25 : on garde 0x2A, car ces images n'ont jamais été diffusées.
- Trois et quatre consoles, boss, butin partagé, modem réel, console réelle.
- Le cas des Mines (doc 545 §5) n'est pas revenu.
