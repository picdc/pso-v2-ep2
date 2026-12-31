# 637 — PNJ équipiers et PNJ des quêtes : places dans l'équipe (phase 491, étude)

_2026-12-31. Étude seulement : aucun code du jeu ni du serveur n'est changé. Code d'origine (decomp), faits de newserv local
(`phase483-ou`), essais en Flycast strict. Outils d'étude hors dépôt : `../scratch/p491/pnj491.py` (inventaire), `nsscan.py`
(règle de newserv rejouée), `essai491.py` (essais). Recrutement : docs 504, 505, 508 ; PNJ équipiers : docs 290 et 437._

## 1. Réponse courte

- **Une quête pose ses PNJ dans les places 1 à 3 de l'équipe**, comme un joueur. 21 quêtes du disque (sur 53 scripts) et
  30 quêtes servies (sur 160) en créent.
- **Deux personnages ne partagent pas une place** : le second efface le premier (8C021F20 `TObjPlayer_register`, `delete old`).
  - Recrue posée sur un PNJ parlant de quête : **plantage**, vu en strict (« Magnitude of Metal », §4).
  - PNJ de quête posé sur une recrue : la recrue disparaît, son IA reste et pilote le nouveau corps : **deux IA**, sans plantage
    vu.
- **Hors ligne, aujourd'hui, aucun conflit** : le guichet ne recrute pas pendant une quête, et une quête qui commence efface les
  PNJ.
- **En ligne, aujourd'hui, conflit possible** : le guichet recrute aussi pendant une quête. newserv choisit la place et croit
  éviter celles de la quête, mais sa lecture du script se trompe sur **9 quêtes servies**, et 3 autres ne sont pas relues (§5). Exemple : q602 « Claiming a
  Stake » a son PNJ parlant en place 3 ; newserv réserve la place 1 et donne la 3 à la recrue. C'est le cas du plantage.
- **Proposition (§6)** : une table des places réservées, tirée des scripts, dans le guichet du jeu. Hors ligne et en ligne, le
  guichet choisit la place lui-même. Environ 0,5 Ko d'extension, et 0 octet côté serveur.
- **ExpShare (patch 317)** : vu en strict. Un ennemi achevé par le PNJ seul donne **80 %** de son EXP au joueur, en jeu libre comme
  en quête (§7).

## 2. Comment le jeu pose un PNJ de quête

Opcodes DC (table 8C3235C8, lue dans l'image), traitants dans `decomp/tests/mwshc/units/quest_opcodes.cpp` et `TNpcPlayer.cpp` :

| Opcode | Nom | Place | Ce qui est créé |
|---|---|---|---|
| 0x60 | `npc_crt` | **1**, fixe | 6x69 mode 0 : équipier qui suit, avec son IA (`TNpcPlayer`) |
| 0x66 | `npc_crp` | **1**, fixe | idem, posé à une position |
| 0x7B | `npc_crtpk` | **1**, fixe | 6x69 mode 3 : hostile |
| 0x7C | `npc_crppk` | registre +6 | hostile, posé |
| 0x7F | `npc_crp_id` | registre +5 | équipier, posé, place choisie par le script |
| 0x7D | `npc_crptalk` | **3**, fixe | PNJ parlant (`QNpcPlayer`, type 6), sans 6x69 ni IA |
| 0xCE | `npc_crptalk_id` | registre +6 | PNJ parlant, place choisie par le script |

- Le modèle (ASH, ELENOR…) est lu dans `NPCPLAYERCHAR.DAT` (80 octets par modèle).
- Les registres sont posés juste avant par `leti` ; parfois par `let` depuis un autre registre.
- q222 « Seat of the Heart » (et sa version servie q9222) : les places viennent de quatre registres, remplis selon la place du joueur
  (« les autres places »). Joueur en place 0 : 1, 2, 3.
- Aucune création au début du script (étiquette 0) : **toutes arrivent à un événement**, en ville ou sur un étage. Une recrue déjà
  là sera donc touchée plus tard, pas au chargement.
- Le GC a les mêmes noms d'opcodes. Nos quêtes servies sont traduites en opcodes DC : c'est le code DC qui compte.

## 3. Inventaire, quête par quête

Places pour un joueur seul (place 0). « Libres » : places qu'une recrue peut prendre sans conflit.

| Quête | Titre | Places prises | Alliés | Parlants | Hostiles | Libres | PNJ |
|---|---|---|---|---|---|---|---|
| disque QUEST01 | Magnitude of Metal | 1, 3 | 1 | 3 | — | 2 | DACCI, ELENOR |
| disque QUEST02 | Claiming a Stake | 3 | — | 3 | — | 1, 2 | RACTON |
| disque QUEST04 | Battle Training | 1, 3 | 1 | 1, 3 | — | 2 | ASH, KIREEK |
| disque QUEST05 | Journalistic Pursuit | 1 | 1 | — | — | 2, 3 | NOL |
| disque QUEST08 | Forest of Sorrow | 1 | 1 | — | — | 2, 3 | ALICIA |
| disque QUEST09 | Gran Squall | 1, 3 | 1 | 3 | — | 2 | BERNIE, RUPIKA |
| disque QUEST11 | The Lost Bride | 1, 3 | 1 | 3 | — | 2 | CICIL |
| disque QUEST12 | Waterfall Tears | 1, 2, 3 | — | 2, 3 | 1, 2 | — | ANNA, BERNIE, GEKIGASKY, KIREEK, KROE, TOBOKKE… |
| disque QUEST13 | Black Paper | 1, 2, 3 | — | 1, 2, 3 | 1 | — | ANNA, BERNIE, DORONBO, GEKIGASKY, KIREEK, KROE… |
| disque QUEST14 | Secret Delivery | 1, 2, 3 | — | 3 | 1, 2 | — | BERNIE, ELENOR, TYPE:O, TYPE:W |
| disque QUEST16 | Letter from Lionel | 1, 3 | 1 | 3 | — | 2 | DORONBO, LIONEL |
| disque QUEST17 | The Grave's Butler | 1, 2, 3 | 1 | 2, 3 | — | — | HOPKINS, MATHA, VALLETTA |
| disque QUEST18 | Knowing One's Heart | 1, 3 | 1 | 3 | — | 2 | BERNIE, ELLY |
| disque QUEST19 | The Retired Hunter | 1, 3 | 1, 3 | — | — | 2 | BERNIE, DONOPH |
| disque QUEST20 | Dr. Osto's Research | 1, 2 | 1 | 2 | 1 | 3 | GEKIGASKY, SUE, TONZLAR |
| disque QUEST21 | Unsealed Door | 1, 2, 3 | 1 | 2, 3 | — | — | BERNIE, MOME, SUE |
| disque QUEST22 | Soul of Steel | 1, 2, 3 | 1, 2, 3 | 3 | 1, 2, 3 | — | ASH, BEIRON, ELENOR, MONTAGUE, NADJA, SUE… |
| disque QUEST23 | Doc's Secret Plan | 1 | 1 | — | — | 2, 3 | ELENOR |
| disque QUEST24 | Seek my Master | 1, 2, 3 | 1, 2, 3 | 1, 2, 3 | — | — | BERNIE, SHINO, ZOKE |
| disque QUEST25 | From the Depths | 1, 2, 3 | 1, 2, 3 | 2, 3 | 1 | — | ASH, DACCI, GIZEL, KIREEK, NADJA, TAKUYA… |
| disque VR222 | Seat of the Heart | 1, 2, 3 | 1, 2, 3 | — | 2, 3 | — | ANNA, ASH, BEIRON, BERNIE, DACCI, DORONBO… |
| download/q051 | Letter from Lionel | 1, 3 | 1 | 3 | — | 2 | DORONBO, LIONEL |
| download/q052 | The Retired Hunter | 1 | 1 | — | — | 2, 3 | DONOPH |
| download/q070 | (japonais) | 1, 3 | 1 | 3 | — | 2 | ALICIA, GEKIGASKY, HOPKINS, MOME, NADJA, SHINO… |
| download/q071 | (japonais) | 1, 2, 3 | — | 1, 2, 3 | 1, 2, 3 | — | GEKIGASKY, MOME, TOBOKKE |
| download/q072 | Central Dome Fire Swirl | 1, 2, 3 | 1, 2 | 1, 2, 3 | — | — | ALICIA, ANNA, BOGARDE, HASE, LIONEL, MOME… |
| download/q078 | Soul of Steel | 1, 2, 3 | 1, 2, 3 | 3 | 1, 2, 3 | — | ASH, BEIRON, ELENOR, MONTAGUE, NADJA, SUE… |
| download/q081 | Sunset at the Secret Base | 1, 2, 3 | 1, 2, 3 | — | — | — | GEKIGASKY, NADJA, SHINO |
| events/q9073 | The Tinkerbell's Dog 2 | 1, 2, 3 | 1, 2, 3 | — | — | — | CICIL, LIONEL, RACTON |
| events/q9295 | (japonais) | 3 | — | 3 | — | 1, 2 | MARACA |
| offline-quests/q601 | Magnitude of Metal | 1, 3 | 1 | 3 | — | 2 | DACCI, ELENOR |
| offline-quests/q602 | Claiming a Stake | 3 | — | 3 | — | 1, 2 | RACTON |
| offline-quests/q604 | Battle Training | 1, 3 | 1 | 1, 3 | — | 2 | ASH, KIREEK |
| offline-quests/q605 | Journalistic Pursuit | 1 | 1 | — | — | 2, 3 | NOL |
| offline-quests/q608 | Forest of Sorrow | 1 | 1 | — | — | 2, 3 | ALICIA |
| offline-quests/q609 | Gran Squall | 1, 3 | 1 | 3 | — | 2 | BERNIE, RUPIKA |
| offline-quests/q611 | The Lost Bride | 1, 3 | 1 | 3 | — | 2 | CICIL |
| offline-quests/q612 | Waterfall Tears | 1, 2, 3 | — | 2, 3 | 1, 2 | — | ANNA, BERNIE, GEKIGASKY, KIREEK, KROE, TOBOKKE… |
| offline-quests/q613 | Black Paper | 1, 2, 3 | — | 1, 2, 3 | 1 | — | ANNA, BERNIE, DORONBO, GEKIGASKY, KIREEK, KROE… |
| offline-quests/q614 | Secret Delivery | 1, 2, 3 | — | 3 | 1, 2 | — | BERNIE, ELENOR, TYPE:O, TYPE:W |
| offline-quests/q617 | The Grave's Butler | 1, 2, 3 | 1 | 2, 3 | — | — | HOPKINS, MATHA, VALLETTA |
| offline-quests/q618 | Knowing One's Heart | 1, 3 | 1 | 3 | — | 2 | BERNIE, ELLY |
| offline-quests/q620 | Dr. Osto's Research | 1, 2 | 1 | 2 | 1 | 3 | GEKIGASKY, SUE, TONZLAR |
| offline-quests/q621 | Unsealed Door | 1, 2, 3 | 1 | 2, 3 | — | — | BERNIE, MOME, SUE |
| offline-quests/q623 | Doc's Secret Plan | 1 | 1 | — | — | 2, 3 | ELENOR |
| offline-quests/q624 | Seek my Master | 1, 2, 3 | 1, 2, 3 | 1, 2, 3 | — | — | BERNIE, SHINO, ZOKE |
| offline-quests/q625 | From the Depths | 1, 2, 3 | 1, 2, 3 | 2, 3 | 1 | — | ASH, DACCI, GIZEL, KIREEK, NADJA, TAKUYA… |
| retrieval/q137 | Rappy's Holiday | 3 | 3 | — | — | 1, 2 | SUE |
| retrieval/q9082 | Gallon's Plan | 1 | 1 | — | — | 2, 3 | ALICIA |
| vr/q9222 | Seat of the Heart | 1, 2, 3 | 1, 2, 3 | — | 2, 3 | — | ANNA, ASH, BEIRON, BERNIE, DACCI, DORONBO… |
| vr/q9230 | Blue Star Memories | 1, 2, 3 | 1, 2, 3 | — | 1 | — | ASH, GILLIAM, SUE |

Total : 23 quêtes sans aucune place libre (9 du disque, 14 servies), 28 avec une ou deux places libres.
Les quêtes du disque « QUESTnn » sont les quêtes hors ligne ; les « q6nn » servies sont les mêmes, en ligne.

## 4. Ce qui se passe en cas de conflit (essais en Flycast strict)

Image `scratch/p483/gdi5`, hors ligne. Les créations passent par les vrais traitants : 8C110984 `sub6x69_handler` (le chemin du
guichet hors ligne, de `$npc` et de `npc_crt`/`npc_crp`/`npc_crp_id`) et 8C16E0EC (`npc_crptalk_id`).

| Essai | Vu |
|---|---|
| « Magnitude of Metal » : la quête pose DACCI (parlant) en place 3 ; puis une recrue 6x69 en place 3 | **plantage** : lecture à l'adresse 8 dans `TObject_run_tasks` (8C03322C), puis saut dans le vide (exception 0xE0). Les tâches de DACCI restent après son effacement |
| Même quête : recrue en place 2, puis un PNJ parlant de quête (opcode CE) en place 2 | la recrue disparaît ; son IA reste (1 objet `TNpcPlayer`) ; le PNJ parlant ne suit pas. Aucune faute |
| Jeu libre, Forêt 1 : recrue ASH en place 1, puis un 6x69 de quête (ALICIA) en place 1 | ASH disparaît ; ALICIA a **deux IA** (2 objets `TNpcPlayer`). 1 500 images, aucune faute ni plantage |
| Même quête, sans conflit : recrue en place 2 (celle que le guichet hors ligne choisirait) | en Forêt 1, ELENOR arrive en place 1 (alliée de la quête), la recrue reste en 2. Aucune faute |

- Pourquoi deux IA : l'IA relit sa place à chaque image (8C10C8C0 → `TNpcPlayer_refresh_player`), pas un pointeur. Elle ne voit
  pas que le corps a changé.
- Pas essayé en ligne. C'est la même commande (6x69), envoyée par newserv au lieu du guichet.

## 5. Le recrutement aujourd'hui

| | Hors ligne (doc 508) | En ligne (doc 505) |
|---|---|---|
| Où | guichet, « Recruit a partner » | guichet, même menu ; ou `$npc N` au clavier |
| Pendant une quête | **non** (question d'origine) | **oui** |
| Place | la dernière libre, de 3 vers 1, choisie par le guichet | choisie par newserv : la dernière libre, sans celles « de la quête » |
| Quête qui commence | les PNJ partent (8C115A7C, 8C0E84AC) | idem ; newserv libère ses places (`cba4b098`) |

**Ce que newserv lit dans le script** (`QuestScript.cc`, `extract_npc_spawn_slots`). Il désassemble le script, sans la table des
étiquettes, et :

- prend la place 1 pour `npc_crptalk` (0x7D) et `npc_crppk` (0x7C). Sur DC : place 3, et registre +6 ;
- cherche un `leti` du registre de place dans les 30 lignes au-dessus, sans voir un `let` entre les deux. Il trouve ainsi une
  vieille valeur (q9230 : 15 au lieu de la valeur de r192) ;
- lit des données comme du code : 7 quêtes sans PNJ réservent la place 1 pour rien, et 5 donnent « indéterminé ». Dans ce cas,
  il laisse tout faire ;
- q9222 : « indéterminé », alors que la quête prend les trois places.

Résultat, premier choix de newserv pour une recrue pendant la quête :

| Quête servie | Places réelles | newserv réserve | newserv donne |
|---|---|---|---|
| q051, q601, q609, q611 | 1, 3 | 1 | **3** |
| q602 | 3 | 1 | **3** |
| q614, q621 | 1, 2, 3 | 1 (ou 1, 2) | **3** |
| q9222 | 1, 2, 3 | indéterminé | **3** |
| q9230 | 1, 2, 3 | 1 | **3** |
| q070, q071, q9295 | 3 (et plus) | non relu (pas de version anglaise) | ? |

Les 18 autres quêtes servies à PNJ sont bien lues. Total : 9 conflits sûrs, 3 non relus.

## 6. Proposition

**Règle** : pendant une quête, une recrue ne prend jamais une place que le script de la quête peut prendre. Les places sont
celles du §3, tirées des scripts. Plusieurs valeurs possibles : on les réserve toutes, par prudence.

**Table** : générée à la construction par l'outil d'inventaire (rendu propre dans `tools/dc/`).
- Clé : le numéro de quête de l'en-tête du script, celui que le jeu a chargé. Valeur : masque des places 1 à 3.
- 29 numéros ont un masque non nul. Deux numéros portent deux masques (19 : QUEST19 hors ligne et q052 en ligne ; 82 : q137 et
  q9082) : on garde l'union.
- Elle couvre le disque et les 160 quêtes servies. Une quête servie ajoutée plus tard demande de refaire la table ; à défaut,
  on garde la règle de newserv.

**Où l'appliquer : dans le jeu, au guichet** (`ext/guichet406`).
- Hors ligne : le recrutement **pendant une quête** devient possible (décision du 2026-12-23 : « on y reviendra en analysant les
  quêtes »). La place est la dernière libre hors masque.
- En ligne : le guichet choisit la même place et envoie `$npc N P` au lieu de `$npc N`. newserv accepte une place donnée, sauf
  si elle est occupée ou si sa propre lecture la croit réservée : de faux refus restent possibles (place 1 sur 7 quêtes), jamais
  un conflit.
- Aucune place : « This quest needs all partner places. » (texte à valider), puis fin. 23 quêtes sont dans ce cas.
- Hors quête : rien ne change.
- Serveur : rien n'est obligatoire. En option, un lot à part dans newserv local : corriger sa lecture (0x7D place 3, 0x7C registre
  +6, suivre `let`, sauter les données). Cela sert au `$npc` tapé au clavier.

**Coût estimé** : table d'environ 120 octets (29 × 4) et code d'environ 300 à 400 octets, soit 0,5 Ko. Marge de l'extension :
18 400 octets (image gdi5).

**Règle mémoire** (tas ≥ 65 536, 0 refus, TA < 0,9, 1 joueur + PNJ). Le total reste de quatre personnages au plus : les PNJ de
la quête plus les recrues remplissent au plus les trois places. Le pire cas ne change donc pas pour nos quêtes servies, déjà
mesurées à « 1 joueur + 3 PNJ » (`quete453 --pnj 3`). C'est nouveau pour les quêtes hors ligne du disque avec des recrues. À
mesurer à l'implémentation : QUEST05, QUEST08, QUEST23 (deux places libres) et QUEST01, QUEST04 (une place libre).

## 7. ExpShare (patch 317, `npc317_exp`)

Flycast strict, hors ligne, joueur ramené au niveau 100 pour l'essai (au niveau 200, l'EXP est plafonnée). Un monstre à 1 PV collé
à la recrue ; le joueur à 45, sans rien faire.

| Où | Monstre (EXP) | EXP du joueur à la mort | Attendu (80 %) |
|---|---|---|---|
| Jeu libre, Forêt 1, ASH | 0x1019 (5) | **+4** | 4 |
| Quête « Magnitude of Metal », Forêt 1, ASH en place 2 | 0x1018 (5) | **+4** | 4 |

Pendant l'attente, le PNJ a aussi achevé seul un autre monstre (EXP 4) : +3, soit 80 % arrondi vers le bas. Aucune faute du Flycast
strict. Pas vu : en ligne, et sur console.

## 8. À décider par l'utilisateur

1. La règle du §6 (places réservées par quête, table tirée des scripts) convient-elle ?
2. Recrutement **pendant une quête, hors ligne** : l'ouvrir avec cette règle ?
3. En ligne : le guichet choisit la place (`$npc N P`) ? Et faut-il aussi corriger la lecture de newserv (lot à part, local) ?
4. Le message quand la quête prend toutes les places.

## 9. Pas vérifié

- Le plantage en ligne (q602 + `$npc`) : même commande que l'essai hors ligne, pas rejoué.
- Les quêtes où la place dépend d'un registre calculé (q222, q9073, q9230) : le masque prend toutes les valeurs écrites, il peut
  réserver trop.
- Console.
