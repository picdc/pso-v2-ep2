# 334 — Phase 216 : traducteur de quêtes GC -> DC, quête 5-1 du Labo

_2026-12-21. Spec : `specs/216-quetes-labo/`. Étude : `pso/scratch/p216/etude-labo.md`, `incertitudes.md` (hors dépôt)._
_Outils : `tools/dc/quest216.py` (traducteur), `tools/dc/zone216.py` (image) ; code : `ext/zone216/` ; tests :
`tests/test_zone216.py`._

## Résultat

5-1 « Test/VR Temple 1 » est au menu du comptoir du Labo, traduite du script GC (q421 de la copie locale de newserv,
données non fiables, accord de l'utilisateur du 2026-12-21). Image complète construite, « contrôle : OK ».
**Pas encore essayée dans Flycast.** Les fichiers construits ne vont que dans l'image.

## Le traducteur (`quest216.py`)

Le `.bin` GC a le même en-tête que celui du DC (0x1D4 octets). Le code diffère : le GC empile ses arguments
(`arg_push*` 0x48..0x4E), le DC les lit en ligne, au format de sa table 8C3235C8 (lue dans l'image : `zone144.op_formats`).

- **Table GC** : 105 opcodes (ceux des 18 quêtes), nom, format en ligne, format empilé. Faits seulement (noms, codes,
  types). Un opcode absent : refus (« inconnu, traduction refusée »). Un opcode connu sans traduction : refus aussi.
- **Empilements** : absorbés, valeurs mises en ligne. `B`/`W` du GC élargis en `L` quand le DC le veut.
- **Registre empilé** : sa valeur doit être connue : `leti` juste avant dans le même bloc, ou registre posé une seule fois
  dans tout le script (`leti`), ou r250 de `get_client_id` (0 hors ligne). Sinon refus.
- **Remplacés** : `fleti` F904 -> `leti` arrondi ; `fleti_fixed_camera` F8D6 -> F1 (registres entiers) ;
  `default_camera_pos2` F8D8 -> F2 ; `chat_box` F930 -> `window_msg` 5A ; `pl_walk` A8 (B -> L, L) ;
  `map_designate_ex` F80D -> C4 + F80D du DC avec la zone et la variante DC (table `GC_AREAS`).
- **Retirés** : `set_episode`, `initial_floor` (le DC prend l'épisode des désignations, phase 148).
- **Neuf** : `get_player_room` F923 -> F8BC (ext/zone216).
- **Ajouté** : drapeau de fin (`END_FIXES`, 5-1 : 0x213, voir plus bas), `gset` avant le `ret` de l'étiquette de réussite.
- Étiquettes gardées par numéro, déplacées avec le code. Relecture finale (`check`) : opcodes connus du DC, étiquettes sur
  des débuts d'instruction, aucun saut vers une étiquette vide.

5-1 : script GC 6 956 octets -> DC 6 981, 553 instructions, 79 étiquettes, 184 empilements absorbés.

État des 18 quêtes (sans image) : traduites 421, 422, 425, 426, 427, 430 (Gol Dragon : renumérotation à faire), 431,
433, 434, 435 ; refusées 423 et 428 (variante 2 du Temple et du Vaisseau, absente), 424 et 429 (`unfreeze_enemies`),
432 (étiquette de réussite absente), 436 et 437 (`particle` B contre LL), 438 (`va_start`).

## Fichiers de la quête

| Fichier | Contenu |
|---|---|
| `/PSO/QUEST/LABO421_<J,E,G,F,S>.BIN` | copies de l'anglais, octet de langue propre (PRS) |
| `/PSO/LABO421_J.DAT` | étage 0 Labo, étage 1 Temple Alpha (variante 9, `map_ruins01_00`) |
| `QTOFFTITLELIST_<l>.REL` | entrée `labo421` après celle de la Tour (zone184), drapeaux -1/-1 (toujours visible) |

- **Labo (étage 0)** : objets de la phase 194. 18 PNJ : les 4 de la quête (talk 150..153, étiquettes 1400..1800 : chef
  0xD1, aide 0xD2, 0xFF, 0xD0) parlent dans le script de la quête (talk 100..999, 8C120DA0) ; les bavards (talk >= 1000)
  sont muets (ils viseraient le script de zone, absent). Elly : 0x07 `FemaleTall` (0x06 est une vieille femme).
- **Temple Alpha (étage 1)** : règles du jeu libre (`zone190.zone_set`). Terminal de fin 0x2B8 `TObjQuestColALock2`
  (aucun type au DC) -> 0x15 `TObjQuestColA` (même étiquette 2000, sans curseur ni collision), ajouté à la table d'objets de
  la zone 0x12 (8C0340DC). Capsules 0x229 retirées (comme en jeu libre). TObjFogCollisionSwitch 0x18 retiré (brouillard,
  absent de la table).
- Texte du menu : celui du GC, sans « Job can be joined while in progress ».

## Drapeau de fin de 5-1

Au GC, 5-1 lit 0x213 sans jamais le poser (les autres posent 0x213 + 2k). Le traducteur ajoute `gset 0x213` à l'étiquette
de réussite (20). Le menu de 5-2 pourra donc demander 0x213 (phase 217).

## Garde des drapeaux 0x42..0x63 (`ext/zone216`)

La quête efface au départ 0x4B, 0x4C, 0x4F, 0x58 (et pose 0x4A), que lisent le téléporteur principal et Olga en jeu libre.

- **Début** : instantané des octets 8..12 de chaque difficulté (masques 3F FF FF FF F0).
- **Fin** : « instantané OU actuel » dans `quest_flags`.
- **Sauvegarde pendant la quête** : 8C177E6C `quest_flags_save_to_char_file` copie `quest_flags` dans la fiche
  (`char_file_part2 + 0x44`) à la fermeture de boutique ou de banque, au menu Quitter, en fin de partie. On vise le mot
  8C177EBC de son pool (`memcpy` 8C12BB60) : la copie d'origine, puis « instantané OU sauvé » dans la copie sauvée
  seulement. Un mot au lieu des trois appels (8C180E9C, 8C181184, 8C181C2C) : le selftest du talon de
  `extension.py` n'accepte que **256 mots**, et l'image en pose maintenant 256 (limite atteinte).
- Rien de plus hors d'une quête, en jeu libre de l'Ep2 (mode 3), ou en ligne (séquence 16 : 8C177E6C n'y copie rien).
- **Avec `ext/progress155`** : mots distincts (lui 8C2F91F0, en ligne seulement). Essai sous qemu des deux ensemble
  (`ext/zone216/avec155.json`) : drapeaux sauvés justes, hors ligne et en ligne.

**Début et fin de quête.** Phase 232 (Lieux, `ext190_quest_hook`, `ext190_prompt_name_hook`) : si la copie de travail de
`zone190.cpp` les a, `zone216.py` les initialise sur `ext216_quest_hook` et `ext216_prompt_name` (posés dès le chargement ;
extension résidente, jamais libérée). Sinon, relais `relais216.cpp` : les mots 8C0E82BC et 8C0E846C de la copie du
manifeste de zone190 les visent (aucun mot de plus). `HOOK232` force l'un ou l'autre. Image de cette phase : sans la 232
(relais), le nom des lignes Ep2 au téléporteur en quête n'y est pas.

## Opcode F8BC `get_player_room`

Entrée libre de la table 8C3235C8 (68 entrées {0, 0} de F8BC à F8FF). Mots 8C3243A8 (décodeur « L B » du jeu, 8C16C928)
et 8C3243AC (`ext216_op_get_player_room`). R[r] = étage courant, R[r+1] = salle (8C032A2C `player_find_room_id`).

## Place

Extension : 8CF80000 + 307 296 octets + bss 29 056 = 336 352 sur 523 264 (**marge 186 912** ; 187 616 après la 215).
Mots posés par le talon : **256**, la limite du selftest de `extension.py` (zone de 0x400 octets) : la prochaine phase qui
ajoute un mot devra l'élargir. `/PSO/EP2` : 265/384. Piste 3 : sha1 `1d0ef7e0d0e902d53a1addb44826604c8c56b0e8`.

## Guide d'essai

1. Au Labo, comptoir de la guilde (salle 10, vers (-100, 15), guichetier 0xFE) : menu des quêtes, ligne
   « 5-1:Test/VR Temple 1 » juste après « Ep.II Control Tower ».
2. Départ dans le bureau du chef. « Skip conversation? » : No -> présentation du chef (pose 0x4A). Parler à l'aide
   (étiquette 1500) : consignes (descendre la pente, à gauche, porte bleue, téléporteur).
3. Temple Alpha : entrer dans la salle 0x29 -> « Eradicate all enemies! » ; salle vidée -> « Find the goal and access the
   terminal ». Terminal (sphère 0x15 vers x 1019.5, z 1876.3, bouton d'action : pas de curseur).
4. Retour au Labo, parler au chef (1400) : « You've passed », puis « Test 1 Cleared! ».

Drapeaux, difficulté Normale (d = 0 ; + 0x80 par difficulté), `quest_flags` 8C4EC1E0 :

| Drapeau | Octet | Bit | Avant | Pendant | Après la fin |
|---|---|---|---|---|---|
| 0x4B, 0x4C, 0x4F (progression Ep2) | 8C4EC1E9 | 0x10, 0x08, 0x01 | ceux du jeu libre | effacés | revenus |
| 0x58 | 8C4EC1EB | 0x80 | idem | effacé | revenu |
| 0x4A | 8C4EC1E9 | 0x20 | | posé (chef) | gardé |
| 0x213 (fin de 5-1) | 8C4EC222 | 0x10 | 0 | | 1 |

Image de cette phase : `ext216_snap` 8CFD21B0 (20 octets), `ext216_snap_on` 8CFD21C4 = 1 pendant la quête, 0 après (adresses
qui changent à chaque construction : `work/reloc/ext/ext.map`).

## Reste

17 quêtes (phases 217 à 219) ; capsules de 5-4 et 6-4 ; gel des ennemis ; `va_*` ; Gol Dragon ; noms Ep2 au téléporteur
après la 232 (crochet prêt) ; brouillard 0x18 ; curseur de verrouillage du terminal.

## Essais dans Flycast (2026-12-21)

Image `zone216.py` sur master 5a6eb1e (chaîne 233 → 231 → 215 → 230, crochets de la 232), « contrôle : OK ».

| Geste | Vu |
|---|---|
| Labo, guichet de la guilde (PNJ en (-13, 0, 209)) | ligne « 5-1:Test/VR Temple 1 » après « Ep.II Control Tower », texte « What is the Lab's top-secret request? » |
| Progression posée en RAM (0x4B, 0x4C, 0x4F, 0x58), puis quête acceptée | Labo rechargé ; arrivée au bureau du chef, « Skip conversation? » ; drapeaux effacés par la quête, instantané pris (0x19, 0x80) |
| Banque ouverte, dépôt, fermeture | la fiche reçoit la banque, mais 8C177E6C n'est **pas** appelé (marqueur intact) : les drapeaux de la fiche ne bougent pas |
| Menu, « Quit Game », oui | 8C177E6C appelé (marqueur écrasé) ; la fiche garde 0x19 / 0x80 alors que la quête les avait effacés |
| Personnage rechargé | progression revenue : 0x19 / 0x80 |
| Seconde partie : « Skip conversation? », non | présentation du chef jouée jusqu'au bout ; 0x4A posé (octet 9 = 0x20) |
| Parler à l'aide (bureau du chef) | « Go down the slope, turn left, and you will… » (texte de la quête) |
| Joueur sorti du bureau par téléport | le script réagit : « Hey, hunter, where do you think you're going? » |

- Correction de l'étude : fermer la banque ne sauve pas les drapeaux de quête (mesuré). « Quitter » le fait.
- Après « quitter », `ext216_snap_on` reste à 1 ; sans effet : l'enrobage demande aussi une quête en cours, et le début de
  la quête suivante reprend un instantané.

Pas vu (le banc ne marche pas à pied d'une salle à l'autre ; un téléport laisse le décor noir) : la quête jouée jusqu'au bout (Temple Alpha, salle 0x29, terminal, « Test 1 Cleared! », drapeau 0x213) ; la fin de
quête normale (`ext216_quest_hook(0)`) ; les noms Ep2 au téléporteur en quête.
- « Skip conversation? » s'affiche sans les choix Oui / Non visibles ; A choisit la première réponse. À revoir (fenêtre de choix
  du DC, opcode de la question).
