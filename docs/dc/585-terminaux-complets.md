# 585 — Terminaux complets des quêtes du Labo (phase 379)

_2026-12-27. Suite du doc [583](583-suites-377.md) §3. Outil : `tools/dc/terminaux379.py`, branché dans `zone217.py`._

## 1. Résultat

- Les terminaux de **15 quêtes du Labo** répondent comme au GC : q421, q422, q424 à q427, q429 à q437. Textes, journaux, menus « Enemy data » et « Field data », « Disconnect VR link ».
- Les autres quêtes sont identiques à l'octet (q423, q428 et q438 au Labo ; toutes celles hors du Labo). Un test le garde.
- La demande parlait de 16 quêtes : la seizième, q087, n'est pas dans nos images et n'est pas servie.
- **Défaut trouvé en route** : dans les arènes de Barba Ray, Gol Dragon et Gal Gryphon, aucun terminal ne pouvait exister, son modèle n'étant pas chargé. Corrigé (§4).

## 2. Ce que fait le GC

Une capsule (0x229) dont `param5` est hors de 100 à 999, un terminal (0x8B) dont `param6` vaut 1 et une sphère (0x2B8, 0x15) dont `param5` est positif lancent une étiquette du script de **zone**,
pas de la quête. C'est vrai même si la quête a une étiquette du même numéro (q424, q429).

Script choisi par la zone (PsoV3.dol, fonction 801F6504, table 804C8A30) :

| Script | Zones GC |
|---|---|
| `map_ruin` | Temple 0x13, 0x14 ; Barba Ray 0x20 |
| `map_space` | Vaisseau 0x15, 0x16 ; Gol Dragon 0x21 |
| `map_jungle` | 0x17 à 0x1B ; Gal Gryphon 0x1E |
| `map_seabed` | 0x1C, 0x1D ; Olga Flow 0x1F |
| aucun | Côte de nuit, Tour |

La zone se lit dans la variante de carte, pas dans l'étage : l'étage 12 de q437 est aux Fonds marins.

En Ultime, le GC prend un second jeu de scripts. Jungle et Fonds marins : les mêmes octets. Temple et Vaisseau : les noms des monstres changent. La phase 379 gardait partout
la version normale. **Corrigé en phase 466** : ces deux zones ont aussi les textes d'Ultime (doc [610](610-ultimate-terminaux-ecran-episode.md)).

## 3. La copie

À la construction, l'outil lit le script de zone sur le disque GC, le traduit (`quest216`), puis ajoute à la fin de la quête le seul code atteint par ses objets.
- **Étiquettes** : neuves, après la dernière de la quête ; un numéro déjà cité par un placement est sauté.
- **Registres** : renommés vers des registres que la quête ne nomme pas (marge de 8, hors r0 à r9 et r240 à r255). Les quatre de `particle_id` restent de suite. Chaque terminal recharge les siens en commençant.
- **Drapeaux posés** : tous entre 0x191 et 0x1D6, libres au DC (doc 315a). Les bits de progression du GC sont lus seulement.
- **Capsule à interrupteur** : chez nous le terminal est toujours visible. Il ne répond qu'une fois l'interrupteur mis (`read_switch` en tête). Au GC, la capsule reste fermée.
- Opcode hors liste, étiquette absente, registres épuisés : la construction s'arrête.
- q424 a une capsule posée sur la sphère de fin, étiquette 2000, absente du script de zone : muette, comme au GC.
- La relecture de l'image (`check_one`) refait la même copie et compare.

| Quêtes | Script | Code ajouté |
|---|---|---:|
| q421, q422, q424 | `map_ruin` | 10 315 à 10 647 octets |
| q425 (arène) | `map_ruin` | 8 388 |
| q426, q427, q429 | `map_space` | 9 377 à 9 695 |
| q430 (arène) | `map_space` | 7 665 |
| q431 à q434 | `map_jungle` | 13 432 à 14 481 |
| q435 (arène) | `map_jungle` | 10 980 |
| q436, q437 | `map_seabed` | 13 080 à 13 214 |

## 4. Terminal des arènes

`TObjComputer` se retire de lui-même si son modèle n'est pas chargé. Les trois arènes ne le chargeaient pas.
Une ligne de plus dans leur table de ressources (`zone168.cpp`, `arena173.cpp`, `arena174.cpp`), avec les fonctions d'origine 8C086184 et 8C0861E0.
- Extension : 24 octets de plus (8 par table), pris dans l'alignement ; la taille chargée ne change pas, 451 520 octets.
- L'archive de ces arènes n'a pas le modèle : l'objet existait, répondait, mais restait **invisible**. `fe_obj_tanmatu02.bml` et `fe_obj_computer.pvm` du disque DC sont donc fournis à part
  (`zone163.DC_FILES`), soit 2 fichiers de plus dans `/PSO/EP2` (438, 446 au plus).
- Le terminal est dans la salle 1, comme la sortie : il n'apparaît qu'**après** le boss.
- Le modèle est maintenant chargé dans ces arènes en jeu libre aussi, où rien ne l'emploie.

## 5. Essais en jeu

Banc `tests/jeu/terminaux379.py`, une console en ligne, quête servie par newserv.
- **57 terminaux sur 57** ouvrent leur texte ou leur menu, finissent, et laissent le joueur libre.
- Les 25 capsules à interrupteur restent muettes tant qu'il n'est pas mis.
- **« Disconnect VR link »** : 8 quêtes sur 8 (Temple, Vaisseau et leurs arènes). Le joueur arrive au Labo, la quête continue. De retour à l'étage, les monstres à vaincre et les registres de
  réussite et d'échec sont les mêmes, et le terminal répond encore. Ces essais sont faits par le premier joueur, seul (la suite : §5 bis). La Jungle et les Fonds marins n'ont pas ce choix, comme au GC.
- q431, étage 7 : deux passes sur quatre, le banc n'a pas trouvé de place debout près du terminal ; aux deux autres il a répondu. C'est le placement du banc, pas le terminal.
- q424 et q429, dont la capsule faisait un blocage avant la 377 : aucun blocage.

L'interrupteur est mis en mémoire par le banc, et le boss marqué vaincu avant l'entrée dans l'arène. Le joueur est posé debout près du terminal, puis appuie sur A.

Leçon : trois versions du banc ont accusé à tort des terminaux qui marchaient (objet recréé par le jeu, joueur renvoyé faute de sol). La photo a tranché, et a aussi montré le terminal invisible que
le banc disait bon.

## 5 bis. À deux, après de vrais combats

2026-12-28. Banc `tests/jeu/terminaux2_379.py`, image refaite depuis master 42b4caa (phases 458 et 464 comprises), serveur de réunion.
- **q421, étage 1** : 44 monstres vaincus à deux, le terminal ouvert par les deux en même temps, puis A choisit « Disconnect ». Pendant qu'il est au Labo, B continue (74).
  A revient : mêmes monstres vaincus sur les deux consoles. Étage vidé (118 sur 118), vraie fin de la quête sur les deux.
- **q425, étage 14** : Barba Ray battu à deux pour de vrai, terminal, « Disconnect » de A et retour.
- **Seul le premier joueur pouvait partir** (corrigé par la phase 380, §5 ter). B confirmait, lit « The VR link will be disconnected », et reste sur place. Cause : le script du GC appelle `go_floor` (F828) avec le joueur 0 en dur, et l'opcode
  n'agit que si ce numéro est celui du joueur local. Le gestionnaire du GC (PsoV3.dol, 801EDAA4) fait le même contrôle : **défaut d'origine**, lu dans le code, pas joué au GC. 
  B marche ensuite, le terminal répond encore, les consoles restent d'accord.
- **TA**, q425 à quatre, équipe lourde : 0,466 au plus pendant le combat, 0,401 devant le terminal (huit directions, quatre joueurs). Règle : 0,9. Gol Dragon 0,85 et Gal Gryphon 0,64 (phase 466, doc [610](610-ultimate-terminaux-ecran-episode.md)).

## 5 ter. « Disconnect VR link » pour tous (phase 380)

**Écart voulu avec le GC**, décision de l'utilisateur du 2026-12-28.
- `terminaux379.attach` ajoute `get_client_id` (E6) juste avant `go_floor` (F828). E6 lit la variable même que F828 compare (8C428D48) : l'ordre vise toujours le joueur local.
- **Deux octets** par quête, dans 8 quêtes : q421, q422, q424 à q427, q429, q430. Vérifié sur les fichiers servis : le reste du code est identique, les étiquettes d'après sont décalées de 2.
  Dans l'image, seuls les scripts de ces 8 quêtes changent ; sur le serveur, 8 fichiers `.bind`, aucune carte. Les sept autres quêtes à terminaux sont identiques à l'octet.
- En jeu, à deux (`terminaux2_379.py`) : q421 étage 1 et q425 étage 14 (Barba Ray battu). A part et revient, puis B part et revient ; A part, puis B part sans lui. Monstres vaincus gardés et reçus,
  consoles d'accord, q421 finie sur les deux. Creux du tas : 690 432 et 1 187 840, 0 refus. Joueurs 3 et 4 : essayés en phase 466 (doc [610](610-ultimate-terminaux-ecran-episode.md)).
- Reste : l'effet lumineux du départ (`particle_id`, CD) vise encore le joueur 0, écrit en dur dans l'opcode. Quand B part, son écran le montre donc sur A ; si A n'est pas là, le jeu saute l'effet.

## 6. Mémoire

Règle du doc [542](542-charge-memoire.md) : creux du tas d'au moins 65 536, plus grand bloc d'au moins 32 768, 0 refus. Banc `quete453.py`, deux consoles ; « arrivée » : B rejoint en cours de quête.

| Quête | Arrivée | Creux avant (378) | Creux maintenant | Plus grand bloc |
|---|---|---:|---:|---:|
| q421 | oui | 704 832 | 691 968 | 686 752 |
| q422 | oui | 676 736 | 663 968 | 663 776 |
| q424 | non | — | 655 008 | 655 008 |
| q425 | oui | 616 704 | 606 112 | 605 856 |
| q426 | oui | 455 040 | 443 104 | 443 008 |
| q427 | non | — | 452 128 | 452 128 |
| q429 | non | — | 396 640 | 396 640 |
| q430 | oui | 359 552 | 349 696 | 348 768 |
| q431 | oui | 194 528 | 177 664 | 177 600 |
| q432 | oui | 133 792 | 118 016 | 117 056 |
| q433 | oui | 485 568 | 469 600 | 469 600 |
| q434 | oui | 1 017 600 | 1 001 088 | 993 376 |
| q435 | oui | 128 064 | 114 848 | 113 888 |
| q436 | oui | 189 024 | 173 440 | 172 512 |
| q437 | non | — | 117 120 | 117 088 |

0 refus, 0 « Ignored error ». Coût : 10 à 17 Ko par quête, tant qu'elle est chargée. Les quatre quêtes non joignables n'ont pas de mesure d'avant comparable.

À quatre, arrivées pendant le combat puis départ du chef (`joindre378.py`), les deux quêtes joignables les plus justes :

| Quête | Étage | Creux avant | Creux maintenant | Plus grand bloc |
|---|---:|---:|---:|---:|
| q435 | 7 | 114 784 | 101 952 | 97 344 |
| q432 | 7 | 120 160 | 104 480 | 82 784 |

## 7. Pas fait

- Comparaison à l'écran avec un vrai terminal du GC : les règles viennent du code et des fichiers.
- q437 à quatre : elle reste non joignable (doc [584](584-quetes-joignables.md)) ; pas mesurée à quatre avec ce code.
- Console et modem réels.
