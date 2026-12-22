# 433 — q216, q239 dans l'image ; q494 pas encore (phase 313)

_2026-12-22. Suite des phases 320 à 322 (docs 440 à 442 : traduction seule). Code : `tools/dc/quest320.py` (branché),
`tools/dc/npc313.py` et `ext/npc313/` (Rappy PNJ), `ext/npc280/npc280.cpp` (PNJ 0x33 aussi en jungle), `tools/dc/npc280.py`
(tables), `tools/dc/zone249.py`. Tests : `tests/test_npc313.py`. Scripts d'étude et d'essai hors dépôt : `../scratch/p313/`.
Quêtes : copie locale de newserv (accord du 2026-12-21), jamais commitées._

## 1. En bref

| Quête | Dans l'image | Vu dans Flycast |
|---|---|---|
| q216 « Singing by the beach » | oui, rang 38 du menu | menu, offre, Labo et ses PNJ parlants ; Côte (9) : 18 Rappys PNJ ; Côte de nuit (16) : 15 Rappys, visibles |
| q239 « Beach Laughter » | oui, rang 39 | menu, offre, scène du Labo (gouverneur, secrétaire) ; Montagne (5, 8) : PNJ 0x33 créés par vagues ; Côte de nuit (16) |
| q494 « MAXIMUM ATTACK 2 Ver2 » | **non** | — (§4) |

Le Labo (18 quêtes) et q201 sont identiques à l'octet près : 123 fichiers comparés entre l'image de master (7cea5d0) et
celle de la phase (`../scratch/p313/cmp.py`), aucun écart. Les fichiers changés : les cinq `QTOFFTITLELIST_*.REL` (deux
entrées de plus), `DP_ADDRESS.JPN` (extension) et `ZONE168_CODE.BIN` (module : adresses de l'extension).

## 2. Les blocages et leur remède

| Quête | Blocage (doc 440 à 442) | Cause | Remède |
|---|---|---|---|
| q216, q239 | PNJ 0x45 `TObjNpcLappy` | absent de la table de création de la zone 0x12 ; son modèle (celui du Rag Rappy) n'est pas dans l'archive des jungles | §3 |
| q239 | PNJ 0x33 en Montagne | la phase 280 ne charge le PNJ qu'en variante 27 | même règle que le Rappy : en quête, variantes 0 à 5, et 27 |
| q216 | objet 0x24 `TOSwitchAttack` (étages 9, 16) | hors des règles du jeu libre | gardé : déjà dans la table d'objets de la zone 0x12 (copie du Temple de duel 2, 8C263DD8), sans ressource |
| q216 | 0x85 `TKomorebi`, 0x220 `TObjFish`, 0x01 `TObjParticle` | décor ; 0x220 n'existe qu'au GC ; numéros de particule du GC non vérifiés au DC | retirés avant les règles (`zone217.SKIPPED`) |
| q494 | 0x0C `TOMineIcon03`, 0x8B `TObjComputer` au Temple | hors des règles du Temple | gardés (§4 : la quête bloque plus loin) |

Toutes ces règles ne valent que le temps d'une quête de la phase 320 (`quest320.patched`, classe `Rules313`) : le Labo et q201
n'en voient rien (test `test_patched_restaure`).

## 3. Rappy PNJ (0x45)

- Le DC a la classe : fabrique 8C15DE84 (table des ennemis de la Forêt, zones 1 et 2). Son constructeur prend
  `TObjEneLappy_model`, chargé par `TObjEneLappy_load_assets` (8C05028C) ; la Forêt n'a pas d'autre ressource pour lui.
- `ext/npc313` : `ext313_npc_lappy_create` appelle la fabrique du jeu ; la paire de ressources appelle celles du Rag Rappy. Actif
  en quête (`is_in_quest`, 8C4ED300) dans les variantes 0 à 5 (jungles), et toujours dans la Côte de nuit (27). Ailleurs, la
  fabrique ne crée rien.
- Fichiers : le jeu cherche un fichier dans l'archive GSL ouverte, puis seul sur le disque. Ceux de l'Ultimate
  (`BM_ENE_LAPPY_AP.BML`, `RE3_B_LAPPY_BASE_NIJI.PVM`) sont déjà seuls sur le disque. Les deux autres ne sont que dans
  `GSL_FOREST01/02.GSL` : `npc313.files` les recopie seuls (`BM_ENE_LAPPY.BML` 87 168 octets, `RE3_B_LAPPY_BASE_AO.PVM`
  19 104 octets). L'image les range dans `/PSO/EP2/`, comme les autres fichiers ajoutés ; le jeu les y trouve (Rappys vus).
- Tables : `npc280.tables` prend l'entrée et la paire en paramètres ; une entrée de création et une paire de plus.
- Sons du Rappy : non remappés (les PNJ chantent dans la quête ; à écouter, TODO-essais).

## 4. q494 : pas dans l'image

En forçant le premier blocage hors image (`../scratch/p313/essai494.py`), la suite apparaît :
- **Aucun départ** (`TObjPlayerSet`) aux étages 2, 3, 5, 6, 7, 8 et 9 : le script place le joueur
  (`set_player_start_position`, 70 fois). La chaîne exige un départ (`zone190.convert`). Le DC sans départ : non étudié.
- Objets hors règles : 0xDE `TODummyKeyCave01` (Vaisseau, étage 3), 0x20F `TOTrapChainSawDamage` (CCA, 5),
  0x225 et 0x226 `TOMekaFish00/01` (Fonds marins, 10).
- Téléporteur des Fonds marins vers l'étage 0x11 (Tour) : la chaîne ne connaît pas l'étage 17 (`zone190.READY`).
- Ennemis : 141 fiches au Temple β (2), 176 au Vaisseau α (3), 128 à la Montagne (8, dont 108 Gibbons). Tas non mesuré :
  la quête n'entre pas dans l'image.

Proposition, une phase à part : (1) départs pris dans les placements du jeu libre de la même carte, ou un départ posé à la
position du premier `set_player_start_position` de l'étage ; (2) 0xDE, 0x225, 0x226 retirés (décor, clé factice),
0x20F gardé si le DC l'a (sinon retiré) ; (3) étage 17 ajouté aux destinations ; (4) image, puis tas mesuré dans Flycast
étage par étage (Montagne d'abord).

Phase 314 (doc 434) : remèdes faits, q494 se charge à ses neuf étages ; hors image (15 Ko de tas à la Jungle Est).

## 5. Mémoire et place

- Extension : 8CF80000 + 345 280 octets chargés + bss 39 040 = 384 320 sur 523 264 (marge 138 944). Avant (master) :
  343 648 + 38 752 = 382 400. Coût : 1 920 octets (opcodes F8C5..F8D6 de `ext/quest320`, `npc313.cpp`, deux entrées de table).
- Mots du jeu : aucun de plus que ceux de `ext/quest320` (36 mots de la table des opcodes, phase 320).
- Disque : q216 `.dat` 18 544, `.bin` 65 944 par langue ; q239 `.dat` 21 128, `.bin` 37 836 ; Rappy 106 272.
- Tas en jeu : le modèle du Rappy (fichier de 87 168 octets) se charge dans les jungles en quête, même sans Rappy. 29 PNJ 0x33
  par étage de Montagne (q239) : environ 33 Ko d'obj_heap.
- Image : contrôle OK ; piste 3 sha1 `85694e40f59270d91ce4820ce69daf1ee41302b0`.

## 6. Essais dans Flycast (2026-12-22, écrans :154 et :155)

Banc : `../scratch/p313/fly/quete.py` (guichet de la guilde du Labo, liste, offre, Labo, PNJ parlants, puis étages forcés
comme `go_floor`).

| Geste | Vu |
|---|---|
| Liste du guichet | « Dream Messenger », « Singing by the beach », « Beach Laughter », puis « Download Quest » |
| q216 acceptée | « Rappies are throwing a party! Please come join… » ; Labo rechargé, 10 PNJ parlants ; « I haven't celebrated like this in years. » |
| q216, étage 9 (Côte, 5) | 18 `TObjNpcLappy`, 38 objets (rochers, caisses, `TOJungleDesign`, terminal) |
| q216, étage 16 (Côte de nuit, 27) | 15 `TObjNpcLappy`, 48 objets ; Rappys visibles sur la plage |
| q239 acceptée | « Quest: Give life to the Rappys! » ; scène du Labo : « Take extra care not to drop your guard. », « It seems enemies are gathering in the Seaside Area. » |
| q239, étages 5 et 8 (Montagne, 0) | carte chargée ; scène de caméra ; les 29 PNJ 0x33 et le Rappy arrivent par vagues (§6.1) |
| q239, étage 16 | Côte de nuit, 34 objets ; sans ennemi (q239 n'en a que par vagues) |

Pas de plantage. Pas vu : les quêtes jouées jusqu'au bout ; les sons des Rappys ; les PNJ 0x33 restent invisibles (phase 280).

### 6.1 Vagues de q239 (étage 5)

Essai long (`p313-q239b`), relevé toutes les 300 images après l'arrivée (ennemis, PNJ 0x33, Rappys) :
300 à 1200 : 1, 1, 0 ; 1500 : 2, 2, 0 ; 2100 : 19, 18, 1 ; 3000 : 30, 29, 1. Les quatre vagues de la salle 4 arrivent
(délais 960, 1260, 1710 du `.evt`) : les 29 PNJ 0x33 et le Rappy de la Montagne sont créés. La scène de caméra de la quête
tourne pendant ce temps (bandes noires, vues de la falaise et de la mer). Pas de plantage.
