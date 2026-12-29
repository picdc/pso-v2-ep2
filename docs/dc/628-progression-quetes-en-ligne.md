# 628 — Progression des quêtes en ligne en V2.5 (phase 482, étude)

_2026-12-29. Étude seule : aucun code du jeu ni de newserv changé. Suite des docs [257](257-progression-1.md),
[315a](315a-progression-etude.md) §4 et [382](382-newserv-tolerance.md). Scripts et résultats hors dépôt : `scratch/p482/`._

But : comme au GC, les quêtes s'ouvrent peu à peu, et celles qui ne sont pas encore ouvertes sont cachées.

Principe demandé par l'utilisateur :
- garder les drapeaux du GC (mêmes numéros, mêmes conditions que newserv pour le GC) ;
- en cas de collision, déplacer d'abord le drapeau du côté DC (jeu, phase 155) ;
- ne renuméroter dans les scripts traduits qu'en dernier recours.

## En bref

- **Le mécanisme marche déjà.** Essai sur Flycast avec un compte normal (§5) :
  - q9422 est cachée tant que le drapeau de fin de q421 manque ;
  - on joue q9421 jusqu'au bout ;
  - dans la partie suivante, q9422 est au menu.
- **Correction d'un fait admis.** Notre fork newserv a aussi une sauvegarde automatique à la sortie de chaque partie (commit
  `74bbf0f6a`). Avec le chargement automatique à la connexion (`9de1ce4ff`), les drapeaux posés par un joueur sont gardés d'une
  session à l'autre, côté serveur.
- **Aucune de nos 61 quêtes n'a de condition par drapeau**, et newserv n'en donne aucune pour leurs originaux GC. Leurs fichiers servis
  gardent les conditions du GC : évènement, nombre de joueurs, pas de V1. Au GC en ligne, ces quêtes sont donc toutes ouvertes.
  L'ouverture peu à peu, au GC, est celle du guichet **hors ligne** (règles du jeu GC), que newserv ne reprend pas.
- **Assez de place.** 251 drapeaux employés sur 1 024 par difficulté (quêtes servies, jeu DC, liste hors ligne). Il en reste 773.
- **Trois collisions réelles**, toutes venues de l'original GC :
  - q9073 pose 0x73 ;
  - q9222 pose 0x87 et 0xD9.
  Ce sont des drapeaux de quêtes hors ligne du DC : 0x73 et 0x87 sont ceux de « faite » des quêtes q608 et q618 servies par newserv.
- **Pour la VMU**, la phase 155 ne recopie que 19 drapeaux. La garder ainsi, ou l'étendre : §3.

## 1. Inventaire des drapeaux

Méthode :
- toutes les quêtes DC servies par le serveur de test p477 : 160 quêtes, 99 natives de newserv et nos 61 ;
- un fichier par quête, désassemblé avec `quest216` (opcodes de l'extension compris) ;
- on relève les opcodes 0x13 à 0x17 (`gset`, `gclear`, `grev`, `glet`, `gget`), seuls à viser un drapeau de quête sur la Ver.2 ;
- script : `scratch/p482/drapeaux.py`, résultats `drapeaux.json` et `analyse.json` ;
- le désassembleur de newserv lit mal nos scripts (opcodes F8xx inconnus de lui), il n'a pas servi.

| Source | Drapeaux |
|---|---|
| Jeu DC (doc 315a §4.1) | 0x0B, 0x0C, 0x14..0x37, 0x41, 0x64..0x95 (liste hors ligne, `QTOFFTITLELIST_*.REL` +0x1D0/+0x1D2) |
| Extension 155 (VMU) | 0x14, 0x16, 0x17, 0x1E, 0x20, 0x28..0x2A, 0x2C..0x30, 0x32..0x37, et 0x18, 0x21, 0x30 hors ligne |
| Extensions Ep2 | 0x4C, 0x4F, 0x52, 0x56, 0x57 (numéros du GC) |
| 99 quêtes natives | 108 drapeaux : 0x00, 0x0B..0x30, 0x65..0x95, 0xC9..0xFD, 0x104..0x10E, 0x17D..0x188, 0x1F5..0x211 |
| Nos 61 quêtes | 115 drapeaux, dont 97 posés : 15 sous 0x64, 3 dans 0x64..0xFF, 59 dans 0x100..0x1F4, 20 au-dessus de 0x211 |

Nos drapeaux au-dessus de 0x211 :
- 0x213 + 2k : fin de la quête k du Gouvernement Ep2, q421 à q438 ;
- 0x3FC et 0x3FE : q438.

### 1.1 Recouvrements

| Drapeau | Nos quêtes | Autre emploi | Jugement |
|---|---|---|---|
| 0x1E, 0x28, 0x2C, 0x2D, 0x30 | q9180, q9183, q9185 posent | jeu DC : Grottes, Mines, monuments, Ruines atteintes ; q070, q071, q152, q161, q252, q253 | même sens au GC : l'épisode 1 garde la numérotation de la Ver.2. 0x30 ouvre les Ruines au téléporteur. Voulu. |
| 0x2D, 0x2E, 0x2F | q9181, q9185 lisent ou effacent | q155, q161 | même sens |
| 0x46..0x5C | Gouvernement Ep2, q9222, q9235, q9236 | extensions Ep2 (numéros du GC) | même sens (doc 315a) |
| **0x73** | **q9073 pose** | fin de q608, lu par q052 ; quête hors ligne du DC | **collision** : q608 se cache (`!F_0073`) |
| **0x87** | **q9222 pose, efface, lit** | fin de q618 ; quête hors ligne du DC | **collision** : q618 se cache |
| **0xD9** | **q9222 pose, efface, lit** | posé par q613 | **collision** faible : rien ne le lit en condition |
| 0x6D, 0x7D, 0xEB, 0xF6, 0x20B | lus seulement (q9203, q9181, q9210, q9186) | fins de q605, q613, q625, q614 ; q162 | lecture seule : une branche du script peut changer. Pas de pose. |

**Au GC, les mêmes collisions existent.** L'épisode 1 du GC reprend les quêtes hors ligne de la Ver.2 et leurs drapeaux 0x65..0x95.
- q073 et q222 du GC posent donc déjà ces bits sur GC.
- Ce n'est pas un défaut de notre traduction.
- Sur DC, ces bits ne comptent que si (a) le serveur cache q608 ou q618 selon eux, ou (b) ils vont sur la VMU, où le guichet hors
  ligne du DC les lit.

## 2. Conditions AvailableIf / EnabledIf

- newserv :
  - `AvailableIf` faux : la quête est cachée ;
  - `EnabledIf` faux : elle est refusée au choix (`Lobby::quest_include_condition`, `Client::can_see_quest` / `can_play_quest`) ;
  - le menu du DC n'a pas d'état grisé.
- Les drapeaux `F_xxxx` sont lus dans la fiche **côté serveur** (`character_file()->quest_flags`), pour la difficulté de la partie.
- Dans une partie, la quête est cachée si **un seul** joueur ne la voit pas.
- Un compte marqué `DISABLE_QUEST_REQUIREMENTS` voit tout. Nos bancs l'emploient (`quete453.py`, sauf avec `--conditions`).
- Nos 61 fichiers servis : 19 portent une condition, toutes reprises du GC, aucune par drapeau.
  - `V_NumPlayers` : q9073, q9082, q9222, q9230, q9295.
  - `V_Event` : q9124, q9125, q9207, q9219, q9220, q9232.
  - `!V_V1Present` : q9180 à q9188.
- 84 fichiers JSON de newserv ont une condition. Côté DC natif, seules ont des drapeaux :
  - q151..q165, q252, q259 (Gouvernement Ep1, 0x1F5..0x211) ;
  - q601..q625 (quêtes hors ligne, 0x65..0x95, plus 0x18, 0x21, 0x2A).
- Tous les drapeaux nommés dans une condition sont posés par une quête DC servie. **Aucune dépendance vers une quête non servie.**
- **Ce qui manque pour imiter le GC** : des conditions pour le Gouvernement Ep2 (q9421..q9438) et Ep1 du GC (q9180..q9188).
  - newserv n'en a pas, ni pour le GC ni pour BB.
  - Il faudrait les écrire d'après les règles du guichet hors ligne du GC (à lire dans le DOL ou la décompilation publique, faits
    seulement).
  - Le drapeau de fin existe déjà : 0x213 + 2k pour l'Ep2, que nos scripts posent à la réussite. Forme proposée, celle des
    q151..q165 natives :
    `F_<fin de la précédente> && (!F_<sa fin> || toutes faites)`.

## 3. Garder les drapeaux sur la VMU (extension 155)

Faits (doc 257 et newserv) :
- en ligne, le DC ne sauve que `char_file_part2` tel quel ;
- au retour au salon, il recharge les drapeaux depuis part2 ;
- `gset` envoie 6x75 ; `gclear` n'envoie **rien** au DC (fait lu dans newserv `QuestScript.cc`) ;
- la 155 branche l'entrée 0x75 et ne recopie que 19 drapeaux, pour les poses de ce client, hors défi et bataille.

| Option | Ce qu'elle fait | Coût | Risques |
|---|---|---|---|
| A. Tout recopier dans la 155 | retirer le filtre `ext155_is_progress_flag` | ~0 octet (moins de code) | les drapeaux temporaires effacés ensuite par `gclear` restent posés dans part2 (q421 : 0x191..0x197, 0x4B, 0x4C…). Les collisions 0x73 et 0x87 vont sur la VMU : le guichet hors ligne du DC les croit faites. |
| B. A + effacement | A, plus l'opcode 0x14 (`gclear`) du script enveloppé : efface aussi dans part2, en ligne | ~60 octets, un mot de la table des opcodes | sûr pour les temporaires. Les collisions restent. |
| C. Copie entière à la sortie | au retour au salon, recopier tout `quest_flags` dans part2 avant le rechargement (ce que fait le hors-ligne) | ~80 octets, une enveloppe de 8C115DB8 | prend aussi les drapeaux du meneur reçus par 6x6F (progression d'un autre). C'est le comportement du GC (sa 6x75 porte la difficulté et la fiche garde tout). |
| D. Rien côté VMU | la progression en ligne vit sur le serveur (§4) | 0 | hors ligne, rien de ce qui est fait en ligne au-delà des 19 drapeaux |

Défi et bataille restent exclus partout, comme dans la 155.

**Collisions et principe « déplacer côté DC d'abord »**

- **Côté DC.** Déplacer les quêtes hors ligne 0x65..0x95 du DC vers des drapeaux libres. Il faut changer :
  - `QTOFFTITLELIST_*.REL` (5 fichiers, déjà modifiés par nos phases) ;
  - les constantes de 8C22F250 (`offline_quest_apply_unlock_rules`) ;
  - la table 8C2ED088 ;
  - les 21 `QUEST*_*.BIN` hors ligne du disque ;
  - et, pour rester juste en ligne, les JSON et scripts des q601..q625 de newserv.
  Gros travail : plus de 26 fichiers, deux tables et une fonction du jeu. Et le GC lui-même garde la collision.
- **Côté quêtes.** Renuméroter, en dernier recours, dans deux scripts traduits seulement :

  | Quête | Drapeaux | Vers (proposé) |
  |---|---|---|
  | q9073 | 0x73 | 0x3E0 |
  | q9222 | 0x87, 0xD9 | 0x3E2, 0x3E4 |

  Ce sont des numéros libres de toutes les sources du §1. Quelques octets par script ; une règle de `quest216` (`FLAG_REMAP` par quête).
- **Ou ne rien changer.** Avec l'option D ou B, et sans condition serveur qui lise 0x73 ou 0x87 pour nos joueurs, l'effet se limite à
  cacher q608 et q618 en ligne une fois q073 ou q222 jouées. C'est ce que fait le GC.

## 4. Les drapeaux connus du serveur

Faits lus dans notre fork newserv (branche des phases 451 à 458, `2cf5e3355`) :
- **6x75** (`on_set_quest_flag`) : le serveur pose ou efface le bit dans la fiche de l'**expéditeur** et le note dans un masque
  (`quest_flags_modified`). Chaque console exécute le script, donc chacune envoie sa 6x75 pour ses `gset` : chacune est créditée.
- **Sortie de partie** (98, puis 84) : sauvegarde automatique, comptes non partagés.
  - Le serveur lit la fiche du client (`GetExtendedPlayerInfoDC`) et y remet les bits du masque.
  - Il écrit `system/players/backup_player_<compte>_auto_<date>.psochar`.
  - Il garde 5 fichiers.
- **Connexion** (premier salon) : chargement automatique.
  - Le serveur lit la fiche du client et met **chaque** bit à la valeur de la dernière sauvegarde.
  - Il pousse part1 et part2 entiers (`SetExtendedPlayerInfoDC`) et adopte la fiche.
  - Le jeu recharge ses drapeaux depuis part2 au prochain salon, et la VMU les garde à la sauvegarde suivante.
- La commande 61/98 du DC ne porte pas les drapeaux. Le serveur ne les remplace donc pas à la sortie.

Risques :
1. **Hors ligne écrasé.** Le chargement automatique *remplace* les bits, il ne les ajoute pas. Ce qui a été gagné hors ligne depuis la
   dernière sauvegarde du serveur est effacé à la connexion suivante. Remède dans newserv : ne faire qu'ajouter (OU). Coût : une
   ligne, sur notre branche newserv.
2. **`gclear` invisible.** Le serveur ne voit jamais un effacement venu d'un script DC. Un drapeau temporaire posé puis effacé
   reste posé côté serveur. Sans effet sur les conditions actuelles, qui ne lisent que des fins de quête.
3. **Plusieurs joueurs.** Une quête est cachée si un joueur ne la voit pas. Le meneur n'a pas plus de poids. C'est le choix de newserv.
4. **Sans fiche complète** (patch B2 refusé), pas de sauvegarde automatique. Message « Auto-save skipped ».

## 5. Essai (Flycast isolé, serveur local, compte normal)

- Image et serveur de la p477 (master 9eb4899). Copie du serveur dans `scratch/p482/ns`. Seul changement :
  `q9422.json` reçoit `"AvailableIf": "F_0213"` (fin de q421). Rien d'autre.
- Banc : `quete453.py --conditions` (compte sans `DISABLE_QUEST_REQUIREMENTS`), par l'enveloppe `scratch/p482/essai482.py`.
  Celle-ci note la liste du guichet avant, puis crée une nouvelle partie après la quête et relit la liste.

| Étape | Résultat |
|---|---|
| Connexion | « Auto-load: no backup found » (compte neuf) |
| Guichet, Gouvernement Ep2 | q9421, **q9423**, q9424… : q9422 absente |
| q9421 jouée jusqu'au bout | « Setting quest flag Hard:0213 » ; retour au salon |
| Salon | « Auto-save written: …backup_player_…_auto_….psochar » |
| Nouvelle partie, même guichet | q9421, **q9422**, q9423… : q9422 visible |

Le bit dans le fichier sauvé n'a pas été relu octet par octet. C'est la fiche du serveur qui a ouvert q9422.

## 6. Options et décisions à poser

1. **Quelles quêtes ouvrir peu à peu ?**
   - (a) Le Gouvernement Ep2 (q9421..q9438) et Ep1 du GC (q9180..q9188), d'après les règles du guichet hors ligne du GC.
     Recommandé : ce sont les seules chaînes.
   - (b) Rien de plus que newserv (tout ouvert, comme au GC en ligne).
2. **Mémoire des drapeaux.**
   - (a) Serveur seul (sauvegarde et chargement automatiques déjà là), plus le correctif OU de §4.1. Recommandé : 0 octet de jeu.
   - (b) En plus, VMU par la 155, option B (~60 octets).
   - (c) Option C, comme le GC (~80 octets).
3. **Collisions 0x73, 0x87, 0xD9.**
   - (a) Garder comme au GC. Recommandé si 2(a) : seul effet, q608 et q618 cachées en ligne après q073 ou q222.
   - (b) Renuméroter dans q9073 et q9222 seulement (§3).
   - (c) Déplacer les quêtes hors ligne du DC : coûteux, déconseillé.
4. **Comptes des bancs.** Garder `DISABLE_QUEST_REQUIREMENTS` pour les bancs. Ajouter un essai de chaîne à la suite lente (enveloppe
   du §5) si 1(a) est retenu.
