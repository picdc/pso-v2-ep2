# 590 — Les quêtes GC en ligne pour la V2.5 : étude (phase 450)

_2026-12-27. Étude seule : **aucun changement du jeu ni du serveur.** Outil : `tools/dc/quest450.py` (inventaire), test `tests/test_quest450.py`.
newserv de référence : branche `feature/dc-v25`, tête 312b02db9. Les adresses `fichier:ligne` sont celles de cette tête, sauf mention._

But : que la V2.5 (disque 0x2A) ait en ligne les mêmes quêtes que PSO Ep1&2 GC sur newserv.

## 1. Résumé

140 quêtes GC en ligne (fichiers `-gc`, hors `offline-quests` et `hidden`). Toutes passées par nos outils, pas d'estimation.

| Verdict | Nombre | Sens |
|---|---:|---|
| A. déjà au DC | 67 | même quête en fichier `-dc` d'origine (58 de même nom, 9 de même titre sous un autre numéro) ; la V2.5 les voit déjà |
| B. déjà faite par nos outils | 26 | 23 dans l'image hors ligne (q201, q216, q239, q494, q222, q421 à q438), 3 servies (q223, q224, q204) |
| C. traduisible telle quelle | 1 | q124 « St. Valentine's Day » : script et placements passent sans rien ajouter |
| D. manque dans l'outil seulement | 22 | zones Ep1, registres empilés, opcodes que le DC a déjà, PNJ du Labo, règles d'objets |
| E. manque un opcode neuf dans l'image | 10 | opcodes du GC seul, faisables comme aux phases 320, 323, 417 |
| F. bloquée | 14 | défi de l'épisode 2 (10), GBA (2), objet emballé (1), carte absente (1) |

- Atteignable sans toucher au fond du jeu : A + B + C + D = **116**. Avec les opcodes neufs : **126**. Restent 14.
- **En ligne aujourd'hui**, la V2.5 n'a que A (67) et les 3 servies : 70. Les 23 quêtes de l'image ne sont que hors ligne.
- Le gain le plus rapide : servir les 23 de l'image et q124 (lot 2). C'est la chaîne de q223 (doc 516), déjà essayée pour q494 (doc 578).

Par dossier (GC / DC d'origine) : battle 8/8, challenge-ep1 9/9, challenge-solo-ep1 9/9, challenge-ep2 5/0, challenge-solo-ep2 5/0, download 5/9,
events 24/3, extermination 13/9, government-console-ep1 15/17, government-console-ep2 18/0, retrieval 11/10, shops 5/1, tower 2/0, vr 11/3.

## 2. Méthode

    python3 -I tools/dc/quest450.py --quests NEWSERV/system/quests --out ../scratch/p450/inventaire.tsv \
        --gc-files disc/extract/files --map IMAGE/work/map --work ../scratch/p450/work --newserv NEWSERV_BINAIRE

- Quêtes : copie du serveur du projet (`scratch/p181/newserv/system/quests`). Image : cartes de la phase 372 (`scratch/p372b/work/map`).
- Opcodes : désassemblage de newserv (`disassemble-quest-script --gc`, binaire de la phase 359 lancé tel quel). Seuls les numéros et les noms sont gardés.
- Script : `quest216.translate` tel quel, puis avec les zones de l'épisode 1 rendues à l'identique (`ep1_areas`). Contexte : `zone249.configure`, comme `quest416`.
- Placements, épisode 1 : classes absentes des tables de création du DC (8C2F7920 objets, 8C2FA308 monstres), par zone.
- Placements, épisode 2 : chaîne de l'image (`zone217.script`, `quest320.with_starts`, `zone217.quest_dat`) sous `quest320.patched`.
- Essais à part (brouillon `scratch/p450/essais/`) : PNJ du Labo remplacés pour voir la suite ; capsules relevées une à une.
- Durée : 10 s sur 4 cœurs. Aucune sortie dans le dépôt.

Limite : l'inventaire donne la **première** cause d'arrêt. Une quête de D ou E peut en cacher une autre derrière. Les opcodes, eux, sont tous relevés.

## 3. Ce qui bloque, en chiffres

### 3.1 Script

- Zones de l'épisode 1 : 49 des 77 quêtes Ep1 désignent leurs étages par `map_designate_ex` (F80D). `GC_AREAS` ne connaît que l'épisode 2.
  17 quêtes s'arrêtent d'abord là (les autres plus tôt, à la lecture). Avec les zones rendues telles quelles, 5 passent (q141, q153, q184,
  q186, q238) ; 8 s'arrêtent ensuite sur `get_player_room`, 3 sur d'autres causes, et q231 (Ep2) reste sans carte.
- Registres empilés de valeur inconnue : `set_switch_flag_sync` (q082, q119, q137, q144, q145, q497 à q499, q504), `get_player_room` r90
  (huit quêtes 1-x à 4-x de government-console-ep1), `lock_door2` (q220), `disable_movement1` r250 (q125). Le traducteur ne sait pas encore les
  passer par registre au DC.
- Numéro interne : q210 et q219 portent le numéro 459, celui de q204. Les retouches de q204 (`quest417`) s'y appliquent et échouent. Il faut
  les clés par fichier, pas par numéro d'en-tête.
- q234 : un bloc illisible sans opcode inconnu (donnée de forme non reconnue). q230 : erreur de lecture (arg_pusha 0x4C, inconnu).

Opcodes hors du traducteur que **le DC a déjà** (entrée dans la table 8C3235C8), hors A : `EC update_switch_flag`, `E7 get_leader_id`,
`E8 set_eventflag2`, `B5 item_delete`, `74`, `F838/F839 shrink`, `F855/F856 set/unset_ult_map`, `F873 dark_falz_is_dead`, `F877/F878 techs`,
`F891-F895 données d'ennemi`, et les 30 opcodes du mode défi (F820 à F8B9, `award_item_*`). À apprendre au traducteur seulement.

Opcodes **absents du DC** (F9xx, ou F8BC et au-delà), dans les quêtes hors A :

| Opcode | Quêtes | Remarque |
|---|---|---|
| F8EF nop_F8EF | q087, q295 | à retirer |
| F946 sin, F947 cos, F90F fdivi, 26 mod | q127, q203, q229, q232 | calcul : opcodes neufs simples |
| F914-F919 palettex | q235 (q187 est en A) | action de quête sur le bouton X, pas un effet de couleur (corrigé : doc 610) |
| F8CB clear_slot_invincible, F8E4 restore_tp | q235, q236 | état du joueur |
| F91F get_slot_meseta | q488 | lecture du joueur |
| F93D get_lang_setting | q203, q202 | langue de la console |
| F92B prevent_item_select | q207 | menu d'objets |
| F8EE call_image_data | q211 | image affichée par la quête |
| 4C arg_pusha | q230 | pas un opcode : le texte « Let's go! » d'une réplique (corrigé : doc 610) |
| F93C wrap_item_with_color | q240 | pas d'objet emballé au Ver.2 : bloquée |
| F8C0-F8C3, F929, F92F, F935-F937 | q086, q202 | GBA : bloquées |

### 3.2 Placements

- Épisode 1 : un seul manque, l'objet 0x57 `TObjTradeCollision` (fenêtre d'échange du GC) au Pioneer 2 (q153, q184, q186, q238). Sans effet
  sur la quête : à retirer.
- Épisode 2, PNJ du Labo sans équivalent : 0x25 et 0xF5 (q000), 0xF6 (q501, q502), 0xF7 (q233). Avec un PNJ de remplacement, q502 passe
  entièrement (.dat de 34 452 octets) ; q501 s'arrête ensuite (KeyError dans la chaîne, à chercher) ; q233 sur deux objets sans règle
  (0x12, 0x211) à l'étage 6.
- q222 et q224 ont leurs réglages propres (`quest323`, `quest416.seabed`) : l'inventaire les lance sans eux. Avec `seabed`, q224 passe (41 280 octets).
- q231 : zone GC 0x1D variante 2 (Fonds marins bas, carte _02). Le DC n'a pas cette carte. Comme q224 (phase 339), il faudrait l'importer.

## 4. Changements de newserv (V2.5 seulement)

Constat : rien n'empêche de servir une quête `-dc` à la V2.5 aujourd'hui. q223, q224, q204 et q494 l'ont prouvé. Ce qui suit est ce qui
manque pour le faire **proprement**, à plusieurs et avec le butin du serveur.

| Sujet | Où (312b02db9) | Fait | Changement proposé |
|---|---|---|---|
| Reconnaissance | `ReceiveCommands.cc:785`, `Client.cc:96-97`, `Client.hh:249-250` | 0x2A = DC V2, drapeau `IS_CLIENT_CUSTOMIZATION`, `is_dc_v25()` | aucun |
| Partie Ep2 | `ReceiveCommands.cc:5052-5111`, `Lobby.cc:634` | partie Ep2 marquée `V25_EP2_SOLO`, **fermée** aux autres joueurs, épisode serveur EP1 | fusionner `phase347-ep2-multi` (2bd0b4951 : ouverte aux V2.5, `Lobby.cc:643` de cette branche), `phase359-ep2-maps` (0f793c0a2 : cartes du disque) et le correctif Mericarol (da66c6c6e, `Map.cc:6711` de cette branche). Ces trois commits partent de 312b02db9 et ne sont pas dans `feature/dc-v25`. |
| Mode de la partie Ep2 | `ReceiveCommands.cc:5096` | `V25_EP2` seulement en `GameMode::NORMAL` | aucun tant que le jeu n'a pas de défi Ep2 |
| Épisode d'une quête | `QuestScript.cc:4888` (DC : toujours EP1), `Quest.cc:220-223` (EP2 refusé en v1/v2) | nos quêtes Ep2 sont donc EP1 pour le serveur ; `set_episode` est retiré par le traducteur | ne pas lever le refus : il protège les disques d'origine. Ajouter plutôt une clé JSON propre à la V2.5 (ex. épisode 2 pour le filtre seulement), lue dans `QuestMetadata::apply_json_overrides` (`QuestMetadata.cc:19`) |
| Filtre des menus | `Quest.cc:806-814`, catégories 0x081 (`config.example.json:565-573`) | le filtre compare l'épisode de la quête à celui de la partie, EP1 pour toute partie V2.5 | en partie `V25_EP2`, filtrer avec l'épisode de la clé ci-dessus : quêtes Ep2 en partie Ep2, quêtes Ep1 en partie Ep1. Sinon une quête du Labo s'offre en partie Ep1 (non essayé au jeu) |
| Zones | `Quest.cc:192-215` | DC V2 : zones ≤ 0x12 ; nos quêtes Ep2 mettent tout en zone 0x12 | aucun pour charger |
| Carte serveur d'une quête | `Quest.cc:374`, `QuestMetadata.hh:121-127` | la carte serveur prend la zone de chaque étage : 0x12 partout pour nos quêtes Ep2 | pour une quête V2.5, rendre la zone GC d'après la variante DC (table inverse de `quest216.GC_AREAS`, comme la table d'étages de 0f793c0a2). Nécessaire au butin du serveur ; en mode client, le serveur ne s'en sert que pour suivre les objets (`ReceiveSubcommands.cc:3165-3169`) |
| Quêtes réservées | `QuestMetadata.cc:36-39`, `Client.cc:368-371`, `ReceiveCommands.cc:2878` | `ClientCustomizationOnly` cache la quête aux disques d'origine ; servie par nos outils (`quest416.META`) | aucun |
| Même quête GC et DC | `QuestMetadata.cc:99` (épisode), `:213` (réservée) | une version DC V2.5 ne peut pas partager le numéro de la version GC | garder la règle de `quest416` : numéro 9000 + n |
| Parties mixtes | `Lobby.cc:637-639` | GC et V2.5 ne se mêlent pas (drapeau différent) | aucun |
| Défi Ep2 | `ReceiveCommands.cc:2434`, `:4400`, catégories 0x104 | gabarits et récompenses du défi par version ; rien pour la V2.5 | hors champ (le jeu d'abord) |
| Compteurs de quête | — | dans la sauvegarde de la V2.5 (`PSO_V25__SYS` +0xD3C, doc 516) ; newserv ne les voit pas | aucun |
| Statistiques, mots-clés | — | `send_statistic`, `prepare_statistic`, `check_for_keyword` retirés par le traducteur | aucun |
| Butin | `DataIndex.cc:328`, `:335`, `:350`, `:357`, `ReceiveCommands.cc:5100-5108` | tables `ItemPT/ItemRT-dc-v25` si chargées ; tables propres à une quête par JSON ; partie Ep2 en butin du client par défaut | butin serveur en quête : seulement après la carte serveur ci-dessus et le correctif Mericarol |
| Quête en cours | `Lobby.cc:628-629` | on ne rejoint pas une quête commencée, sauf `Joinable` | garder `Joinable` faux tant que la mémoire n'est pas mesurée (§6) |
| Langue | `Quest.cc:394-410` | repli sur l'anglais, puis sur la première langue | aucun |

## 5. Chaîne de production

1. **Source** : les fichiers `-gc` du serveur (`system/quests/<dossier>/qN-gc-<l>.bin`, `qN-gc.dat`), lus comme données non fiables.
2. **Traduction** : `quest216` (script), `zone217` / `quest320` (placements Ep2) ou placements pris à l'octet (Ep1, comme `quest341`).
3. **Fichiers servis** (comme `quest416.served`) : `<dossier>/q<9000+n>-dc-<l>.bind`, `q<9000+n>-dc.datd` (non comprimés),
   `q<9000+n>.json` avec `ClientCustomizationOnly: true`, `Joinable: false`, et l'`AvailableIf` du GC repris s'il en a un.
   Même dossier que la quête GC : même catégorie au menu.
4. **Rangement** : dans le `system/quests` d'un serveur d'essai sous `scratch/pNNN/`, ou du serveur de l'utilisateur. **Jamais commités**, ni ici
   ni dans newserv. Une liste (numéro, dossier, étages attendus) dans l'outil, comme `quest416.LIST`.
5. **Langues** : une langue par fichier GC présent. Sinon l'anglais seul ; newserv se replie dessus.

Vérification automatique, par quête :

| Contrôle | Comment |
|---|---|
| Fichiers | `quest216.check` (opcodes de la table, étiquettes) ; relu : script égal à la traduction ; étages du .dat = étages désignés |
| Index du serveur | newserv démarre sans « Failed to index quest file » pour ces fichiers ; `disassemble-quest-script --dc-v2` relit le .bind |
| Image | opcodes neufs de la quête présents dans l'image servie (manifestes `ext/quest*`) |
| Menu | Flycast en ligne (Xvfb, `unshare -rn`), partie Ep1 ou Ep2 selon la quête, guichet, catégorie, titre (bancs `tour416.py`, `quete373.py`) |
| Étages | chaque étage chargé (`go_floor`, comme `quete341.py`) ; objets et monstres comptés contre le .dat |
| Mémoire | banc du doc 542 : creux du tas ≥ 64 Ko, plus grand bloc ≥ 32 Ko, 0 refus |
| Serveur | 0 « Ignored error », écarts de `rt_index` comptés |
| Fin | registre 255 posé, récompense, retour au salon (comme `quete341.py`) |

## 6. Risques

- **Mémoire.** Les étages des quêtes de l'image sont mesurés hors ligne (docs 541, 542) ; en ligne, seule la Jungle Est de q494 (doc 578).
  Hors ligne le creux vient d'un équipier qui arrive en plein étage ; en ligne cela n'arrive pas si la quête n'est pas joignable.
  Hors A, 19 quêtes GC sont `Joinable` (q421 à q438 sauf q424, q427, q429 ; q488, q501, q502, q504) : les servir joignables demande une mesure.
  Les .dat les plus gros : q494 167 932 octets (essayé en ligne), q435 91 816.
- **Capsules (0x229).** 22 quêtes en placent. Toutes deviennent des terminaux 0x8B. Relevé : leur étiquette (param6) n'est presque
  jamais définie dans le script de la quête ; elle vise le script de zone du GC, absent au DC. Le terminal est alors un décor. Exceptions :
  q424 et q429, dont le script définit les étiquettes 201, 204, 205 et 2000 ; trois de ces capsules ont un interrupteur (param4 100 deux fois dans q424, 28 dans q429).
  Au DC le terminal marche dès le départ : on peut le lancer avant l'interrupteur. **Aucune capsule n'est seule à faire avancer une quête**
  d'après ce relevé ; à confirmer au jeu pour q424 et q429. Les 18 quêtes du Labo tournent hors ligne ainsi (docs 335 à 337).
  q211 (14 capsules), q203 (7), q230 (4), q087 (2) : même cas que q494, étiquette 0.
- **Textes.** Titres et textes : ceux du GC, même codage. Quatre quêtes n'ont qu'un texte japonais (q086, q087, q210, q295) : à
  écarter ou à garder en japonais. Les quêtes de l'image écrivent l'anglais dans les cinq fichiers de langue (`quest320.quest`).
- **Image.** newserv ne distingue pas les images : toutes disent 0x2A. Une quête qui emploie un opcode neuf plante sur une image plus ancienne
  (doc 516 §3). Il faudrait un numéro d'image lisible par le serveur, ou ne servir que ce que la dernière image publiée sait faire.
- **Quêtes du GC seul.** GBA (q086, q202), objets emballés (q240), défi de l'épisode 2 (10). Le défi Ep2 demanderait le mode défi en
  épisode 2 dans le jeu, puis newserv ; hors de ce chantier.
- **Butin.** En partie Ep2, butin du client par défaut. Le butin du serveur en quête attend la carte serveur juste (§4) et le correctif Mericarol.

## 7. Lots proposés

| Lot | Contenu | Réussi si |
|---|---|---|
| 1. Serveur Ep2 à plusieurs | fusionner `phase347-ep2-multi`, `phase359-ep2-maps`, `phase376-ep2-maps` dans `feature/dc-v25` (accord de l'utilisateur pour le dépôt newserv) | construction ; jeu libre Ep2 à deux V2.5 (bancs des phases 347, 370) ; q494 en ligne comme au doc 578, 0 écart Mericarol |
| 2. Servir l'image | outil de service généralisé (liste comme `quest416.LIST`) : q201, q216, q239, q494, q222, q421 à q438, et q124 ; numéros 9000 + n | 24 quêtes indexées sans erreur ; relues égales à la traduction ; tests sans fichier de quête |
| 3. Banc par quête | banc en ligne automatique (§5) sur les 24 | chaque quête : menu, lancement, tous les étages, règle de mémoire, 0 « Ignored error », fin |
| 4. Filtre d'épisode et carte serveur | clé JSON d'épisode V2.5 ; filtre en partie `V25_EP2` ; zones GC des étages pour la carte serveur | quêtes Ep2 seulement en partie Ep2 et l'inverse ; butin serveur en quête sans écart |
| 5. Manques de l'outil (D) | zones Ep1 ; objet 0x57 retiré ; registres empilés (4 opcodes) ; opcodes DC à apprendre ; PNJ du Labo 0x25, 0xF5-0xF7 ; règles 0x12, 0x211 ; clés par fichier (q210, q219) | les 22 quêtes de D passent l'inventaire, puis le banc du lot 3 |
| 6. Opcodes neufs (E) | extension `ext/quest45x` : calcul, bouton X (palettex), état du joueur, mésètas, langue, menu d'objets, image | les 10 quêtes de E passent ; tests qemu des opcodes ; banc du lot 3 |
| 7. Joignables | mesure à plusieurs, arrivée en plein étage, des quêtes marquées `Joinable` au GC | règle de mémoire tenue ; sinon elles restent non joignables |

Ordre : 1, 2, 3 d'abord (gain : 24 quêtes). Puis 4. Puis 5 et 6, quête par quête, chacune passée au banc du lot 3. Le lot 7 en dernier.

## 8. Incertain

- La cause suivante d'une quête de D ou E, derrière la première.
- Zones de l'épisode 1 rendues à l'identique : variantes GC et DC supposées égales (mêmes cartes) ; à vérifier sur chaque quête.
- Une quête du Labo prise dans une partie V2.5 de l'épisode 1 : non essayé.
- La carte serveur des quêtes Ep2 (zone 0x12 partout) : q494 a tourné sans erreur avec le serveur de la phase 359 ; le pourquoi n'est pas vérifié.
- Le nombre d'entrées qu'un menu de quêtes du DC accepte (government-console-ep2 en aurait 18).
- q501 (KeyError) et q233 (objets 0x12, 0x211) : cause dans la chaîne pas cherchée.

## Annexe — les 140 quêtes

Script : « oui » tel quel, « oui (zones Ep1) » avec les zones de l'épisode 1, « non » sinon. Placements : résultat de la chaîne si le script passe.
Capsules : objets 0x229 du .dat GC.

| Dossier | Fichier | Ép. | Titre | Langues | Script | Placements | Capsules | Verdict | Détail |
|---|---|---|---|---|---|---|---|---|---|
| battle | b88001 | 1 | Battle1 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88002 | 1 | Battle2 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88003 | 1 | Battle3 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88004 | 1 | Battle4 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88005 | 1 | Battle5 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88006 | 1 | Battle6 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88007 | 1 | Battle7 | e | non | — | 0 | A présente | fichier -dc d'origine |
| battle | b88008 | 1 | Battle8 | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88101 | 1 | Stage1 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88102 | 1 | Stage2 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88103 | 1 | Stage3 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88104 | 1 | Stage4 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88105 | 1 | Stage5 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88106 | 1 | Stage6 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88107 | 1 | Stage7 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88108 | 1 | Stage8 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep1 | c88109 | 1 | Stage9 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-ep2 | d88201 | 2 | Stage1 | efgjs | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-ep2 | d88202 | 2 | Stage2 | efgjs | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-ep2 | d88203 | 2 | Stage3 | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-ep2 | d88204 | 2 | Stage4 | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-ep2 | d88205 | 2 | Stage5 | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-solo-ep1 | c8811 | 1 | Stage1 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8812 | 1 | Stage2 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8813 | 1 | Stage3 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8814 | 1 | Stage4 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8815 | 1 | Stage5 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8816 | 1 | Stage6 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8817 | 1 | Stage7 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8818 | 1 | Stage8 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep1 | c8819 | 1 | Stage9 - Solo | e | non | — | 0 | A présente | fichier -dc d'origine |
| challenge-solo-ep2 | d8821 | 2 | Stage1 - Solo | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-solo-ep2 | d8822 | 2 | Stage2 - Solo | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-solo-ep2 | d8823 | 2 | Stage3 - Solo | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-solo-ep2 | d8824 | 2 | Stage4 - Solo | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| challenge-solo-ep2 | d8825 | 2 | Stage5 - Solo | e | non | — | 0 | F bloquée | mode défi de l'épisode 2 (jeu et serveur) |
| download | q000 | 2 | Tower Mop Up 3/11/06 | e | oui | arrêt : PNJ du Labo 0x25 | 0 | D manque (outil) | PNJ du Labo 0x25 et 0xF5 |
| download | q072 | 1 | Central Dome Fire Swirl | e | non | — | 0 | A présente | fichier -dc d'origine |
| download | q081 | 1 | AOL CUP -Sunset Base- | e | non | — | 0 | A présente | fichier -dc d'origine |
| download | q082 | 1 | Gallon's Plan | e | non | — | 0 | D manque (outil) | traducteur : registre empilé (set_switch_flag_sync) |
| download | q253 | 1 | Story Flag Fixer (E1) | e | oui | oui | 0 | A présente | fichier -dc d'origine |
| events | q073 | 1 | The Tinkerbell's Dog 2 | efgjs | non | — | 0 | D manque (outil) | opcode DC E8 set_eventflag2 à apprendre au traducteur |
| events | q124 | 1 | St. Valentine's Day | ej | oui | oui | 0 | C telle quelle | rien (script et placements passent) |
| events | q125 | 1 | White Day | e | non | — | 0 | D manque (outil) | traducteur : registre r250 empilé (disable_movement1) |
| events | q127 | 1 | Sugoroku | e | non | — | 0 | E manque (opcode neuf) | 26 mod (opcode neuf) |
| events | q144 | 1 | Maximum Attack 4th Stage -1A- | e | non | — | 0 | A présente | fichier -dc d'origine |
| events | q145 | 1 | Maximum Attack 4th Stage -1B- | e | non | — | 0 | A présente | fichier -dc d'origine |
| events | q146 | 1 | Maximum Attack 4th Stage -1C- | e | non | — | 0 | A présente | fichier -dc d'origine |
| events | q147 | 1 | Maximum Attack 4th Stage -1R- | e | non | — | 0 | D manque (outil) | opcodes DC E7, F873 à apprendre |
| events | q201 | 2 | Dream Messenger | efgjs | oui | oui | 0 | B faite | image (phase 248) |
| events | q207 | 2 | Pioneer Halloween | ej | non | — | 0 | E manque (opcode neuf) | F92B prevent_item_select (opcode neuf) ; F838, F839 shrink à apprendre |
| events | q210 | 2 | (titre japonais) | j | non | — | 0 | D manque (outil) | retouches de q204 appliquées par erreur (même numéro interne 459) |
| events | q211 | 2 | Maximum Attack 2 | ej | non | — | 14 | E manque (opcode neuf) | F8EE call_image_data (image affichée) ; 14 capsules |
| events | q216 | 2 | Singing by the beach | ej | oui | oui | 0 | B faite | image (320) |
| events | q220 | 1 | The Principal's Gift | efgjs | non | — | 0 | D manque (outil) | traducteur : registre empilé (lock_door2) |
| events | q229 | 2 | Resting at the Beach | ej | non | — | 0 | E manque (opcode neuf) | F946 sin, F947 cos (opcodes neufs) |
| events | q232 | 2 | Festivity On The Beach | e | non | — | 0 | E manque (opcode neuf) | F90F fdivi, F946 sin, F947 cos (opcodes neufs) |
| events | q239 | 2 | Beach Laughter | e | oui | oui | 0 | B faite | image (321) |
| events | q240 | 2 | Pioneer Christmas | e | non | — | 0 | F bloquée | F93C wrap_item_with_color : pas d'objet emballé au Ver.2 |
| events | q295 | 2 | (titre japonais) | j | non | — | 0 | D manque (outil) | F8EF nop_F8EF (à retirer) |
| events | q497 | 2 | Maximum Attack 4th Stage -2A- | e | non | — | 0 | D manque (outil) | traducteur : registre empilé (set_switch_flag_sync) |
| events | q498 | 2 | Maximum Attack 4th Stage -2B- | e | non | — | 0 | D manque (outil) | idem q497 |
| events | q499 | 2 | Maximum Attack 4th Stage -2C- | e | non | — | 0 | D manque (outil) | idem q497 |
| events | q500 | 2 | Maximum Attack 4th Stage -2R- | e | non | — | 0 | D manque (outil) | opcode DC E7 get_leader_id à apprendre |
| events | q504 | 2 | To the Deepest Blue -MA4 Venue- | e | non | — | 0 | D manque (outil) | idem q497 |
| extermination | q101 | 1 | Mop-up Operation #1 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q102 | 1 | Mop-up Operation #2 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q103 | 1 | Mop-up Operation #3 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q104 | 1 | Mop-up Operation #4 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q108 | 1 | Endless Nightmare #1 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q109 | 1 | Endless Nightmare #2 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q110 | 1 | Endless Nightmare #3 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q111 | 1 | Endless Nightmare #4 | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q117 | 1 | Today's Rate | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| extermination | q233 | 2 | Phantasmal World #1 | e | oui | arrêt : PNJ du Labo 0xf7 | 0 | D manque (outil) | PNJ du Labo 0xF7 ; puis objets 0x12 et 0x211 à l'étage 6 sans règle |
| extermination | q234 | 2 | Phantasmal World #2 | e | non | — | 0 | D manque (outil) | bloc illisible sans opcode inconnu (forme de donnée à reconnaître) |
| extermination | q235 | 2 | Phantasmal World #3 | e | non | — | 0 | E manque (opcode neuf) | F8CB clear_slot_invincible, F914-F918 palettex (opcodes neufs) |
| extermination | q236 | 2 | Phantasmal World #4 | e | non | — | 0 | E manque (opcode neuf) | F8CB clear_slot_invincible, F8E4 restore_tp (neufs) ; B5 item_delete à apprendre |
| government-console-ep1 | q151 | 1 | 1-1:Planet Ragol | e | non | — | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q152 | 1 | 1-2:Torrential Woods | e | non | — | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q153 | 1 | 1-3:Subterranean Den | e | oui (zones Ep1) | 1 classes absentes | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q157 | 1 | 2-4:Waterway Shadow | e | non | — | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q160 | 1 | 3-3:Central Control | e | non | — | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q165 | 1 | 4-5:Dark Inheritance | e | non | — | 0 | A présente | fichier -dc d'origine |
| government-console-ep1 | q180 | 1 | 2-1:Infernal Cavern | e | non | — | 0 | A présente | fichier -dc d'origine (q154) |
| government-console-ep1 | q181 | 1 | 2-2:Deep Within | e | non | — | 0 | A présente | fichier -dc d'origine (q155) |
| government-console-ep1 | q182 | 1 | 2-3:The Mutation | e | non | — | 0 | A présente | fichier -dc d'origine (q156) |
| government-console-ep1 | q183 | 1 | 3-1:The Facility | e | non | — | 0 | A présente | fichier -dc d'origine (q158) |
| government-console-ep1 | q184 | 1 | 3-2:Machines Attack | e | oui (zones Ep1) | 1 classes absentes | 0 | A présente | fichier -dc d'origine (q159) |
| government-console-ep1 | q185 | 1 | 4-1:The Lost Ruins | e | non | — | 0 | A présente | fichier -dc d'origine (q161) |
| government-console-ep1 | q186 | 1 | 4-2:Buried Relics | e | oui (zones Ep1) | 1 classes absentes | 0 | A présente | fichier -dc d'origine (q162) |
| government-console-ep1 | q187 | 1 | 4-3:Hero & Daughter | e | non | — | 0 | A présente | fichier -dc d'origine (q163) |
| government-console-ep1 | q188 | 1 | 4-4:The Tomb Stirs | e | non | — | 0 | A présente | fichier -dc d'origine (q164) |
| government-console-ep2 | q421 | 2 | 5-1:Test/VR Temple 1 | e | oui | oui | 4 | B faite | image (216-219) |
| government-console-ep2 | q422 | 2 | 5-2:Test/VR Temple 2 | e | oui | oui | 5 | B faite | image (216-219) |
| government-console-ep2 | q423 | 2 | 5-3:Test/VR Temple 3 | e | oui | oui | 4 | B faite | image (216-219) |
| government-console-ep2 | q424 | 2 | 5-4:Test/VR Temple 4 | e | oui | oui | 6 | B faite | image (216-219) |
| government-console-ep2 | q425 | 2 | 5-5:Test/VR Temple 5 | e | oui | oui | 1 | B faite | image (216-219) |
| government-console-ep2 | q426 | 2 | 6-1:Test/Spaceship 1 | e | oui | oui | 5 | B faite | image (216-219) |
| government-console-ep2 | q427 | 2 | 6-2:Test/Spaceship 2 | e | oui | oui | 9 | B faite | image (216-219) |
| government-console-ep2 | q428 | 2 | 6-3:Test/Spaceship 3 | e | oui | oui | 4 | B faite | image (216-219) |
| government-console-ep2 | q429 | 2 | 6-4:Test/Spaceship 4 | e | oui | oui | 4 | B faite | image (216-219) |
| government-console-ep2 | q430 | 2 | 6-5:Test/Spaceship 5 | e | oui | oui | 1 | B faite | image (216-219) |
| government-console-ep2 | q431 | 2 | 7-1:From the Past | e | oui | oui | 3 | B faite | image (216-219) |
| government-console-ep2 | q432 | 2 | 7-2:Seeking Clues | e | oui | oui | 1 | B faite | image (216-219) |
| government-console-ep2 | q433 | 2 | 7-3:Silent Beach | e | oui | oui | 2 | B faite | image (216-219) |
| government-console-ep2 | q434 | 2 | 7-4:Central Control | e | oui | oui | 2 | B faite | image (216-219) |
| government-console-ep2 | q435 | 2 | 7-5:Isle of Mutants | e | oui | oui | 1 | B faite | image (216-219) |
| government-console-ep2 | q436 | 2 | 8-1:Below the Waves | e | oui | oui | 5 | B faite | image (216-219) |
| government-console-ep2 | q437 | 2 | 8-2:Desire's End | e | oui | oui | 5 | B faite | image (216-219) |
| government-console-ep2 | q438 | 2 | 8-3:Purple Lamplight | e | oui | oui | 0 | B faite | image (216-219) |
| retrieval | q058 | 1 | (source texte) | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q059 | 1 | Lost ICE SPINNER | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q060 | 1 | Lost SOUL BLADE | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q061 | 1 | Lost HELL PALLASCH | e | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q068 | 1 | The Missing Maracas | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q075 | 1 | Aberrant Grove | e | oui | oui | 0 | A présente | fichier -dc d'origine |
| retrieval | q086 | 2 | (titre japonais) | j | non | — | 0 | F bloquée | GBA (F8C0-F8C3, F929, F92F, F935-F937) et 30 autres opcodes du GC seul |
| retrieval | q087 | 2 | (titre japonais) | j | non | — | 2 | D manque (outil) | F8EF nop_F8EF (à retirer) ; 2 capsules |
| retrieval | q119 | 1 | Fragments of a Memory | e | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q137 | 1 | Rappy's Holiday | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| retrieval | q138 | 1 | Gallon's Treachery | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| shops | q202 | 2 | Pioneer Warehouse | efgjs | non | — | 0 | F bloquée | GBA (F8C0-F8C3, F929, F92F, F935-F937), F93D |
| shops | q204 | 2 | Gallon's Shop | efgjs | oui | oui | 0 | B faite | servie (417) |
| shops | q219 | 2 | Gallon's Shop | efgjs | non | — | 0 | D manque (outil) | retouches de q204 appliquées par erreur (même numéro interne 459) |
| shops | q488 | 2 | The Lab | e | non | — | 0 | E manque (opcode neuf) | F91F get_slot_meseta (neuf) |
| shops | q999 | 1 | The Construct | e | non | — | 0 | D manque (outil) | opcode DC F855 set_ult_map à apprendre |
| tower | q223 | 2 | The East Tower | efgjs | oui | oui | 0 | B faite | servie (416) |
| tower | q224 | 2 | The West Tower | efgjs | oui | arrêt : q480 : étage 0xa en variante 28, sans carte | 0 | B faite | servie (418) |
| vr | q118 | 1 | Towards the Future | efgjs | non | — | 0 | A présente | fichier -dc d'origine |
| vr | q141 | 1 | Labyrinthine Trial | efgjs | oui (zones Ep1) | oui | 0 | D manque (outil) | zones de l'épisode 1 dans GC_AREAS |
| vr | q203 | 2 | Reach for the dream | efgjs | non | — | 7 | E manque (opcode neuf) | F90F fdivi, F93D get_lang_setting (neufs) ; 7 capsules |
| vr | q222 | 2 | Seat of the Heart | efgjs | oui | arrêt : q477 : étage 0xe en variante 8, sans carte | 0 | B faite | image (323) |
| vr | q230 | 2 | Blue Star Memories | e | non | — | 4 | E manque (opcode neuf) | 4C arg_pusha (neuf) ; 74 à apprendre ; 4 capsules |
| vr | q231 | 2 | Respective Tomorrow | e | non | — | 0 | F bloquée | zone 0x1D variante 2 (Fonds marins bas _02) : aucune carte au DC |
| vr | q237 | 1 | MAXIMUM ATTACK 1 Ver2 | e | non | — | 0 | D manque (outil) | opcode DC F856 unset_ult_map à apprendre |
| vr | q238 | 1 | Maximum Attack E: Episode 1 | e | oui (zones Ep1) | 1 classes absentes | 0 | A présente | fichier -dc d'origine |
| vr | q494 | 2 | MAXIMUM ATTACK 2 Ver2 | e | oui | oui | 23 | B faite | image (322) ; servie à l'essai (373) |
| vr | q501 | 2 | Maximum Attack E: VR | e | oui | arrêt : PNJ du Labo 0xf6 | 0 | D manque (outil) | PNJ du Labo 0xF6 ; puis arrêt de la chaîne (KeyError 1) |
| vr | q502 | 2 | Maximum Attack E: Gal Da Val | e | oui | arrêt : PNJ du Labo 0xf6 | 0 | D manque (outil) | PNJ du Labo 0xF6 (passe avec un PNJ de remplacement) |

