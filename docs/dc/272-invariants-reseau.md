# 272 — Invariants du réseau (phase 160, lot 5)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Aucun réseau réel, rien n'a tourné
en jeu._

## 1. Ce qui est vérifié

15 règles de plus (`tests/invariants_reseau.py`), en 6 secondes environ sur un cœur.

| Règle | Sujet |
|---|---|
| RES-1 | les 256 numéros de commande : bon traitant ; inconnu : connexion coupée |
| RES-2 | les 256 numéros de sous-commande × 18 zones : bon traitant ; inconnu ou hors zone : rien n'est écrit |
| RES-3 | découpage d'un paquet de plusieurs sous-commandes, forme longue comprise |
| RES-4 | premier paquet du serveur (17, 9B, 91, 02) : clés, réponse chiffrée, faux serveur refusé |
| RES-5 | flux chiffré de plusieurs paquets, coupé n'importe où par multiples de 4 |
| RES-6 | 34 fonctions d'envoi : numéro, taille = octets partis = multiple de 4, octets de l'original |
| RES-7 | effet et réponse des 61 commandes, paquets au hasard |
| RES-8 | envoi vers le bon client ; rejeu local une fois, sous la garde, ou pas du tout |
| RES-9 | voie UDP entre consoles : file, ordre, file pleine |
| RES-10 | copie reçue de sa propre action : ignorée |
| RES-11 | 101 fonctions nommées `6xNN` : elles envoient bien NN, taille juste, octets de l'original |
| RES-12 | trois consoles en partie, 23 actions : même monde partout après chacune |
| RES-13 | deux consoles, même suite de 180 sous-commandes, découpée autrement : même monde |
| RES-14 | un joueur arrive : il reçoit du chef le même monde |
| RES-15 | défauts de bornes d'origine : pas aggravés |

« Même monde » veut dire : objets au sol et leur ordre, numéros d'objets, états des ennemis et des objets de carte, PV et
générateur de hasard de deux ennemis, drapeaux de quête, interrupteurs, fiche et inventaire de chaque joueur.

## 2. Le montage

Le jeu construit lui-même ses objets réseau et chiffre ses paquets. Une seule fonction est fausse : `AT_apiCall`
(8C3D7474), l'entrée de la pile TCP/IP. Une routine de 120 octets note ce qui part et rend la main comme une liaison
parfaite. L'essai porte ensuite les octets d'une console à l'autre, comme un serveur : 60 à tous, 62 et 6D à un seul.
Les joueurs distants sont créés par le vrai échange 6x70.

`Banc.figer()` (nouveau) prend l'état courant comme départ des lancements suivants.

## 3. Ce que fait l'original, vu en l'exécutant

- **La table des sous-commandes est en 8C2F8E2C.** Le plan de la phase 160 disait 8C2F8EC4, l'entrée 19 (6x0A) ; corrigé.
- **Aucune table ne contient de taille.** La taille n'est que dans le paquet, et personne ne la compare à la place
  qui reste : un dernier bloc tronqué est livré quand même.
- **Une commande inconnue n'est pas ignorée : la connexion est coupée** (`abort_flag`, 8C02D368). Seules les
  *sous-commandes* inconnues sont ignorées. Un serveur ne peut donc pas ajouter une commande sans patch ; une
  sous-commande nouvelle, elle, est sans danger pour une console d'origine.
- **Le rejeu local** : 42 traitants lisent la garde 8C4732C8. 40 n'écrivent rien pour la copie de leur propre action.
  6x37 pose quand même un bit du joueur. 6x49 ne consulte la garde que si le joueur n'existe pas : il agit toujours.
- **Le joueur qui arrive ne reçoit pas les 8 derniers octets des interrupteurs** (étage 17, interrupteurs C0 à FF).
  `send_set_flags_6x6E` (8C01ACFC) compresse `t` octets, en oubliant les 8 de son en-tête. Il garde à la place ce
  qui traînait en mémoire. RES-14 exclut ces 8 octets.
- **Le butin vide n'est connu que du chef.** Quand le tirage ne donne rien, aucun paquet ne part : l'ennemi est marqué
  « déjà tiré » chez le chef seul. Les états des ennemis diffèrent alors d'une console à l'autre.
- **L'arrivée d'un joueur coûte cher au chef** : `send_enemy_states_6x6B` exécute 260 millions d'instructions pour une
  table pleine (0x88C ennemis) et presque vide. RES-14 prend une table de 0x80 ennemis.

## 4. Défauts de bornes d'origine

Ils sont nommés dans RES-15, qui vérifie seulement qu'une modification n'écrit rien de plus que l'original juste à côté
des bornes. Les corriger reste permis.

| Où | Constat |
|---|---|
| 6x02, 6x03 (8C0370F8, 8C037164) | identifiant de client non borné |
| 6x0A (8C012EFC), 6x5F (8C1953B0) | lecture avant le test ; test signé : l'indice FFFF passe et écrit juste avant la table |
| commandes 07, A0, A1, 08, 1F (64 places), 83 (16), A4 (30) | nombre d'entrées du paquet non borné |

Deux autres sont constatés sans règle : un bloc de taille 0 et de longueur 0 fait boucler le répartiteur sans fin ; une
réception dont la taille n'est pas un multiple de 4 désaccorde le chiffrement, et la connexion est coupée.

## 5. Force des règles

Mutations vues dans les fonctions citées par chaque règle (`python3 tests/temoins.py`) :

| Règle | Vues |
|---|---:|
| RES-1 | 195 / 263 |
| RES-2 | 46 / 57 |
| RES-3 | 39 / 45 |
| RES-4 | 104 / 148 |
| RES-5 | 60 / 71 |
| RES-6 | 87 / 141 |
| RES-7 | 194 / 263 |
| RES-8 | 29 / 35 |
| RES-9 | 39 / 55 |
| RES-10 | 107 / 147 |
| RES-11 | 35 / 44 |
| RES-12 | 132 / 230 |
| RES-13 | 99 / 151 |
| RES-14 | 99 / 140 |
| RES-15 | 54 / 89 |

Ce que les mutations non vues ont montré, pour celles qui ont été relues :

- RES-1 et RES-7 : la recopie de la table des commandes au premier paquet. Le vidage de départ l'a déjà faite : la
  recopie n'écrit rien de neuf.
- RES-2, 3 et 9 : les arguments d'un texte de mise au point jamais affiché.
- RES-6 : l'attente d'un envoi bloqué et les erreurs de la pile (voir Limites).
- RES-8 : la branche UDP de `send_or_dispatch_subcommand`, vue par RES-9.
- RES-12, 13 et 15 : la conversion des objets vers la version 1, sans effet sur les objets tirés, et les tests de
  bornes, que RES-12 et 13 ne franchissent pas. RES-15 ne compte que les octets écrits en trop.

Deux vraies extensions (`demo142`, `progress155`) passent les 47 invariants sans faute.

## 6. Limites

- La pile TCP/IP, le modem, la résolution de noms et les délais ne sont pas testés. L'attente de 1 200 images quand un
  envoi reste bloqué (8C010BCC) non plus.
- La même console ne tourne pas en temps réel : les tâches des ennemis et des joueurs n'avancent pas entre deux
  paquets. On compare l'effet des paquets, pas le mouvement.
- La mort d'un joueur envoyée par `player_die_and_send_6x89_6x4D` ne finit pas dans le banc (5 millions
  d'instructions, arrêt en 8C3A436A) ; seule la réception de 6x4D est vérifiée (RES-10).
- Dix fonctions d'envoi ne partent pas avec des arguments tirés au hasard. Quatre sont couvertes par RES-14 et une
  (6x27) par RES-12. Restent 6x43, 6x46, 6x97, 6x9D et l'arrêt des PNJ (6x3E).
- Les paquets propres aux boss (6x10 à 6x15, 6x19, 6x84, 6x85) ne sont vérifiés que pour leur routage.
