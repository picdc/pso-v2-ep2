# 22 — Étude : jouer l'épisode 2 en ligne, seul avec des PNJ

_2026-12-20. Demande de l'utilisateur : garder le jeu seul avec PNJ (phase 170) dans l'épisode 2. **Étude seulement : rien n'est
programmé ni essayé.** Sources : C du jeu DC (decomp), `ext/zone190`, newserv local (branche `feature/dc-v25`, qui contient la branche
solo). newserv n'a pas de licence : faits seulement._

## 1. Le problème

- Les PNJ équipiers viennent de `$npc`, donc d'une partie **en ligne** sur newserv.
- Le choix de l'épisode (phase 190, doc 310) n'existe que **hors ligne**.
- Aujourd'hui, on ne peut donc pas parcourir l'épisode 2 avec des PNJ.

Un seul humain dans la partie : il n'y a personne avec qui synchroniser les monstres. Le gros du travail en ligne de la doc 18
(étape 4) n'est donc pas nécessaire ici.

## 2. Côté serveur (newserv)

| Fait | Où | Effet pour nous |
|---|---|---|
| `$npc` : une partie, un seul client, ni bataille ni défi ; envoie un 6x69 au client | `ChatCommands.cc` 3293 | marche à tout étage, tout épisode |
| Création DC V2 : l'octet `episode` de C1 veut dire « V1 permis » ; l'épisode est forcé à 1 | `ReceiveCommands.cc` 5044 | aucun moyen de dire « épisode 2 » aujourd'hui |
| Partie Ep2 : V1 et V2 interdits | `ReceiveCommands.cc` 4768 | à lever pour V2.5 |
| Cartes Ep2 jamais chargées pour V1/V2 | `DataIndex.cc` 1421 | le serveur ne connaît pas nos placements |
| Toute exception d'un gestionnaire : **déconnexion** | `GameServer.cc` 140 | voir ci-dessous |
| Ennemi absent de la carte serveur (6x0A, 6x0B et une vingtaine d'autres) : exception | `Map.cc` 6862 | **premier coup = déconnexion** |
| Demande de butin (6x60, 6xA2) contrôlée contre la carte, même en mode CLIENT | `ReceiveSubcommands.cc` 2866 | idem |
| Étage reçu (6x1F, 6x21) : aucun contrôle ; `area_for_floor` lève une exception à 0x12 et plus | `Lobby.cc` 172 | nos étages vont jusqu'à 0x10 : sans risque |
| Butin V1/V2 : mode CLIENT par défaut ; les modes serveur n'ont pas de table Ep2 V2 | `DataIndex.cc` 646 | garder CLIENT |
| EXP : calculée par le client en V2 | — | rien à faire |
| 6x75 : le drapeau est écrit dans la partie **et dans le personnage** (branche solo) | `ReceiveSubcommands.cc` 3144 | drapeaux Ep2 mêlés à ceux de l'Ep1 |

Vérifié par moi dans le code : déconnexion sur exception, cartes Ep2 non chargées, octet `episode`, exception d'ennemi absent, `$npc`.
Le reste vient d'une seule lecture.

## 3. Côté jeu (DC)

| Fait | Où | Effet |
|---|---|---|
| Début de partie en ligne : `online_game_init_table` (8C31BC48), puis le salon à l'étage 0xF | 8C114FA4 | le salon est l'étage 0xF : notre Gol Dragon à 0x10 convient |
| Changement d'étage : `online_floor_change_init_table` (8C31BD50), rang 0 = `challenge_mode_area_init`, qui remet le drapeau des étages à 0 | 8C115660 | même accroche que la phase 190 (rang 0 hors ligne) |
| Table de placements en ligne : `SetDataTableOn.rel` / `OnUlti` (séquence 0x10) | 8C09F2B8 | à remplacer par la table Ep2 comme hors ligne |
| Variantes : envoyées par le serveur (commande 64, 8C019B14) | — | tirées pour l'Ep1 : le jeu doit les remplacer pour l'Ep2 |
| Fiches de combat en ligne : `BattleParamEntry_on.dat` | 8C179A10 | les zones Ep2 remplacent les fiches en mémoire : on garde celles du hors-ligne GC, sans gravité seul |
| Monstres Ep2 portés : visent par les fonctions du jeu (`TObjEneDD_ST_find_nearest_*`, `entity_find_nearest_player_in_view`) | `ext/enemy*` | les PNJ, joueurs de type 3, sont visés comme des joueurs |
| PNJ : IA sur la liste des ennemis du jeu | doc arch 38 | les monstres Ep2 sont des `TObjEnemy` : ils devraient être vus (non essayé) |

## 4. Deux chemins

**A. Serveur tolérant (conseillé pour commencer).** Une partie « Ep2 V2.5 » :
1. le client V2.5 la demande (octet `episode` = 2 dans C1, avec la sous-version 0x2A) ;
2. le serveur la ferme à tout autre joueur, garde le butin en mode CLIENT, et **relaie sans contrôler** les commandes qui visent un ennemi,
   un objet ou une demande de butin inconnus, au lieu de déconnecter. Il garde une carte (celle de l'Ep1) pour ne jamais rester sans ;
3. les drapeaux 6x75 de cette partie ne sont pas écrits dans le personnage (ou dans une plage à part).

Gain : rapide, peu de code serveur. Limite : seul ; le serveur ne sait rien des monstres Ep2 (pas de butin serveur, pas de compteur).

**B. Carte serveur exacte.** Le serveur charge les placements Ep2 du GC pour DC V2.5, avec notre table étage → zone (Gol Dragon à 0x10).
Il faut que l'indexation des ennemis soit la même des deux côtés, enfants compris : c'est fragile, car nos monstres réservent des enfants
à la manière du DC. Nécessaire seulement pour jouer à plusieurs humains, avec la synchronisation de la doc 18, étape 4.

## 5. Travail pour le chemin A

| Lot | Contenu | Où |
|---|---|---|
| 1 | Écran d'épisode aussi avant une partie en ligne ; C1 porte 2 si Ep2 | jeu : `ext/zone190`, écran 24, `TProtocol_send_create_game` 8C02F374 |
| 2 | Accroches en ligne : rang 0 des deux tables en ligne, table de placements `On`, variantes Ep2 tirées par le jeu, zones de butin | jeu : mêmes fonctions que la phase 190 |
| 3 | Partie « Ep2 V2.5 » : drapeau de partie, fermée aux autres, gestionnaires tolérants, 6x75 à part | newserv, branche locale `feature/dc-v25` (non poussée) |
| 4 | Image commune : choix d'épisode + objets + PNJ (170) + progression (155/156) + connexion rapide (157) | outil de construction |
| 5 | Essais : Flycast isolé + newserv local, `$npc`, chaque zone Ep2, un boss, mort, retour, butin | `tests/jeu/` |

Les lots 1 et 2 touchent le code de la session Lieux (`ext/zone190`) : à faire par elle, ou après accord, dans une phase à part.

## 6. Non vérifié

- Que les PNJ attaquent bien les monstres Ep2, et surtout les boss (arènes, phases).
- Les commandes que nos monstres et boss envoient en ligne (`is_online_game` dans sept monstres portés) : certaines peuvent viser
  des ids que le serveur ne connaît pas, en plus des coups.
- Ce que fait le jeu en ligne des variantes reçues pour les étages Ep2.
- Que la progression partagée (155) ne prenne pas un drapeau Ep2 pour un drapeau Ep1.

## 7. Lot 3 fait : la partie « épisode 2 V2.5 » dans newserv

_2026-12-20. Demande de l'utilisateur (« Oui »). Branche locale `feature/dc-v25` du newserv (`../scratch/p181/newserv`), commit
`88e387b5`, **non poussé**._

- **Demande** : un client DC V2 de sous-version 0x2A qui envoie 2 dans l'octet `episode` de C1. Le jeu ne le fait pas encore (lot 1).
- **Effet** : partie marquée `V25_EP2_SOLO`, mode normal seulement. Le serveur garde ses cartes de l'épisode 1.
  - Tout autre joueur est refusé, avec le message des parties « Solo ».
  - Butin : client seulement ; `$dropmode` n'accepte que `client` ou `none`.
  - Une sous-commande qui lève une erreur est notée dans le journal (« Ignored error in subcommand ») et relayée, sans déconnexion.
  - Un objet lâché par un monstre ou une caisse inconnus du serveur (6x5F) est quand même posé au sol côté serveur, pour qu'on puisse
    le ramasser. Un objet au code inconnu de newserv est noté sous son code.
- **Ailleurs, rien ne change** : le contrôle se fait par le drapeau de la partie.

**Essais** (`tests/jeu/ep2_solo.py`, Flycast isolé, disque V2.5 de la phase 181 ; l'octet est forcé par l'essai en 8C02F3F0) :

| | Épisode 2 forcé | Témoin |
|---|---|---|
| partie marquée | oui | non |
| une deuxième V2.5 rejoint | non (reste au salon) | oui |
| `$npc 10` | PNJ créé | PNJ créé |
| 6x0A vers l'ennemi 0xFFF | relayé, « Ignored error », toujours connecté | « Error processing client command » : le serveur ferme la connexion |

Trouvé en essayant : un ennemi **qui existe** dans la carte Ep1 du serveur (0x7FF) est accepté sans erreur, et le serveur met à jour
un autre ennemi (E-8D8). Seul, c'est sans effet visible.

Tests de newserv : mêmes résultats qu'avant (17 sur 19 ; `game-tables` sans `bindiff`, les mêmes 15 relectures de journaux en échec).

Non essayé : un objet lâché par un monstre inconnu (6x5F), le ramassage, une vraie zone Ep2 en ligne (lots 1 et 2).

## 8. Butin tiré par le serveur (question de l'utilisateur)

Possible, mais après le lot butin de la session Objets. Il faut trois choses dans newserv, pour les seules parties `V25_EP2_SOLO` :

1. **Le monstre** : prendre le type (`rt_index`) et l'étage dans la demande 6x60 du jeu, au lieu de les chercher sur la carte serveur.
   Zone de butin : la table étage → zone de la phase 190 (doc 310 §3).
2. **Les tables** : celles de l'épisode 2 que la session Objets écrira pour le disque (ItemPT, ItemRT, codes DC). Le serveur et le jeu
   tireraient alors dans les mêmes tables.
3. **Les objets** : notre ItemPMT, celle de l'image, comme table « V2.5 ». Sans elle, newserv ne connaît pas les objets portés.

Le mode serveur ne servirait qu'à jouer à plusieurs (butin séparé). Seul avec des PNJ, le butin du jeu suffit.

## 9. Lots 1 et 2 faits (phase 196)

_2026-12-21._ Ligne « Ver.2 Episode 2 » au comptoir, octet `episode` = 2 dans C1, étages Ep2 en ligne. Vu dans Flycast avec le
newserv du lot 3 : partie marquée, PNJ, Temple Alpha. Doc [dc/316-ep2-en-ligne.md](dc/316-ep2-en-ligne.md). Correction du §3 :
8C019B14 traite la commande 67 (salon) ; la commande 64 passe par 8C02E098 puis 8C019888.

