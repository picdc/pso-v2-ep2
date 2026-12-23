# 503 — Monuments actifs d'emblée (phase 403, règle 31)

_2026-12-23. Demande de l'utilisateur. Doc 20 §7 ; bloc des règles : doc 370._

## 1. Ce que fait un monument

Trois monuments, `TOMonumentAncient02` (type 0x0156), un par carte : Forêt 2, Grottes 2, Mines 2.

| État | Ver.2 | GC |
|---|---|---|
| 0, éteint | passe à 1 **si le drapeau 42 est posé** (Vol Opt vaincu), 8C0F213C | passe à 1 **toujours**, 80172EF8 |
| 1, prêt | on peut le viser et le toucher | pareil, sauf à plusieurs sur une console |
| 2, touché | bruit ; il tremble et clignote ; pose son drapeau | pareil |

- Drapeaux posés : 44 (Forêt), 45 (Grottes), 46 (Mines). Quand les trois y sont : 47.
- Déjà touché : il revient à l'état 2 à la visite suivante.
- La réaction au joueur et la pose des drapeaux ont été comparées : aucune autre différence.
- `TOMonumentAncient01`, le monument à texte des Ruines, est un autre objet. Pas touché.

## 2. Progression et quêtes

| Lecteur | Effet |
|---|---|
| Porte des Ruines, `TODoorVoShip`, salle de Vol Opt | un sceau par drapeau 44 à 46 ; ouverte avec le 47. En ligne : toujours ouverte |
| Vol Opt, 8C207154 et 8C13A808 | choisit ses groupes d'objets selon le 47. Cas déjà possible en Ver.2, quand on rejoue Vol Opt |
| Quêtes hors ligne, conditions 8C22F250 | aucun de ces drapeaux |
| Scripts de quête, disque d'origine et nos images | aucun ne lit ni n'écrit les drapeaux 40 à 48 |
| Quête 17, Grottes 2 | seule quête avec un monument ; il s'active plus tôt aussi |
| Épisode 2 | aucun monument de ce type |

- **On ne saute rien** : la porte est dans la salle de Vol Opt. Il faut toujours l'atteindre.
- Le changement visible : si les trois monuments sont touchés avant, la porte est ouverte dès la victoire. Plus besoin de revenir.
- Règle coupée ensuite : les drapeaux posés restent, et sont valables en Ver.2.

## 3. Code

`ext/regles403` : un seul mot, 8C0F21B0. C'est l'adresse de `quest_flag_get` que lit la tâche du monument, pour un seul appel.
Il mène à une fonction qui répond oui si la règle 31 est active et si l'on est hors ligne ; sinon, elle lit le drapeau.

**Hors ligne seulement**, comme demandé. En ligne, la porte est toujours ouverte : la règle n'y servirait à rien.


## 4. Essais

**Banc** (`tests/test_regles403.py`) : un seul code lit le mot 8C0F21B0 ; la vraie tâche du monument, jouée avec la règle active,
coupée, et en ligne ; les placements des trois cartes. Bon.

**Flycast**, hors ligne, Normal, image commune (`tests/jeu/monuments403.py`, `../scratch/p372/image10`) :

| Étape | Vu |
|---|---|
| Départ | drapeaux 42 et 44 à 48 effacés |
| Règle coupée en mémoire, Forêt 2 | état 0 : le monument reste éteint |
| Règle active, Forêt 2 | état 1 |
| Touche A devant chaque monument | drapeaux 44, 45, 46, puis 47 ; le 42 reste à 0 |
| Vol Opt | le combat commence et finit ; drapeau 42 posé |
| Porte des Ruines | plus aucun sceau |
| Ruines 1 | étage chargé, drapeau 48 posé |

Coût : marge de l'extension 38 016 octets (38 080 avant). Rien en tas ni en TA.
Photos : `../scratch/p160/flycast/parties/p403/` (hors dépôt).

## 5. Pas vérifié

- Console.
- Le trajet à pied : l'essai change d'étage par une commande et met les PV de Vol Opt à 0. La porte des Ruines n'a pas été franchie
  à pied ; seuls ses sceaux ont été lus.
- La quête 17 en jeu, et les autres difficultés.
