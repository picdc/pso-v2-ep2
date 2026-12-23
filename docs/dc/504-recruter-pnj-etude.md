# 504 — Étude : recruter un PNJ au guichet de la guilde (phase 404)

_2026-12-23. Étude seulement : rien n'est codé ni essayé en jeu. Code du jeu (decomp), faits de newserv local (`d58515f9`).
Comportement des PNJ : `decomp/docs/arch/38-pnj-equipiers.md` ; nos patchs : docs 290 et 437._

## 1. Réponse courte

- **Faisable, en ligne par le texte `$npc`** : le guichet envoie le même texte que le joueur au clavier. Même résultat qu'aujourd'hui.
- **Niveau du joueur : faisable**, calculé par notre disque. Ni `$npc` ni 6x69 ne portent un niveau, et ce n'est pas nécessaire.
- **Deux obstacles** : les PNJ disparaissent quand une quête commence (§4), et le serveur garde leurs places occupées (§3).
  Le second demande un petit correctif de newserv.
- `$npc` est réservé aux parties à **un seul humain**. À plusieurs humains, le serveur refuse (§3).

## 2. Ce que fait `$npc`

| Point | Fait |
|---|---|
| Conditions | en partie, un seul humain, ni bataille ni défi |
| Place | la dernière libre, de 3 vers 0 ; évite celles que la quête en cours utilise ; on peut la donner : `$npc 10 2` |
| Effet | le serveur envoie 6x69 mode 0 (équipier) **à ce seul client** : meneur, place, modèle |
| Mémoire | `npc_types` : le modèle de chaque place, dans la partie |
| Réussite | aucun texte : un message juste après 6x69 crée un double du PNJ |
| Plusieurs PNJ | 500 ms entre deux, sinon des PNJ « fantômes » apparaissent (commentaire de `$npcs`) |

Côté jeu, 8C110984 `sub6x69_handler` crée le joueur (type 3) et son IA chez le meneur. Chez un autre client, il crée un joueur distant.

**6x69 envoyé par un client** : le serveur l'accepte en partie, sauf si la place est à un vrai joueur, et le relaie aux autres.
Il ne met pas `npc_types` à jour.

## 3. Les deux voies

| | (a) texte `$npc N` | (b) le client crée et diffuse 6x69 |
|---|---|---|
| Autres humains | impossible : refus « NPCs only work in single-player games » | ils voient le PNJ, à leur niveau de modèle |
| Un humain rejoint ensuite | il ne voit pas le PNJ (voir plus bas) | pareil |
| Serveur | le nôtre, commandes de texte permises | tout serveur qui relaie 6x69 |
| Serveur sans `$npc` | le texte part comme une phrase ordinaire | fonctionne |
| Centre médical, `$restock`, quêtes | le serveur connaît le PNJ | il l'ignore, sauf correctif |
| Disque d'origine | `$npc` au clavier, comme avant | recevrait le PNJ des autres |

**Conseil : (a)**, comme demandé. Le jeu a déjà la fonction : 8C02E95C `TProtocol_send_chat`.

**Quand un humain rejoint** : chaque client n'envoie que son propre personnage (8C01B1AC). Le PNJ reste donc invisible pour lui.
S'il prend la place d'un PNJ, ce PNJ est effacé chez le meneur (8C019F50). C'est ainsi aujourd'hui avec `$npc` ; lu, pas essayé.

**Défaut trouvé dans le serveur** : `npc_types` n'est jamais remis à zéro dans une partie. Quand une quête commence, les PNJ ont disparu
du jeu, mais leurs places restent prises : `$npc` peut répondre « No free NPC slots ». À corriger dans newserv local : vider la liste au
début d'une quête, et quand un humain prend la place. En fin de quête, l'équipe quitte la partie (8C115DB8) : rien à faire.
Ce défaut existe déjà, avec ou sans guichet. _(Corrigé le 2026-12-23 : la première version disait « début et fin de quête ».)_

## 4. Au guichet

Séquences : 8C2088F8 en ligne (chef de l'équipe), 8C2091D0 (les autres), 8C159600 hors ligne. Le Labo passe par les mêmes.

| Façon | Pour | Contre |
|---|---|---|
| 1. Ligne à la fin de la liste des quêtes | exactement la demande | en ligne, la liste vient du serveur et se lit par rang ; il faut détourner l'affichage et le choix, deux fois |
| 2. Petit menu avant : « Quests » / « Recruit a partner » | un seul mot à changer par séquence ; même code partout | un appui de plus pour chaque quête |

**Conseil : 2.** Mots à changer : 8C208AC0 en ligne, 8C1597A4 hors ligne.

- Liste : une ligne par PNJ, et une fenêtre de description à côté, comme pour les quêtes.
- Équipe pleine, quatre places prises : un message, puis fin.
- Trois PNJ : on revient au guichet pour chacun. L'écart de 500 ms est alors respecté.

**En quête** : au début et à la fin d'une quête, le jeu détruit les PNJ (8C115A7C, 8C0E84AC). Un PNJ recruté avant une quête est donc perdu.
Pendant une quête, le guichet demande seulement si on veut l'annuler. Il faut choisir :

- **A (conseil)** : pendant une quête, le petit menu propose aussi « Recruit a partner ». En ligne, le serveur évite les places de la quête.
- B : recréer les PNJ après le chargement de la quête. Plus risqué : beaucoup de quêtes créent leurs propres PNJ.

**Renvoyer un PNJ** : rien n'existe dans `$npc`, ni dans 6x69. 6x1C, cité par newserv, ne fait que couper le mode PK au DC. Il faudrait
détruire le PNJ chez le client, comme le fait 8C111630, et prévenir le serveur (`$npc off N`, à créer). Lot à part.

## 5. Niveau du joueur

**Aujourd'hui** : 8C10C04C `npc_prepare_template` calcule base + 0, 25, 50 ou 150 selon la difficulté, plafond 198 (199 affiché).
Puis 8C028430 → 8C027B60 `char_file_set_level` écrit toutes les stats pour la classe et le niveau, avec la table des joueurs.
**Les stats suivent donc le niveau**, sans autre travail.

**Le changement** : le mot 8C110B74, l'appel de `npc_prepare_template` dans le seul traitant 6x69. On y remplace le niveau par
celui du meneur. Les PNJ parlants des quêtes (types CD, CE) passent par d'autres mots : pas touchés.

| Question | Réponse |
|---|---|
| Chaque client calcule-t-il ? | oui, chacun pour lui, depuis le modèle et la difficulté |
| Même niveau chez les autres ? | voie (a) : un seul humain, donc sans objet. Voie (b) : deux V2.5 trouveraient le niveau du même meneur ; un disque d'origine verrait celui du modèle |
| Envoyer le niveau par 6x30 ? | **non, dangereux** : newserv écrit ces stats dans la fiche de **l'expéditeur**, sans regarder l'identifiant |
| Équipement | pas de contrôle de niveau à la création (8C023E44) : aucune arme refusée |
| Techniques | leur niveau vient du modèle, pas du personnage. Seule la puissance (MST) suit |
| Le joueur monte de niveau | le PNJ garde le sien ; on peut le remettre à niveau à l'arrivée en ville, avec la recharge du doc 290 |
| PNJ créés par une quête (`npc_crt`) | même traitant : à laisser au niveau du modèle, avec une marque posée par le guichet |

**L'équipement** : seule la difficulté le change, et peu. De Hard à Ultimate, les PNJ proposés gardent la même arme. Un PNJ au niveau 200
sera donc fort en stats, mais faible en arme. **Conseil : le laisser d'abord**, puis juger en jeu.

**Option** : « niveau du joueur » (défaut) ou « niveau du modèle ». Le bloc des règles est plein (règle 31, phase 403) : une option de
construction de l'image, comme `--pnj`, suffit. Un `$npc` tapé au clavier garderait le niveau du modèle.

## 6. Liste proposée

Un PNJ par classe, neuf lignes. Niveau du modèle en Normal ; il s'affichera seulement si l'option « modèle » est choisie.

| N° | Nom | Classe | Niveau | Arme, Normal → Hard et plus | Techniques d'attaque |
|---:|---|---|---:|---|---|
| 10 | ASH | HUmar | 19 | Saber → Brand | aucune |
| 11 | SUE | HUnewearl | 18 | Nei's Claw | Zonde, niv. 5 |
| 12 | KIREEK | HUcast | 36 | Soul Eater | aucune |
| 13 | BERNIE | RAmar | 16 | Flame Visit | Foie, niv. 1 |
| 14 | GILLIAM | RAcast | 35 | Inferno Bazooka | aucune |
| 37 | ELENOR | RAcaseal | 27 | Cannon → Launcher | aucune |
| 16 | ALICIA | FOmarl | 10 | Stick → Mace | Barta, niv. 3 |
| 17 | MONTAGUE | FOnewm | 43 | C-Bringer's Rifle | Zonde, niv. 12 |
| 42 | KAREN | FOnewearl | 30 | Mace | Foie, niv. 10 |

- Un PNJ sans technique ne soigne personne. Les autres soignent le meneur hors combat, à 10 % de ses PV ou moins.
- ELLY (4) est aussi possible : FOnewearl, Lockgun puis Railgun, **sans aucune technique**.
- Le jeu lira ces données lui-même, dans ses tables. Rien n'est recopié, sauf les neuf numéros.

## 7. Hors ligne

Plus simple : le guichet appelle 8C110984 avec un paquet local. Déjà fait dans nos essais (doc 437). Le PNJ suit aux étages, revient en
ville avec le joueur, et reçoit la recharge et les atomiseurs des docs 290 et 437. Il n'est pas sauvegardé. Même disparition en quête.
Les places de la quête sont à éviter par notre code : le serveur n'est pas là pour lire le script.

## 8. Coût

| Quoi | Estimation |
|---|---|
| Extension | 3 à 5 Ko (estimé sur nos menus de tailles proches) ; marge 38 016 octets |
| Tas | comme un joueur de plus. Pire cas mesuré à quatre : 87 840 octets libres pendant le chargement (doc 476) |
| TA | trois PNJ comptent comme trois joueurs : Jungle Nord, déjà 0,98 à 1,00 à quatre (doc 500). Rien de neuf, mais on y sera plus souvent |

## 9. Lots proposés

| Lot | Contenu |
|---|---|
| 1 | newserv local : vider `npc_types` au début d'une quête, et quand un humain prend la place. Corrige aussi `$npc` au clavier |
| 2 | Menu au guichet en ligne, hors quête : liste, description, équipe pleine, envoi de `$npc` |
| 3 | Niveau du joueur, et son option |
| 4 | Le même menu pendant une quête |
| 5 | Hors ligne |
| 6 | Plus tard : renvoyer un PNJ, remise à niveau en ville, plus de modèles |

## 10. À décider par l'utilisateur

1. Petit menu avant la liste (conseil), ou ligne dans la liste des quêtes ?
2. Recrutement aussi pendant une quête (conseil : oui) ?
3. La liste du §6 convient-elle ?
4. À plusieurs humains : garder le refus du serveur (conseil, « comme aujourd'hui ») ?
5. Accord pour le correctif de newserv local (lot 1), jamais poussé ?

## 11. Pas vérifié

- Rien n'est essayé : l'envoi de `$npc` par le jeu, le niveau du joueur, un humain qui rejoint une équipe avec PNJ.
- L'effet d'un PNJ recruté sur les quêtes qui créent les leurs.
- La force réelle d'un PNJ de niveau 200 avec une arme de base.
- Le coût d'extension est une estimation.

## 12. Décisions de l'utilisateur (2026-12-23)

Petit menu d'abord ; recrutement aussi en quête ; liste du §6 telle quelle ; refus du serveur gardé à plusieurs humains (à étudier
après) ; niveau du joueur par défaut, option pour celui du modèle. Suite : [doc 505](505-guichet-pnj.md).
