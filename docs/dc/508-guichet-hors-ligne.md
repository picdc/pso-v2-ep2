# 508 — Recruter un PNJ au guichet de la guilde, hors ligne (phase 408)

_2026-12-23. En ligne : [doc 505](505-guichet-pnj.md). Étude : [doc 504](504-recruter-pnj-etude.md)._

## 1. En jeu

Hors ligne, Pioneer 2 ou Labo, **hors quête** : le même menu, les mêmes neuf PNJ, le même message d'équipe pleine. Le PNJ est au niveau du
joueur (ou du modèle, avec `--guichet-niveau modele`). Il n'est pas sauvegardé.

## 2. Pas pendant une quête

Une quête qui commence efface les PNJ. Pendant la quête, le guichet hors ligne garde sa question d'origine : pas de recrutement.

La raison : une quête peut créer ses propres équipiers, à une place écrite dans son script. En ligne, newserv lit ce script et évite ces
places. Hors ligne, l'état des joueurs en mémoire ne suffit pas : il montre les places prises maintenant, pas celles que la quête prendra
plus tard. Deux personnages à la même place, c'est un défaut que nous ne savons pas défaire.

**Pour l'ajouter un jour** : à la création d'un équipier de quête, effacer d'abord le PNJ recruté à cette place, et son IA. Quatre
créations à détourner. **Décision de l'utilisateur (2026-12-23)** : pas pour l'instant ; on y reviendra en analysant les quêtes.

## 3. Code

Dans `ext/guichet406`, deux mots de plus :

| Mot | Avant | Rôle |
|---|---|---|
| 8C159798 | 8C1597D4 | ouverture du guichet hors ligne |
| 8C1597A4 | 8C159A50 | liste des quêtes : notre menu avant |

Le guichet crée lui-même la commande 6x69 et la donne à 8C036BEC `send_subcommand`, comme les quêtes. Place : la dernière libre, de 3 vers 1.

## 4. Essais

**Banc** (`tests/test_guichet406.py`, 14 tests, dont 2 hors ligne) : menu, sortie, équipe pleine ; trois PNJ créés par la vraie commande 6x69
que le guichet fabrique, places 3, 2, 1, au niveau du joueur.

**Flycast**, vrai guichet (`tests/jeu/guichet408.py`, `../scratch/p372/image13`), même résultat sur Pioneer 2 et au Labo :

| Étape | Vu |
|---|---|
| Ash, Montague, Elenor recrutés un par un | niveau 200 comme le joueur, à côté de lui |
| Quatrième demande | « Your team is full. » |
| Étage 1, puis retour en ville | les trois suivent |
| « Quests » | la liste d'origine |
| « Magnitude of Metal » prise | les trois PNJ partent ; la quête crée son équipier **en place 3** |
| Guichet pendant la quête | texte d'origine, pas de menu |

La place 3 est celle de notre premier PNJ : la limite du §2 n'est pas théorique.

L'essai du Labo prend une quête de l'épisode 1 : le jeu passe alors sur Pioneer 2, comme avant.

Marge de l'extension : 33 440 octets (33 664 avant).

## 5. Pas vérifié

- Console, combat, cadence avec trois PNJ dans les jungles.
- Mort du joueur ou d'un PNJ recruté hors ligne (vue avec un PNJ 6x69, doc 437).
- Sauvegarder et quitter avec des PNJ dans l'équipe.
