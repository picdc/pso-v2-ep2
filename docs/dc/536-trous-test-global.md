# 536 — Les trous du deuxième test global (phase 426)

Doc 482 (§6) laissait trois essais non rejoués. Ils le sont, sur l'image de la phase 422. **Aucun code de jeu changé.**

| essai | outil | résultat |
|---|---|---|
| q201 « Dream Messenger », hors ligne | `tests/jeu/reve426.py` | jouée de l'offre à la récompense : 1 000 Meseta en Normal |
| sauvegarde 296, carte neuve | `tests/jeu/sauve296.py --banque` | aucune faute |
| en ligne Ep2 | `tests/jeu/ep2_enligne.py` | bon ; témoin bon |

## 1. q201 hors ligne

Suite vue : liste du guichet, enfant et père au Labo, Côte de nuit (étage 16), NiGHTS, compte à rebours de 15 minutes, quatre billes,
salles 9, 11 et 13, interrupteur de la barrière laser, scène finale, retour au Labo, enfant, père, guichet (« Received 1000 Meseta »).

Ce que l'outil fait à la place du joueur : il le pose aux endroits voulus, abat les monstres d'un coup, rend ses PV et ramène la bourse
à 1 000 avant la récompense (la fiche d'essai est au plafond). Les portes, les vagues et le script avancent seuls. Le combat lui-même
n'est donc pas jugé ici.

Trois erreurs d'essai ont coûté du temps ; aucune ne venait du jeu :

- **Une zone de quête ne se déclenche qu'à l'entrée** (`TObjQuestCol_check_trigger`, 8C19D734). Un joueur déjà dedans quand la porte
  s'ouvre doit ressortir et rentrer. Un vrai joueur bouge : il ne le verra pas.
- Les positions des déclencheurs de vagues lues dans le `.dat` sont décalées de (+80, −40) en jeu. Les vraies se lisent sur les
  `TObjEvtCollision` vivants. Le jeu refuse de poser le joueur hors du sol : il reste où il était.
- L'enfant et le père ne répondent qu'à moins d'une quinzaine d'unités. Leurs étiquettes de script (+0x3C4) : 0xC8 et 0xCD.

Repères : interrupteurs de porte en 8C473540 (0x20 octets par étage, bit de poids fort d'abord, numéro + 1) ; bourse du joueur en
`*(joueur + 0x184) + 0x20`.

`quete390.py` choisit maintenant la quête par le nom de son fichier (`--quete event201`) : le rang dans la liste peut changer.

## 2. Sauvegarde

Carte d'essai avec le seul `PSO______SYS` (185 blocs libres), jamais celle de l'utilisateur.

- Conversion : `PSO_V25__SYS` de 20 blocs, bloc marqué « converti », 165 blocs libres ensuite.
- L'ancien fichier est identique à l'octet, après la conversion et après le rechargement.
- Nouveau : **200 armes toutes différentes** en banque, écrites par l'outil en mémoire, sauvées par la tâche du jeu, puis relues
  pareilles après un nouveau démarrage (60 dans la fiche, 140 dans le bloc d'extension).
- Pas vu : le dépôt et le retrait par le guichet de la banque, et la carte sur une vraie console.

## 3. En ligne Ep2

Serveur local (newserv de test), réseau isolé.

- Partie créée par la ligne « Ver.2 Episode 2 » : marquée Ep2 par le serveur, étages 1 à 14 et 16 en zone 0x12, PNJ `$npc` présent,
  Temple Alpha atteint, retour en ville. Aucune erreur au journal du serveur.
- Témoin (ligne « Ver.2 ») : partie de l'épisode 1, non marquée.
