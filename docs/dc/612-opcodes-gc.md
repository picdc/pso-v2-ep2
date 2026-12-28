# 612 — Les opcodes du GC absents du DC (phase 446)

_2026-12-28. Code : `ext/quest446/`, `tools/dc/quest216.py`, `tools/dc/quest446.py`, `tools/dc/quest452.py` (`LOT446`). Tests :
`tests/test_quest446.py`. Bancs : `tests/jeu/quete453.py`, `tests/jeu/opcodes446.py`. Suite des docs 590 (lot 6) et 596. Fichiers de quête :
copies locales de newserv, jamais commitées ; faits seulement._

## 1. En bref

- Neuf quêtes de plus se traduisent et se servent : q087, q203, q211, q229, q230, q232, q235, q236, q488.
- Huit opcodes neufs, **F8EB à F8F2** (F8EA est à la phase 465, doc 609). Coût : 1 408 octets d'extension, plus 16 pour un objet. Prochain libre : F8F3.
- Quatre opcodes n'ont rien coûté : le traducteur les écrit avec ceux du DC.
- Les quêtes déjà traduites sont identiques à l'octet près (216 scripts comparés avant et après ; 36 quêtes servies par les outils de master et par ceux-ci : 121 fichiers identiques).
- Trois quêtes restent dehors : q127 et q207 (PNJ à modèle absent, §6), q202 (son contenu est un jeu GBA).

## 2. Opcode par opcode

| GC | Nom | Effet au GC | Quêtes | Au DC | Octets |
|---|---|---|---|---|---:|
| 26 | mod a b | reste signé | q127 | `let`, `div`, `mul`, `sub` avec un registre libre | 0 |
| F90F | fdivi r f | R[r] /= f | q203, q232 | `leti` des bits, puis F8CB (fdiv) | 0 |
| F8CB | clear_slot_invincible j | minuteur d'invincibilité à 0 | q235, q236 | F8D1 avec 0 | 0 |
| F93D | get_lang_setting r | langue de la console | q203 | `leti` de la langue du fichier : newserv sert le fichier de la langue du client | 0 |
| F946, F947 | sin, cos | flottant du sinus, du cosinus (65 536 = un tour) | q229, q232 | **F8F2** sincos | 64 |
| F8E4 | restore_tp j | PT au maximum | q236 | **F8EB** | 52 |
| F91F | get_slot_meseta o | mésètas du joueur local, puis de sa banque | q488 | **F8EC** ; la banque n'est lue par aucune quête, -1 | 76 |
| F914 à F918 | palettex | action de quête sur le bouton X (§3) | q235 | **F8ED**, **F8EE**, et cinq mots du jeu | 420 |
| F8EE | call_image_data | image du panneau de la ville | q211 | **F8EF** (§4) | 184 |
| F940 | check_for_keyword | 1 si le joueur vient de dire ce mot | q203, q229, q232 | **F8F0** (§4) | 280, et 208 de données |
| F8F3 | fparticle | particules : position flottante, drapeau 0x40 | q229, q232, q230, q236 | **F8F1** ; retiré jusqu'ici (« détail » de la phase 320), alors que c'est le sujet de q229 et q232 (391 emplois) | 64 |
| F92B | prevent_item_select | grise une ligne de la liste d'objets | q207 | retiré : le script refuse lui-même un doublon, avec son message | 0 |

« 4C arg_pusha » (q230, doc 590) n'est pas un opcode : ce sont les lettres « Let's go! » d'une réplique. Son étiquette passe par un registre,
alors rien ne la désignait comme texte. Le traducteur reconnaît maintenant un tel bloc (caractères affichables, puis des zéros).

## 3. Le bouton X (« palettex »)

Ce n'est **pas un effet de couleur** (erreur du doc 590, corrigée). La quête prend le bouton X de la palette d'actions. Le GC garde par joueur
deux bits et une étiquette (805449A4). Bit 1 : pris par la quête. Bits 1 et 2 : pris et permis.

| Opcode GC | Bits |
|---|---|
| F914 (joueur, étiquette) | étiquette à lancer |
| F915 activate | pose 1 |
| F916 enable | pose 3 |
| F917 restore | efface 3 |
| F918 disable | efface 2 |

- Pris : X ne lance plus l'action du joueur, et son icône devient la 7 du type 7. Permis : icône claire, et X lance l'étiquette, sur le terrain et
  sans fenêtre ouverte.
- Au DC : trois appels à un seul utilisateur (8C028C80, 8C103CF0, 8C103AEC), et les deux de l'enchaînement d'attaques (8C1EB390, 8C1EBD94).
- Tant que R est tenu (seconde page), X reste au joueur. L'état tombe avec la quête.

## 4. L'image et les mots

**Image.** Au GC, F8EE décompresse une texture et la donne aux panneaux de la ville (objet 0x1A, `TObjSinBoard`). Le DC a le même panneau, et un
chargeur qui lit l'image sur la carte mémoire (8C22B17C). F8EF remplit les mêmes variables depuis le script. Le jeu libère la texture en quittant
la ville (8C22AFA8). L'image de q211 : 128 × 128, convertie en RGB565 VQ, 6 160 octets dans le script.

**Mots.** Le GC garde 120 images le dernier message de chaque joueur (8015AE60). Les quêtes ne lisent que celui du joueur local. F8F0 garde le
dernier message envoyé (`chat_send_text`) et emploie la recherche du DC (8C206FF4), celle du capteur de message. Avant, F940 rendait toujours 0 :
q229 et q232 y perdaient leurs feux d'artifice, q203 ses exercices. q216 garde son 0 : un seul mot secret, et sa traduction ne change pas.

**Particules.** Les 512 fiches de `particleentry.dat` employées ici sont identiques au GC et au DC. Restent hors du DC les genres 0x215 et
0x235, dans la table de zone du GC (un des feux d'artifice de q229 et q232, 10 émissions sur 94 et 297). Les quêtes déjà servies gardent F8F3 retiré : q222 (34), q494 (21), q237 (8), q239 (4), q219 (3).

**Affiches.** Les 18 `TObjSinBoard` du Labo étaient retirés avec les objets inconnus ; gardés pour q211.

**Voiles de couleur (F92D), toujours retirés** : q232 (37 : éclairs et nuit), q203, q230, q236, q229, q211. Perte visible d'ambiance, à trancher (§6).

## 5. Le joueur local en ligne

Le traducteur fige `get_client_id` à 0, un reste du hors ligne. À plusieurs, les empilements de ce registre visent alors le joueur 0 : la console B
donne ses mésètas à A, ou pose le départ de A. Dans les neuf quêtes (`LIVE_CLIENT`), le registre est lu à l'exécution (F8D8, F8D9, F8DA, F8D5).

**Le défaut reste dans des quêtes déjà servies**, vu au code, non mesuré en jeu. Nombre d'empilements par quête : `../scratch/p446/client.py`.
Exemples : `set_player_start_position` (q216 6, q222 52, q494 66, q141 8, q220 9), `disable_movement1` (toutes celles du Labo). Les corriger
change leur traduction, donc l'image : décision de la coordination.

## 6. Placements, et ce qui reste à trancher

- PNJ du Labo : 0x1F, 0x25, 0x27, 0x28 existent au DC. 0xF7 → 0x01 et 0xD3 → 0x05, comme dans les autres salles.
- Objet 0x12 (`TObjQuestCol`) ajouté à la table de la zone 0x12 (q235, q236). Objet 0x152 → caisse, comme 0x2B0 (q087).
- q230 : Barba Ray à l'étage 6, Gol Dragon à l'étage 7. q236 : deux étages de Tour. q087 : l'étage 15 passe à 0x10.

| Quête | Ce qui manque | Options |
|---|---|---|
| q207 « Pioneer Halloween » | trois pâtissières (PNJ 0xFD) dans la jungle, étages 7 et 9 : la zone 0x12 n'a pas de PNJ à modèle | a) porter un PNJ à modèle (environ 0,5 à 1 Ko, et la mémoire du modèle dans la jungle, à mesurer) ; b) PNJ invisible 0x33, déjà là : elles parlent, on ne les voit pas ; c) ne pas servir |
| q127 « Sugoroku » | 25 PNJ qui prennent le modèle d'un ennemi de la Forêt (0x33) : 16 Rappies dont 2 rares, 3 Boomas, 1 Gigobooma, 3 loups, 2 autres | a) porter ce PNJ avec les modèles de la Forêt (environ 1 Ko) ; b) des Rappies partout (0x45, présent au DC) ; c) ne pas servir |
| q202 | télécharge un jeu GBA | ne pas servir |
| q232, q230… | voiles de couleur F92D | a) laisser retirés, comme dans les quêtes déjà servies ; b) porter F92D (coût à mesurer) |


## 7. Essais en jeu (Flycast, image i446f, serveur d'essai local)

Banc `quete453.py` : prendre la quête, charger chaque étage du script, y marcher, revenir, parler à la fin. Il ne vainc pas les monstres et ne
finit pas l'histoire. **Aucun essai sur console.** Aucun refus de `syMalloc` dans aucun essai.

| Quête | 1 console | 2 consoles | Tas libre au pire |
|---|---|---|---|
| q087 | réussi | réussi | 136 032 |
| q203 | réussi | réussi | 399 200 |
| q211 | réussi | réussi | 158 656 |
| q229 | réussi | réussi | 508 992 |
| q230 | réussi (voir plus bas) | une seule personne, par son en-tête | 398 816 |
| q232 | réussi | réussi | 490 400 |
| q235 | réussi | réussi | 227 200 |
| q236 | réussi | réussi | 1 050 944 |
| q488 (Labo seul, aucun étage) | réussi | réussi | 1 122 656 |

- **Vu à l'écran** (`opcodes446.py`) : le bouton X de q235 (icône, champ, retour à l'attaque), les affiches de q211, les feux d'artifice de q229
  à une et deux consoles.
- **q230.** Les scènes du Labo se jouent : rencontre, exposé du Chef, puis Break et Orland suivent le joueur au Temple (étage 2). Le banc change
  d'étage lui-même, sans les téléporteurs du script : les compagnons restent derrière et le script déclare la mission perdue. Pour voir les
  étages 3 à 7, le banc suspend donc ce fil de surveillance, en mémoire seulement. Les compagnons au-delà de l'étage 2, leurs scènes et la fin
  de l'histoire **n'ont pas été vus**.
- **q235 à deux** : un premier essai raté. Le banc n'attendait pas la fin de l'exposé du Chef au retour ; réussi avec plus d'attente.

**Après la fusion de la phase 465.** Les deux phases avaient pris l'entrée F8EA. La 465, déjà dans master, la garde ; `sincos` passe en F8F2.
Le doc, numéroté 607 puis 610 en route, est le 612. `qexit` de q203, q211, q229, q230, q232 et q488 devient F8EA (sortie de quête, doc 609).

## 8. Volume du TA et mémoire, à un joueur

Règle de l'utilisateur pour les quêtes (2026-12-28) : mémoire (creux d'au moins 65 536, 0 refus) et TA sous 0,9 avec **un joueur et les PNJ**.
À quatre joueurs, la mesure est indicative ; elle n'a pas été faite pour ces quêtes. Le jeu libre et les boss gardent leur règle.

Mesure : `quete453.py --ta` (sonde de `ta340.py`, 32 Mo). À chaque étage, déclencheurs, monstres, objets et centres des salles, huit directions
par point. Les monstres ne sont pas tués. Les étages d'arène sont vus au début du combat seulement.

| Quête | Pire TA | Où | Tas libre au pire |
|---|---:|---|---:|
| q087 | 0,76 | Labo | 136 032 |
| q203 | 0,569 | étage 3 | 401 120 |
| q211 | 0,813 | Labo | 158 656 |
| q229 | 0,684 | Labo | 508 992 |
| q230 | 0,674 | étage 5 | 397 152 |
| q232 | 0,684 | Labo | 490 400 |
| q235 | 0,697 | étage 10 | 227 200 |
| q236 | 0,548 | Labo | 1 050 944 |
| q488 | 0,81 | Labo | 1 122 688 |

- **Arène d'Olga Flow (q087, étage 13).** Le banc trouvait 1,04 dans la salle 2, où il posait le joueur avant le combat. En jeu, on n'y va
  qu'après la forme 1, et le tube est alors détruit (doc 313). Mesurée en combat, à quatre, depuis le centre de cette salle : 0,665 (doc 543).
  Le banc écarte donc ces points.
- La scène du départ doit être finie avant de mesurer le Labo : pendant les bandes noires, le volume lu (0,04) ne vaut rien.
