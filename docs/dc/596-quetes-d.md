# 596 — Les 22 quêtes D (phase 456)

_2026-12-27. Lot 5 du doc [590](590-quetes-gc-en-ligne-etude.md). Outils : `quest216.py`, `quest417.py`, `quest450.py`, `quest452.py`.
Banc : `quete453.py`. Tests : `test_quest456.py`. **Aucun changement du jeu ni du serveur** (0 octet d'extension) : seulement les outils._

## 1. Résultat

| | Quêtes |
|---|---|
| Traduites et servies (9) | q073, q082, q125, q141, q147, q220, q237 (épisode 1) ; q219, q295 (épisode 2) |
| Banc à un joueur, réussies (7) | q073, q082, q125, q147, q237, q219 (boutique, sans fin), q295 |
| Banc à deux, réussies | aucune (§6) |
| Bloquées par les PNJ du Labo (coût au coordinateur, §4) | q000, q210, q233, q234, q501, q502, q504 |
| Bloquées par une carte absente de l'image | q497, q498, q499, q500 (Fonds marins bas, carte `_02`) : **servies depuis la phase 381, doc [608](608-seabed-bas-02.md)** |
| Bloquées par un objet absent de la table de la zone 0x12 | q087 (0x152 TContainerAncient01) |
| Laissée | q999 « The Construct » : quête d'amateur (chargeur d'objets) ; 6 classes d'objets de l'étage 0xF absentes du DC |

Rien de ce qui était déjà traduit ne change : les 140 quêtes GC de newserv, traduites avant et après (outil de comparaison hors dépôt),
donnent le même script DC, sauf celles qui étaient refusées. Seule q124 servie change : les registres d'objet que le script laisse
non posés valent 0 (6 `leti`, règle de la phase 320), car quest452 configure maintenant les objets GC → DC (§3).

## 2. Règles ajoutées au traducteur (`quest216.py`)

- **Zones de l'épisode 1** : `GC_AREAS` rend (zone, variante) 0..0x11 × 0..7 tels quels (cartes identiques au GC et au DC, doc 590 §3).
- **Clé par fichier** : q210 et q219 portent le numéro 459 de q204 ; les retouches de q204 s'y appliquaient. `gc_quest(raw, nom)` donne
  la clé `q210` ou `q219` (`FILE_KEYS`) ; les tables se lisent par `q.key`. q219 est une autre « Gallon's Shop » : mêmes retouches
  (quest417), « Wrap an item » dans trois menus ; servie en anglais seulement (la retouche cherche ce texte). q210 : traduction générale.
- **Opcodes communs** : E7 `get_leader_id`, E8 `set_eventflag2`, EC `update_switch_flag`, F855/F856 `set_ult_map`/`unset_ult_map`,
  F873 `dark_falz_is_dead`. E8 : le DC lit la valeur dans un registre (8C16FDB4) ; `arg_pushr r` → `E8 drapeau, r`.
  F8EF (rien au GC) retiré.
- **Interrupteur connu à l'exécution** (q082, q497 à q499, q504, q220) : F82B / F82C dont un argument empilé est un registre posé par
  l'appelant → `update_switch_flag` (EC) sur trois registres libres (interrupteur, étage, 1 ou 0). Même sous-commande 6x05 au DC
  (8C170034, 8C17069C, 8C1706E0). Les registres « relevés » (REG_HINTS, q429) gardent l'ancienne traduction.
- **Autre opcode d'un octet à registre connu à l'exécution** (q125 : `disable_movement1 r250`) → F8D8 / F8D9 (call1, call2 de
  l'extension quest323, déjà dans l'image).
- **Étiquette vide visée** (q237) : saut, appel, fil, switch → un `ret` ajouté en fin de script, que l'étiquette vise. Au DC, un saut y
  mettrait le compteur à 0xFFFFFFFF et `TQuestThread_create_stage` (8C173A88) boucle sans fin. q237 : sauts sur r253 (posé après
  `p_return_guild` seulement), un fil, trois blocs de comptage.
- **Donnée orpheline** (q234) : dernier bloc du script, en forme de flottants de taille courante, sous une étiquette qu'aucun argument ne nomme (W, liste, valeur empilée ou
  posée) : recopiée telle quelle (18 octets de flottants).

## 3. Service (`quest452.py`) et banc

- `LOT5` : les 9 quêtes. Épisode 1 : script traduit par langue, `.dat` du GC (comme q124). Épisode 2 (`SOURCE_GC2`) : chaîne de
  l'image (`quest450.Ep2.build` : script, puis `.dat` par zone217 et quest320), avec `--gc-files`, `--map`, `--work`.
- `SERVED_DIRS` : q082 servie dans « Retrieval » (« Download » n'est pas au menu en ligne).
- Relecture : en épisode 1, un étage du `.dat` sans désignation prend la zone par défaut ; plus d'erreur.
- Banc : épisode 1 et compte sans conditions lus dans le JSON servi (`V25Episode`, `AvailableIf`) ; q219 dans `SANS_FIN` (boutique).

## 4. PNJ du Labo : coût (rien d'écrit)

Essai hors dépôt (`scratch/p456/pnj_essai.py`) : une entrée de table (type GC, salle) → type DC par PNJ, comme Paganini (quest416).
**Aucun changement du programme.**

| PNJ GC | Remplaçant essayé | Quêtes | Chaîne après |
|---|---|---|---|
| 0x25 salle 30 | 0x25 (TObjNpcARM00, déjà au DC) | q000 | passe |
| 0x19 salle 70 | 0x19 (soldat) | q210 | passe |
| 0xF6 salle 42 | 0x19 (soldat) | q501, q502 | q502 passe ; q501 : téléporteur de boss à l'étage 1 (Temple, variante 23), sans arène d'arrivée |
| 0xF7 (Nol) salle 42 | 0x01 (comme quest323) | q233, q234 | objets 0x12 et 0x211 (q233, étage 6), 0x12 et 0x83 (q234, étage 5) |
| 0xF8 (Elly) salle 10 | 0x07 (comme zone216) | q504 | puis PNJ 0x26 salle 30 |

Donc avec les seules tables : +3 quêtes (q000, q210, q502). Les autres demandent des règles d'objets (chaîne de Lieux) ou un PNJ de plus.

## 5. Ce qui reste

- _Fait en phase 381 (doc 608) ; l'objet 0x12 est gardé depuis, il manquait aussi à q233 et q234._
- **q497 à q500** : Fonds marins bas en variante 2 (`map_seabed02_02`, présente au GC). Il faut une variante de plus dans l'image, comme
  la phase 339 pour `map_seabed01_02` (variante 28). Travail de Lieux (carte, lumières, décors).
- **q087** : objet 0x152 (TContainerAncient01) au Littoral ; absent de la table de création de la zone 0x12. Plus 2 capsules. Fait (doc 612).
- **Les dix opcodes absents du DC** (phase 446, Objets) : q087 et q295 (F8EF, retiré ici), q127, q203, q229, q232 (calcul), q235 (F8CB),
  q236, q488 (F91F), q202 et q203 (F93D), q207 (F92B), q211 (F8EE), q230 (4C) : fait, doc 612, sauf q127, q202 et q207 ; q240, q086 et q202 bloquées (doc 590).
- Hors du lot : les nouvelles règles rendent traduisibles d'autres quêtes de l'épisode 1 (q059, q060, q061, q101 à q111, q119, q144 à
  q146 ; q104, q153, q165, q184, q186, q238 à une classe près). Huit (q151, q152, q180 à q183, q185, q188) s'arrêtent sur
  `get_player_room` d'un joueur dans un registre.

## 6. Banc

Image 377, serveur d'essai `scratch/p456/ns` (newserv `phase454-episode`), cœurs 12 à 15.

| Quête | 1 joueur | Creux du tas | 2 joueurs |
|---|---|---|---|
| q073 « The Tinkerbell's Dog 2 » | réussie, récompense | 266 848 | non joué (`V_NumPlayers == 1`) |
| q082 « Gallon's Plan » | réussie, récompense | 1 301 600 | non joué |
| q125 « White Day » | réussie | 329 824 | non joué |
| q147 « MA4 -1R- » | réussie, récompense, 9 étages | 356 736 | non joué |
| q237 « MAXIMUM ATTACK 1 Ver2 » | réussie, récompense | 276 352 | non joué |
| q141 « Labyrinthine Trial » | ratée : le script veut deux joueurs ou plus (« cannot enter this simulation by yourself », `qexit`) | 607 840 | ratée : B ne rejoint pas (ci-dessous) |
| q220 « The Principal's Gift » | ratée : le script veut deux joueurs exactement (« only handle two hunters », `qexit`) | — | non joué (même cause que q141) |
| q295 (événement japonais) | réussie | 1 285 344 | ratée : pas de fin au guichet, les deux restent en quête |
| q219 « Gallon's Shop » | réussie (boutique, fin sans objet, comme q204) | 969 760 | ratée : A sort de la quête au guichet et le drapeau 0x213 est posé (6x75) |
| q124 (servie, retouchée §1) | réussie | 2 026 752 | — |

Partout : 0 refus de syMalloc, creux ≥ 266 848, plus grand bloc ≥ 266 848, 0 « Ignored error ».

**Partie de l'épisode 1 à deux : B ne peut pas rejoindre.** À l'arrivée de B, le serveur refuse la synchronisation de A
(« the map has more enemies than the client has (0x6BA) ») et coupe A ; la partie est détruite. Cela arrive avant toute quête : c'est le
jeu libre de l'épisode 1 en V2.5 sur le newserv d'essai. Cause non cherchée (hors du lot). q141 et q220 en dépendent.

**q219 à deux, drapeau 0x213** : 0x213 est le drapeau de fin de 5-1. Ni le script GC ni le script servi ne le nomment. À un joueur il
n'est pas posé. Cause non cherchée : à voir avant de servir q219 à plusieurs.
