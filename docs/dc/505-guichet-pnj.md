# 505 — Recruter un PNJ au guichet de la guilde, en ligne (phases 405 à 407)

_2026-12-23. Étude et décisions : [doc 504](504-recruter-pnj-etude.md). PNJ équipiers : docs 290 et 437._

## 1. En jeu

Partie en ligne, un seul humain, Pioneer 2 ou Labo. Au guichet de la guilde :

1. « Quests » ou « Recruit a partner ». Pendant une quête : « Current quest » ou « Recruit a partner ».
2. Neuf PNJ : Ash, Sue, Kireek, Bernie, Gilliam, Elenor, Alicia, Montague, Karen. À droite : classe, niveau, arme, technique.
3. Le PNJ arrive. Un par visite.

| Cas | Effet |
|---|---|
| « Quests », « Current quest » | la suite d'origine, sans changement |
| B dans la liste des PNJ | retour au premier menu |
| B au premier menu | au revoir |
| Quatre places prises | « Your team is full. » |
| Un autre humain dans l'équipe | « Partners only join hunters who are alone. » Le serveur refuserait |
| Une quête commence | les PNJ partent, comme avec `$npc` ; on en recrute d'autres pendant la quête |

## 2. Niveau

- Par défaut : celui du joueur à ce moment. Toutes les stats suivent, avec la table des classes du jeu. Le PNJ garde ensuite ce niveau.
- `--guichet-niveau modele` : base du modèle + 0, 25, 50 ou 150 selon la difficulté.
- L'arme et les objets restent ceux de la difficulté.
- Un `$npc` tapé au clavier et les PNJ des quêtes gardent le niveau du modèle.

## 3. Code

`ext/guichet406`, `tools/dc/guichet406.py`. Dans l'image commune ; `--guichet off` rend le menu d'origine.

| Mot | Avant | Rôle |
|---|---|---|
| 8C208AB8 | 8C208B00 | ouverture du guichet : menu remis à zéro |
| 8C208AC0 | 8C209008 | liste des quêtes : notre menu avant |
| 8C208ACC | 8C208DD0 | quête en cours : notre menu avant |
| 8C110B74 | 8C10C04C | création par 6x69 : niveau du joueur, si le PNJ a été demandé ici |
| 8C110B78 | 8C01E790 | même création : le PNJ arrive derrière le joueur |
| 8C208CE4, 8C21DE84 | 8C25BE3C | « membres prêts » : un PNJ éloigné ne compte plus |

**Pourquoi les trois derniers mots.** Le guichet attend que toute l'équipe soit à moins de 50 du chef, PNJ compris. Au Labo, le premier PNJ
arrivait loin et n'avançait pas jusqu'au guichet : « Wait until all of your members are ready. », et plus aucune quête possible.
Le défaut existait déjà avec `$npc`. Un PNJ ne compte plus : une quête l'efface de toute façon. Un humain compte toujours.

Le choix envoie `$npc N` par 8C02E95C `TProtocol_send_chat`, comme le clavier. Noms des armes, niveaux et techniques : lus dans les tables
du jeu. Seul le chef de l'équipe a ce guichet ; seul, on est toujours le chef.

**newserv local**, `feature/dc-v25`, commit `cba4b098`, jamais poussé : les places des PNJ sont libérées quand une quête commence, et quand
un humain prend la place. Sans lui, le recrutement en quête peut être refusé.

## 4. Essais

**Banc** (`tests/test_guichet406.py`, 12 tests) : tous les chemins du menu, texte envoyé, fiche, refus, membres prêts ; PNJ créé par la vraie
commande 6x69, au niveau du joueur ou du modèle, posé derrière le joueur ; options de l'outil.

**Flycast**, newserv local, partie en Hard, seul, vrai guichet (`tests/jeu/guichet406.py`, `../scratch/p372/image12`) :

| Étape | Pioneer 2 | Labo |
|---|---|---|
| Ash, Montague, Elenor recrutés un par un | niveau 200 comme le joueur, à 12 à 16 de lui | pareil |
| Quatrième demande | « Your team is full. » | pareil |
| Étage 1, puis retour en ville | les trois suivent | pareil (Temple) |
| « Quests » | la liste de newserv ; B : rien ne change | pareil, PNJ loin du guichet |
| Quête 58 | les trois PNJ partent | non essayé (quête de l'épisode 1) |
| Kireek recruté pendant la quête | arrivé, niveau 200 | — |
| « Current quest » | question d'origine, « NO » : la quête continue | — |

Aucune erreur du serveur. Marge de l'extension : 33 664 octets (38 016 avant). Photos : `../scratch/p160/flycast/parties/p406b`, `p406d`,
`p406f`, `p406h` (hors dépôt).

**Déjà là avant** : au Labo, la caméra du guichet montre un décor presque noir. Même vue hors ligne avant cette phase (`../scratch/p390`).

## 5. Pas vérifié

- Console, et cadence avec trois PNJ dans les jungles.
- Le message « Partners only join hunters who are alone. » : banc seulement. Un humain qui rejoint une équipe avec PNJ : pas essayé.
- `--guichet-niveau modele` : banc seulement, pas d'image construite.
- Un combat avec un PNJ de niveau 200 et une arme de base.
- Une quête qui crée ses propres équipiers. Le serveur évite leurs places ; s'il refuse, son message suit le nôtre.
- Hors ligne : phase suivante, le guichet hors ligne ne change pas.
