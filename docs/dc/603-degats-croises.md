# 603 — Un ou deux points de dégâts d'écart entre consoles (phase 463)

_2026-12-27. Étude. Aucun changement du jeu ni du serveur ; le banc `quatre370.py` est corrigé._

## 1. Résultat

**Cause : le jeu d'origine.** Deux joueurs frappent le même monstre presque en même temps. Leurs messages de dégâts se croisent sur le réseau.
Chaque console garde alors le total de l'autre. Le coup suivant remet tout le monde d'accord.

- Ce n'est ni un arrondi, ni un tirage local, ni une lecture du banc à deux instants : l'écart dure, et les paquets donnent ses valeurs exactes.
- Ce n'est ni la phase 462, ni aucun de nos changements : le disque d'origine fait pareil.
- Le doc [568](568-ep2-a-quatre.md) §4 l'avait déjà décrit pour l'étage 11. Les notes de la phase 462 (« cause non trouvée ») l'avaient manqué.
- L'écart est petit parce que les deux coups ont presque la même force. Avec deux coups inégaux, il est plus grand (30 points mesurés).

## 2. Le code

| Fonction | Adresse | Ce qu'elle fait |
|---|---|---|
| `TObjEnemy_send_state_update` | 8C012CFC | total = PV au plus − PV **de cette console**, puis envoi |
| `enemy_send_state_6x0A` | 8C012E2C | message 6x0A : identifiant, indice, **total**, drapeaux |
| `sub6x0A_handler` | 8C012EFC | **remplace** le total par celui reçu, puis PV = PV au plus − total |

Le message porte un total, pas un coup. Rien n'est additionné à l'arrivée. Ces trois fonctions sont identiques à l'octet entre le disque d'origine,
l'image 443 et l'image 462. newserv relaie sans changer les valeurs.

## 3. Les trois écarts de la phase 462

Totaux envoyés, dans l'ordre du serveur, puis totaux lus sur les consoles :

| Passage | Monstre | Avant-dernier envoi | Dernier envoi | Lus |
|---|---|---|---|---|
| gc3 | 0x1451 | B : 744 | A : 743 | A 744 ; les autres 743 |
| 443-1 | 0x1430 | B : 347 | A : 349 | A 347 ; les autres 349 |
| gc2 | 0x142A | C : 2 067 | B : 2 066 | B 2 067 ; C et D 2 066 |

Les coups croisés existent dans les sept passages, mode classe compris : 58 totaux qui reculent d'un envoi au suivant. Le banc ne les voyait que si
aucun autre coup ne suivait. Les trois passages classe sans écart étaient donc de la chance.

## 4. Preuve en jeu, disque d'origine

`tests/jeu/croises463.py` : deux consoles, un même monstre, un coup chacune. D'abord ensemble, puis à tour de rôle. Monstres survivants seulement.

| Image | Ensemble : écarts | Tour à tour : écarts | Écarts expliqués par deux envois croisés |
|---|---:|---:|---:|
| Disque d'origine, épisode 1, sans nos changements | 5 sur 12 | 0 sur 10 | 5 sur 5 |
| Image 462, épisode 2 | 4 sur 12 | 0 sur 12 | 4 sur 4 |

**Effet plus gênant que l'écart : un des deux coups est perdu.** Exemple sur le disque d'origine : deux coups de 55 sur un monstre intact, total final 55.
Sur les tours où les deux consoles ont envoyé un total, un coup est perdu 8 fois sur 10 (origine) et 4 fois sur 7 (image 462). Le banc fait exprès de
frapper au même instant : ce n'est pas la fréquence d'une vraie partie. Un vrai modem, plus lent, élargit la fenêtre ; pas mesuré.

## 5. Correctifs possibles du jeu

| Correctif | Effet | Coût |
|---|---|---|
| Aucun | comme l'original | 0 |
| Garder le plus grand des deux totaux à l'arrivée | plus d'écart ; **le coup reste perdu** | 172 octets d'extension (fonction compilée), un pointeur |
| Envoyer le coup au lieu du total | plus d'écart, plus de coup perdu | nouveau message, jeu **et** newserv ; non chiffré |

- Deuxième ligne : la fonction passe de 160 à 172 octets, elle ne tient plus à sa place. Il resterait 24 756 octets sur 24 928. Taille compilée,
  correctif **pas essayé en jeu**. Risque : un total qui doit baisser (monstre recréé ou soigné) ne baisserait plus. À étudier avant.
- Troisième ligne : change le protocole. Un joueur sur le disque d'origine ne comprendrait pas le message.

**Avis : ne rien changer au jeu.** L'écart se répare seul au coup suivant, et il ne bloque ni mort, ni butin, ni vague dans les passages mesurés.

## 6. Correctif du banc

`quatre370.py` n'excuse un écart que si tout est réuni : même monstre, seuls dégâts et PV diffèrent, et les deux derniers 6x0A du serveur, de deux consoles
différentes, donnent exactement les totaux lus. L'écart ôté est noté (`croises`). Tout autre écart reste une faute (`tests/test_croises463.py`).

- Sur les vrais journaux de la phase 462, les trois écarts sont reconnus.
- Un passage complet du banc corrigé (image `gc`, étage 11, carte 21) : 0 refus, 78 monstres sur 78, 8 comparaisons bonnes sur 9. La neuvième est une
  faute d'une autre forme, gardée à raison : §6 bis. Aucun coup croisé n'était visible à une comparaison de ce passage.

### 6 bis. L'arrivant en retard d'un coup

Même famille que l'« arrivant en retard » du doc [568](568-ep2-a-quatre.md) §4, dont la cause n'était pas connue. Monstre 0x1437, D arrive pendant le combat :

| Heure | Paquet | Total |
|---|---|---:|
| 16:56:17 | C frappe | 56 |
| 16:56:18 | D entre dans la partie ; juste après, C frappe, le serveur l'envoie à A, B **et D** | 76 |
| 16:56:23 | A envoie à D l'état des monstres (6x6B, décodé) | **56** |

Résultat : A, B et C ont 76, D garde 56. Plus d'écart à la comparaison suivante.
- **Sûr** : l'état envoyé par A est plus vieux que le coup, et D avait reçu ce coup avant l'état.
- **Pas établi** : ce que D a fait du premier message (jeté, ou appliqué puis écrasé par l'état). Pas comparé avec le disque d'origine.
- Le cas « tous ses PV chez l'arrivant » (étages 4 et 10 du doc 568) n'est pas revu ici.

## 7. L'attente de 45 minutes (gc1)

Le doc 602 disait « resté sur un monstre » : **c'est faux**. Le banc allait d'arrêt en arrêt, des vagues sortaient, mais la console A n'a envoyé **aucune
attaque** depuis son arrivée à l'étage 11. Chaque arrêt attendait alors ses coups manqués, jusqu'à la limite de temps.

- Ce n'est ni la 462 ni l'Ultimate : deux passages de la phase 444 ont la même trace, au même étage, avec l'image 443 en Ultimate ; gc1 était en Hard.
- **Cause pas établie.** La phase 444 l'étudie déjà ; rien n'est refait ici. Un garde-fou (arrêt après trois arrêts sans coup) existe dans son banc.

## 8. Limites

- Flycast et newserv local seulement : pas de console, pas de vrai modem.
- « Arrivant en retard » : un seul cas lu dans les paquets (§6 bis), sans essai dédié.
