# 607 — Finir une quête depuis le script : chiffrage (phase 459)

_2026-12-28. Étude seule, demandée par l'utilisateur après le doc [606](606-quetes-a-deux.md) §4 (q141). **Rien n'est posé** :
ni le jeu, ni newserv, ni les outils._

## 1. Le besoin

Au GC, `qexit` (F8C6) fait un fondu au noir, puis la sortie. C'est le même effet qu'une commande 6x73 (fait de newserv).
`quest216.py` le traduit en `77 p_return_guild`. Au DC, c'est `local_player_return_to_city` (appelé par 8C16F188) : un retour à
l'étage 0, sans quitter la quête. Hors ligne, dans les quêtes du Labo de l'image, ce retour suffit. En ligne, non :
dans q141 à deux, la quête continue après « Great job » (doc 606).

## 2. Ce que le jeu DC a déjà

- **8C2087E0 `sub6x73_handler`** : il crée un `TScreenFadeOut` (0x2C octets, tas des objets) avec le rappel
  `request_quest_start_no_dat_8C2091B4`. Ce rappel fait `is_in_quest = 0`, `dat_source_type = 0`, puis
  `request_quest_start` : la ville est rechargée sans quête. Il n'utilise pas sa commande.
- C'est exactement la sortie du guichet en ligne. `THunterGuildSeqOnline_Server_finish` et `…_Client_finish` font le même
  fondu et le même rappel quand `exit_action == 1`, après le rapport (r255 = 1), l'échec (r253) ou « quitter ? » → oui.
- **F85C `qexit2`** existe en Ver.2 (8C170D54). Il ouvre le guichet du joueur local (`hunter_guild_seq_create`), sans
  terminer la quête.
- Décodeur sans argument : 8C16C6F0 (celui de `77`, entrée 8C333980 de la table en ROM).

## 3. Deux voies

| | A. `qexit` → F85C (`qexit2`) | B. opcode neuf → `sub6x73_handler` |
|---|---|---|
| Jeu | rien | 2 mots dans la table des opcodes F8 (entrée libre, F8EA à vérifier) : décodeur 8C16C6F0, gestionnaire 8C2087E0. **0 octet d'extension** |
| Si on passe par une fonction de l'extension | — | environ 16 à 24 octets (appel, plus un mot de constante) ; reste 24 864 |
| Outil | `quest216` : F8C6 → F85C pour les quêtes servies (`quest452`), 77 gardé pour l'image | idem, avec le nouvel opcode |
| Effet en ligne | dialogue du guichet. Si r255 = 1 : message 0xB, fil de `set_qt_success`, « Please come again », fondu, fin. Si r255 = 0 : « quitter ? » oui ou non. Le joueur doit appuyer. | fondu, puis fin de quête, sans dialogue, comme au GC |
| Effet hors ligne | guichet hors ligne (`THunterGuildSeqOffline`) | même fin. Le rappel hors ligne 8C159CA0 a le même corps. |
| Risque | refus de départ (« un seul joueur », « pas le meneur ») : le joueur peut dire non et rester | aucun dialogue à fermer ; fondu ajouté pendant un message (à essayer) |

newserv : rien à changer. La fin reste locale à la console qui lit le script, comme au GC. Le serveur ne reçoit rien de
plus que lors d'une sortie au guichet : la partie reste marquée avec sa quête, comme aujourd'hui.

**Recommandation : B**, sans code dans l'extension (deux mots de table). Ensuite, essayer q141 à deux et une sortie
« refusée » (q220 seul). Si l'entrée F8EA n'est pas libre, prendre une autre entrée vide de la table.

## 4. Quêtes qui en profitent

`qexit` dans les scripts GC (désassemblage de newserv) :

| Quête | `qexit` | Cas |
|---|---|---|
| q141 | 4 | refus à un joueur ; « OK, you will be teleported » ; « Great job » (fin) |
| q210 | 7 | refus (pas le meneur) ; fins (japonais) |
| q216 | 4 | « We will send you to the lobby » |
| q220 | 3 | refus si ce n'est pas deux joueurs |
| q219 | 2 | « let's go back to the lobby » |
| q222 | 2 | fin après fondu |
| q239 | 2 | « I will send you to the Lobby » |
| q295 | 2 | refus à deux ; fin (servie seule) |
| q494 | 3 | « We will send you to the lobby » (aussi dans l'image, hors ligne) |
| q438 | 1 | « To be continued… », fin de 8-3 |
| q124, q125, q201 | 1 chacune | étiquette de mise au point (5000 ou 2000), non appelée en jeu normal |
| q504, q999 (non servies) | 1 chacune | à voir avec leur portage |

Total : 13 quêtes servies, dont 9 où `qexit` est la vraie fin ou un refus.

## 5. q141 : essai par le côté (guichetière)

Banc : `scratch/p459/q141cote.py`, à deux, r255 posé par le script. Le joueur A est posé à 26 et 40 à gauche et à droite de
la guichetière, et à 20 derrière elle. Il est tourné vers elle, puis appuie six fois sur A.

- Positions prises : (161, 324), (197, 360), (165, 356), (151, 314), (207, 370). Elle est en (179, 342).
- Sur la photo de gauche, le joueur est dans le comptoir, tout près d'elle. Derrière, il touche le mur.
- Phase du PNJ toujours 1, jamais 3 : `TObjNpcBase_on_player_action` n'est jamais appelé.

La distance n'est donc pas en cause. Le bouton A ne vise pas ce PNJ, alors que la parole forcée marche (doc 606).
Pistes à vérifier : la palette d'action du joueur, ou la sphère de collision de ce PNJ. Avec la voie B, le guichet reste nécessaire
pour lire « Great job ». Ce point est donc à régler avant q141, à part.
