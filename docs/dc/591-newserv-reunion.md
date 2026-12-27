# 591 — Réunion des branches newserv pour les quêtes en ligne (phase 451)

_2026-12-27. Lot 1 du doc [590](590-quetes-gc-en-ligne-etude.md). **Branche locale seulement, rien poussé. `feature/dc-v25` n'a pas bougé.**_

## 1. Résultat

- Branche `phase451-reunion` du dépôt newserv local, tête **129215cda**, partie de `feature/dc-v25` (312b02db9).
- Deux fusions sans avance rapide, pour garder la trace : 1d5a698c4 (`phase347-ep2-multi`), puis 129215cda (`phase359-ep2-maps`).
- **Aucun conflit.** L'arbre obtenu est identique, fichier pour fichier, à 0f793c0a2 (tête de `phase359-ep2-maps`, serveur des phases 359 à 373).
- Huit fichiers changent par rapport à 312b02db9 (128 lignes ajoutées, 19 retirées) : `DataIndex.cc/.hh`, `Lobby.cc/.hh`, `Map.cc`,
  `ReceiveCommands.cc`, `ReceiveSubcommands.cc`, `SendCommands.cc`.
- Construite dans un arbre de travail à part (`scratch/p451/newserv`, construction `scratch/p451/build-newserv`), mêmes bibliothèques
  que la phase 359. Le dépôt principal (`scratch/p181/newserv`) garde sa branche et ses fichiers.

## 2. Branches examinées

| Branche | Tête | Employée par | Décision |
|---|---|---|---|
| `phase347-ep2-multi` | 2bd0b4951 | phases 347 et 348 (docs 546, 547), fusionnées | réunie |
| `phase359-ep2-maps` | 0f793c0a2 | phase 359 (doc 549), puis 360 à 373 (serveur `scratch/p359/build-newserv`, ex. doc 578) | réunie ; contient déjà 2bd0b4951 |
| `phase419-unseal` | 312b02db9 | phase 419 (doc 519), fusionnée | déjà dans `feature/dc-v25` (c'en est la tête) : rien à faire |
| `phase376-ep2-maps` | da66c6c6e | phase 376 de Lieux (correctif Merikle / Mericus), **pas encore fusionnée** | laissée : son seul commit en plus est le correctif Mericarol |
| `phase376-mericarand` | 182274856 | même phase 376 | exclue (consigne) |
| `phase445-*` | 5f9fddf0b, 1872468a4 | Objets, en cours | exclues (consigne) |

- da66c6c6e et 182274856 sont le **même correctif** (même `git patch-id`, `Map.cc`, 7 lignes), posé sur deux bases. Il viendra avec la
  fusion de la phase 376.
- Conséquence : les écarts Merikle / Mericus du doc 578 §4 restent possibles avec ce serveur (butin seulement).

## 3. Contrôles

- Construction : sans erreur.
- Tests de newserv (`ctest`) : 17 sur 19. Les deux échecs ne viennent pas de la réunion :
  - `game-tables.test.sh` : l'outil `bindiff` manque sur cette machine ;
  - `log-replays` : 15 rejeux sur 16 échouent (« Received command does not match expected »). **Les mêmes 15**, à l'identique, échouent
    avec le binaire de base (`scratch/p415/build-newserv`, 312b02db9 construit le 24 décembre). Échec antérieur à la réunion, venu des
    branches DC de ce dépôt ou de son âge ; pas cherché.
- Cartes : `newserv_export.py --verifier` sur le serveur d'essai (cartes de l'épisode 2 exportées de l'image de la phase 372) :
  « les cartes du serveur sont celles de l'image ».
- Au jeu : le banc de la phase 453 (doc 593) tourne sur ce binaire.

## 4. Pour l'utilisateur

- Faire avancer `feature/dc-v25` : `git -C scratch/p181/newserv merge --ff-only phase451-reunion` (avance rapide possible).
- Puis fusionner la phase 376 (Mericarol) et les branches `phase445-*` quand Lieux et Objets les auront finies.
