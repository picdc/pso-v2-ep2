# 629 — Chaînes du Gouvernement en ligne, drapeaux gardés sur le serveur et sur la VMU (phase 483)

_2026-12-29. Suite du doc [628](628-progression-quetes-en-ligne.md). Décisions de l'utilisateur : ouvrir peu à peu les chaînes du
Gouvernement ; drapeaux gardés sur le serveur **et** sur la VMU ; collisions renumérotées (changement de décision en cours de phase,
puisque les drapeaux vont aussi sur la VMU). Brouillon hors dépôt : `scratch/p483/`._

## En bref

- **Conditions** dans les JSON servis (`tools/dc/quest452.py`, `CHAIN_483`) : 25 fichiers changent, aucun script.
  - Ep2 : q9421 toujours ; q9421 + k après la fin de la précédente (`F_0213` … `F_0233`).
  - Ep1 du GC (q9180 à q9188) : la condition de leur case dans la chaîne (2-1 après 1-3, etc.), plus le `!V_V1Present` du GC.
- **VMU** : `ext/progress483`, la 155 étendue (option B). En ligne, hors défi et hors bataille, chaque drapeau posé par ce client
  va dans la fiche sauvée. Un effacement de script (`gclear`, `grev`, `glet`) part en 6x75 « efface », comme au BB : la fiche et le
  serveur l'effacent aussi, sauf sous 0x64. Coût : 576 octets d'extension (mesure §3), 4 mots branchés. Le tas ne change pas.
- **Serveur** : chargement automatique en OU, et dès le premier salon (branche locale `phase483-ou` de newserv, commits
  `d1d40b86e` et `b340c2b52`, depuis `feature/dc-v25`, jamais poussée).
- **Collisions renumérotées** dans les scripts traduits : q073 0x73 → 0x3E0 ; q222 0x87 → 0x3E2, 0xD9 → 0x3E4.
- **Deux faits corrigés du doc 628** :
  - le disque GC n'a **pas** de guichet hors ligne du Gouvernement (§1) ;
  - l'extension 155 n'était **pas** dans l'image commune (§3).

## 1. D'où viennent les conditions

Faits relus :
- **Disque GC (PAL)** : `QtOffTitleList_*.rel` n'a que les 24 quêtes de la Guilde de l'épisode 1 (quest01 à quest25, sans 22), plus
  « Download Quest ». `Quest/` n'a en plus que quest22 et quest58. Aucun fichier du Gouvernement. Le DOL ne nomme que ces quêtes.
  **Il n'y a donc pas de règles hors ligne du Gouvernement à reprendre au GC.**
- **newserv** : aucune condition par drapeau pour les quêtes GC du Gouvernement (`government-console-ep1`, `-ep2`).
  Pour le BB, les mêmes quêtes (mêmes titres, 1-1 à 4-5, 5-1 à 8-3) ont une chaîne linéaire : chacune demande la fin de la
  précédente (`government-ep1` : `F_01F5` à `F_020F` ; `government-ep2` : `F_0213` à `F_0233`).
- **Scripts** :
  - Ep2 GC : 5-2 à 8-3 posent leur fin 0x213 + 2k ; 5-1 non. Notre traducteur l'ajoute (`quest216.END_FIXES`, phase 216).
  - Ep1 du GC (q180 à q188) : **aucune fin posée** (relevé dans les .bin GC). Les versions BB (q404 à q414) et les natives DC
    (q154 à q164) de la même case posent la fin de leur case (0x1F5 + 2k), relevé avec le désassembleur de newserv.
- **Notre guichet hors ligne du Labo** (phases 217 à 219) : 5-1 toujours, puis chacune après la fin de la précédente.

Règle retenue : celle de notre guichet hors ligne et du BB, la même.

| Quêtes | Condition |
|---|---|
| q9421 | aucune |
| q9422 … q9438 | `F_0213` … `F_0233` (fin de la précédente) |
| q9180 (2-1), q9181 (2-2), q9182 (2-3) | `(!V_V1Present) && F_01F9`, `F_01FB`, `F_01FD` |
| q9183 (3-1), q9184 (3-2) | `F_0201`, `F_0203` |
| q9185 (4-1), q9186 (4-2), q9188 (4-4) | `F_0207`, `F_0209`, `F_020D` |

Une quête faite reste au menu, comme hors ligne et au BB.

**Fin ajoutée (Ep1 du GC, décision de l'utilisateur).** Le traducteur pose la fin de la case juste avant le `ret` de l'étiquette
de réussite (`quest452.END_483`, même mécanisme que `END_FIXES` pour q421) :

| Quête | q9180 | q9181 | q9182 | q9183 | q9184 | q9185 | q9186 | (q9187) | q9188 |
|---|---|---|---|---|---|---|---|---|---|
| Case | 2-1 | 2-2 | 2-3 | 3-1 | 3-2 | 4-1 | 4-2 | 4-3 | 4-4 |
| Fin posée | 0x1FB | 0x1FD | 0x1FF | 0x203 | 0x205 | 0x209 | 0x20B | 0x20D | 0x20F |

- Les mêmes numéros que le BB et que la native DC de la même case : les deux quêtes d'une case font avancer la même chaîne.
- Les cases absentes du GC (1-1 à 1-3, 2-4, 3-3, 4-5) restent aux natives DC. Par exemple, 3-1 (q9183) demande 0x201, la fin de
  2-4 (native q157).
- q9187 n'est pas servie (doc 595) ; sa fin est prête pour le jour où elle le sera.
- Re-service : seuls les 8 `q918x-dc-e.bind` changent (3 octets chacun). Les JSON ne changent pas.
- Contrôle (`drapeaux483.check_fins`, test `test_servies`) : chaque fin est posée par sa quête ; aucune autre quête servie ne la
  touche, sauf les natives DC du Gouvernement ; elle n'est pas un drapeau du jeu DC ; elle ouvre une case servie.

## 2. Collisions renumérotées

Décision de l'utilisateur : les drapeaux vont aussi sur la VMU. Sans changement, jouer q9073 ou q9222 en ligne marquerait q608 ou q618
comme faites au guichet hors ligne du DC.

- `quest216.FLAG_REMAP` : `{73: {0x73: 0x3E0}, 477: {0x87: 0x3E2, 0xD9: 0x3E4}}` (clés : numéro d'en-tête).
- Appliqué au décodage, pour les opcodes 0x13 à 0x17 (pose, effacement, inversion, affectation, lecture).
- q222 est aussi dans l'image (hors ligne) : même traduction, donc mêmes numéros. q073 n'y est pas.
- Numéros libres partout :
  - jeu DC et extensions (`drapeaux483.GAME`) ;
  - les 160 quêtes DC du serveur d'essai, relues par `tools/dc/drapeaux483.py`. Le contrôle exige aussi que les anciens numéros ne
    restent pas dans ces deux quêtes.

## 3. Drapeaux sur la VMU (ext/progress483)

**Fait corrigé.** L'image commune ne contenait pas la 155. Le mot 8C2F91F0 de l'image de 9eb4899 vaut toujours 8C1A75E4 : aucun
branchement 0x75 dans le paquet. La 155 et la 156 existaient comme essais et comme patch newserv seulement.

Extension neuve `ext/progress483`, liée dans l'image par `tools/dc/image260.py` (`progress483.configure`). La 155 et la 156 ne
changent pas.

| Branchement | Mot | Avant | Rôle |
|---|---|---|---|
| sous-commande 0x75 | 8C2F91F0 | 8C1A75E4 `sub6x75_handler` | après le gestionnaire : pose de ce client, en ligne, hors défi et bataille → bit dans `char_file_part2 + 0x44` (difficulté de la partie) ; équivalent hors ligne des boss comme la 155 |
| pool de `gclear` | 8C16CF2C | 8C177CB0 `quest_flag_clear` | en ligne, hors défi et bataille, drapeau ≥ 0x64 : 6x75 « efface » (8C1A7614, action 1) ; sinon l'effacement d'origine |
| pool de `grev` | 8C16CF5C | idem | idem |
| pool de `glet` | 8C16CF94 | idem | idem |

- Le DC n'envoie rien quand un script efface un drapeau (newserv, `QuestScript.cc`). D'où les trois mots de pool, relus avec la
  fonction qui les lit (`progress483.py --faits`). 8C177CB0 a trois autres appelants, hors scripts, non branchés.
- **Pourquoi envoyer l'effacement.** Premier essai : effacement dans la fiche seulement, sans envoi. Le serveur ne voyait pas
  l'effacement ; sa sauvegarde gardait les drapeaux de série de 5-1 (0x191 à 0x196), et le chargement en OU les reposait à la
  connexion suivante (« 6 quest flags added », essai du §5). Avec la 6x75 « efface » :
  - le jeu la rejoue chez lui (`send_subcommand`) : `sub6x75_handler` efface en mémoire, puis notre gestionnaire efface la fiche ;
  - newserv efface sa fiche (`on_set_quest_flag` traite l'action 1 pour toutes les versions) et la renvoie aux autres consoles ;
  - les autres consoles l'effacent en mémoire, comme le fait de toute façon leur propre script. C'est le comportement du BB.
- **Sous 0x64, jamais d'effacement dans la fiche.** Les quêtes du Labo effacent au départ la progression Ep2 (0x4B, 0x4C…), que
  garde `ext/zone216` hors ligne. q152 efface 0x2A et 0x2C. En ligne, le jeu recharge ces drapeaux de la fiche au retour au salon :
  rien n'est perdu.
- Les poses sous 0x64 restent recopiées : c'est la progression (zones, boss).
- Coût : 576 octets (la 155 : 512). L'extension finit à 8CFFB3A0, sous la limite 8CFFFC00. La base est fixe : le tas ne change pas.
- Essai `qemu-sh4` : 17 cas (`ext/progress483/selftest.cpp`), plus 5 mutations dans `tests/test_quest483.py`.

## 4. Serveur : chargement automatique en OU

Branche locale `phase483-ou` (depuis `feature/dc-v25` = 2cf5e3355), commits `d1d40b86e` et `b340c2b52`, un fichier
(`ReceiveCommands.cc`). Jamais poussée. Elle touche aussi GC et Xbox, qui ont le même chargement.

- Avant : chaque bit prenait la valeur de la dernière sauvegarde. Ce qui avait été gagné hors ligne était effacé.
- Après :
  - on pose les bits de la sauvegarde qui manquent au client, on n'efface rien ;
  - la fiche du client fusionnée devient celle du serveur, **toujours**, même sans sauvegarde ou sans rien à envoyer. Avant, le
    serveur ne voyait pas les drapeaux gagnés hors ligne : sa fiche partait vide.
- **Dès le premier salon** (`b340c2b52`). Sur DC, le premier salon après la connexion vient du menu principal, pas de la
  commande 84. Le chargement n'avait donc lieu qu'à la sortie de la première partie : dans la première partie de chaque session,
  le serveur jugeait les conditions sur une fiche vide. Il part maintenant aussi du menu principal (`GO_TO_LOBBY`).
- Journal : « N quest flags added from … », « client already has every quest flag of backup … », « no backup found …; quest flags
  taken from the client ».

## 5. Essais

Image `scratch/p483/gdi5` (cette branche, master 5a19366 intégré ; avant : `gdi4`, master c23adfb), serveur `scratch/p483/ns` (newserv `phase483-ou`, quêtes servies de cette image).
Banc : `tests/jeu/chaine483.py`, compte normal (sans `DISABLE_QUEST_REQUIREMENTS`). Les autres bancs gardent ce drapeau.

**Essai final (2026-12-30), Flycast strict (phase 484, défaut des bancs)** : image `scratch/p483/gdi5` (master 5a19366 intégré,
avec la 484), quêtes re-servies de cette image, étapes 1 à 6 : **toutes RÉUSSI**, **aucune faute** du Flycast strict
(`chaine483.json` : `fautes` vide), en 72 minutes. Mêmes résultats que ci-dessous : « Auto-load: 1 quest flags added » à la
reconnexion ; à deux, seule q9421 reste ; q9073 laisse 0x3E0 et pas 0x73 ; chaîne Ep1 [151, 154, 9180] → [151, 155, 9180,
9181] → [151, 156, 9180, 9181, 9182]. Modèles de l'image : 75 854 matériaux, 0 mal aligné (`tools/convert/alignement.py`).

Résultats précédents (2026-12-29, Flycast habituel) :
- **Étape 1, chaîne en ligne** : RÉUSSI. Menus [9421] → [9421, 9422] → [9421…9423] → [9421…9424]. Fins 0x213, 0x215,
  0x217 dans la fiche. Rejouer q421 efface 0x191 à 0x197 (« Clearing quest flag » vu du serveur) ; 0x4B reste.
- **Étape 2, reconnexion** : RÉUSSI. Fiche changée comme hors ligne (0x217 retiré, 0x219 posé). Au premier salon :
  « Auto-load: 1 quest flags added » ; fiche finale 0x213, 0x215, 0x217, 0x219 ; q9424 et q9425 visibles.
  Premier essai, sans envoi de l'effacement : « 6 quest flags added » (0x191 à 0x196 reposés). D'où le §2.
- **Étape 3, hors ligne** : RÉUSSI. Les quatre fins sont lues, aucun drapeau de série.
- **Étape 4, deux consoles** : RÉUSSI. A seul voit q9421 à q9425 ; B (neuve) rejoint : seule q9421 reste.
- **Étape 5, q073** : RÉUSSI. Le serveur voit « Setting quest flag Hard:03E0 » ; la fiche sauvée a 0x3E0, pas 0x73.
  Une quête de l'épisode 1 finit en ville : la carte n'est écrite qu'au retour au salon ; le banc lit donc la fiche sauvée
  en mémoire.
- **Étape 6, chaîne Ep1 du GC** : RÉUSSI. Compte neuf, 0x1F9 (fin de 1-3) posé à la connexion. Menus : [151, 154, 9180] →
  [151, 155, 9180, 9181] → [151, 156, 9180, 9181, 9182]. Le serveur voit 0x1FB puis 0x1FD ; les natives DC avancent avec la même
  chaîne (2-1 → 2-2 → 2-3). La quête finit en ville : le banc revient au salon par « $exit » de newserv.
- Journal du serveur : aucune erreur sur les trois parties.
- **Mémoire et TA** (q9222, 1 joueur + 3 PNJ, `quete453 --pnj 3 --ta`) : tas au pire 252 160 octets, plus grand bloc
  201 568, aucun refus (règle : 65 536). TA au plus 0,229. Le banc a tourné en rond au boss (étage 17) ; il a été arrêté là,
  après les mesures de tous les étages. L'extension est hors du tas (base 8CF80000, fin 8CFFB3C0 < 8CFFFC00) et la
  renumérotation garde la taille des scripts.

## 6. Suite

- `tests/test_quest483.py` : conditions, manifeste, faits de l'image, essai et mutations, renumérotation, numéros libres (serveur
  d'essai).
- `tests/test_jeu_chaine483.py` : le banc de la chaîne dans la suite lente.

Décisions de l'utilisateur après l'essai :
- fin ajoutée aux scripts des q9180 à q9188 (§1) ;
- newserv `phase483-ou` accepté tel quel pour l'image Docker publique ; les sources du fork restent non poussées.
