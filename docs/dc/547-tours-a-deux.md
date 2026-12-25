# 547 — The East Tower et The West Tower à deux (phase 348)

_2026-12-25. Étape 2 du doc [544](544-ep2-plusieurs-humains.md). Parties à deux : [546](546-ep2-a-deux.md). Essai : `tests/jeu/tours348.py`.
**Aucun code de jeu : extension 0 octet, aucun mot du jeu, aucun fichier de disque.**_

## 1. Résultat

Les deux quêtes se jouent à deux, du guichet du Labo à la quête réussie. Seule la condition « un joueur » des fichiers servis est levée
(`tools/dc/quest416.py`, `META`). Il faut l'image de la phase 347 et le serveur `phase347-ep2-multi`.

## 2. Vérifié

Flycast, serveur local, Hard, deux consoles, image de la 347 avant l'arrivée de la 436.

| Quoi | The East Tower | The West Tower |
|---|---|---|
| Guichet : le chef choisit, l'autre attend à côté | quête chez les deux | quête chez les deux |
| Étages | 5 et 17 | 10 et 17 |
| B rentre au Labo pendant que A se bat, puis revient | accord | accord |
| Epsilon (PV mis à 1, tué à l'arme par A) | mort chez les deux | mort chez les deux |
| Fin (registre 254), retour au Labo, réussite (255) | les deux | les deux |
| Comparaisons | 12 sur 12 | 12 sur 12 |

## 3. À savoir

- Le guichet demande que **tous les membres soient à moins de 50 du chef** (8C25BE3C). Sinon : « Wait until all of your members are ready. »
- Après l'Epsilon, la quête attend que **chaque** joueur coure un instant.
- Un Recon blessé a tous ses PV chez un joueur qui revient, jusqu'au prochain coup : comme sur GC (doc 546 §4). Vu une fois à l'étage 10.

## 4. Pas vérifié

- Le trajet à pied, les vagues et les portes à clé : l'essai pose les joueurs près de chaque chose.
- La demande de Hopkins et de son père à deux ; la récompense en mésètas de chaque joueur.
- Trois et quatre joueurs, charge et tas compris ; départ d'un joueur en pleine quête ; mort d'un joueur ; console réelle.

## 5. Refuser les images d'avant la 347 (chiffré, pas fait)

**Abandonné** (utilisateur, 2026-12-25) : ces images n'ont jamais été diffusées. Voir le doc [546](546-ep2-a-deux.md) §6.

Aujourd'hui, une image V2.5 plus ancienne peut rejoindre une partie d'épisode 2, et elle jouerait l'épisode 1.

| Côté | Changement | Coût |
|---|---|---|
| Client | annoncer 0x2B au lieu de 0x2A : un octet d'un mot déjà changé (8C01534A, phase 378) | **0 octet** |
| Serveur | accepter 0x2B comme V2.5, et ne laisser entrer que lui dans une partie d'épisode 2 | quelques lignes |

- newserv n'emploie pas 0x2B à 0x2F. Une prochaine rupture prendrait le numéro suivant.
- Les images anciennes gardent tout le reste : salon, parties d'épisode 1, avec les nouvelles.
- **Contrepartie** : un serveur qui ne connaît pas 0x2B refuse l'image, comme pour 0x2A aujourd'hui. Il faut donc mettre le serveur à jour **avant** de
  donner l'image.
- Le numéro 0x2A est une décision de l'utilisateur (doc [478](478-version-0x2a.md)) : le changer lui revient.

## 6. Banc de charge 343, image avec la 347

q494, Jungle Est, hors ligne, 95 monstres, deux équipes :

| Équipe | Refus | Creux du tas | Plus grand bloc | TA au plus |
|---|---|---|---|---|
| RAcaseal, FOnewm, RAcaseal, FOmar | 0 | 106 464 | 104 352 | 0,863 |
| RAcaseal et trois FOmar | 0 | 106 464 | 104 352 | 0,961, une fois, pendant les morts en masse |

Refait deux fois avec les trois FOmar : TA 0,792 et 0,802 au plus, 0 refus, creux 106 048 et 106 304, plus grand bloc 86 144 et 104 416.
Le 0,961 n'est donc pas revenu ; il dépend du combat. **Expliqué en phase 349** : défaut du banc, doc [548](548-pointe-ta.md).

Mémoire : même creux qu'à la 436, à 416 octets près. Le 0,961 est au ras de la limite acceptée pour cette carte. Hors ligne, le code de la 347 ne sert pas.
