# 248 — Interface de PSO Ep1&2 GC portée par l'extension (phase 143, I1 et I2)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

_2026-12-12. Spec : `specs/142-ui-1/`. Sources GC : `docs/03-code-gc-dc.md` §5,
`06-appariement-gc-dc.md` §6, `analysis/gc-dc-match.tsv`, `gc-dc-fields.tsv`, C décompilé GC (hors dépôt).
Extension : decomp/docs/247. Brouillon : `pso/scratch/p143/`._

Niveaux : **mesuré** = lu dans le code (GC : `PsoV3.dol` par l'export Ghidra et les données du DOL ;
DC : preuves, image), ou sorti des outils ; **supposé** = non vu en jeu. Aucun code GC n'est recopié :
les sources de `ext/ui143/` sont réécrites d'après la logique, avec les noms et champs DC.

## En bref

- **I1, `TWindowPartyStatus`** (mesuré) : ce n'est pas un statut « détaillé ». C'est la fenêtre de
  coéquipier du HUD, la même que `TWindowSimpleStatus` du DC (même contenu, même tâche). La GC a renommé
  la classe parce que son `TWindowSimpleStatus` sert au joueur local en écran partagé. Ce qui change :
  la disposition (cadre de 114 × 46, nom en bas, pas de 55) et le nom, caché tant que le coéquipier
  charge son modèle. Les deux sont portés.
- **I1, `TWindowMenuTeamStatus`** (mesuré) : c'est la liste des parties du salon (« Information
  Counter »), déjà sur DC (8C01976C `TLobby_on_recv_game_list`). La GC ajoute une troisième valeur
  d'icône (bit 0x80) dessinée avec sa texture `InfoIcon.gvm`. Rien de visible à porter.
- **I2** (mesuré) : les trois classes existent pour du contenu absent du DC.
  `TWindowMessageScroll` : un opcode de quête GC. `TWindowMessageYesNo` : défi GC, symbol chat GC,
  échange. `TWindowCost` : boutiques, à partir de trois joueurs en écran partagé. Elles sont portées
  telles quelles, et branchées sur DC par deux usages choisis : une démonstration à l'écran titre
  (défilement puis question) et le prix de l'article dans la boutique d'outils.
- **Extension** : `ext/ui143/` (4 sources, 3 424 octets + 32 de `.bss`, 8 mots de branchement).
  Quatre manifestes : `party.json`, `demo.json`, `cost.json` (chacun seul) et `ext.json` (les trois).
  `tools/dc/extension.py` accepte désormais `include` et un mot à valeur brute ; `ext/demo142` se lie
  toujours (paquet identique, sha1 `9737a99b…`).
- **CDI** (hors dépôt) : `pso/scratch/p143/PSOV2_EP_ui143.cdi`, sha1
  `d5cb84615c1575a1c6c1fcb5286d49fa082453d6`. La démonstration de la phase 142 n'y est pas (retirée).

## 1. Méthode

- Fonctions GC trouvées par `analysis/gc-vtables.tsv` (ctor, dtor, slots) et `gc-ui-fonctions.tsv`,
  lues dans le C GC régénéré (`decomp/build/decomp/` de `pso-v2-ep2`) où les fonctions appariées portent le nom
  DC (`dc_…`). Appelants trouvés par recherche dans ce C.
- Données GC (définitions de fenêtres, tables) lues dans le DOL par `pso/scratch/p143/gcdump.py` ;
  données DC par `dcdump.py` et `refs.py` (même dossier) sur le relink A.
- Décalages : `TObject` GC = DC − 4 ; `TWindowBase` GC = DC − 8 à partir de +0x24 (la GC ajoute le
  joueur propriétaire, un `s16`, en +0x20) ; `TWindowMessage` et `TWindowMenu` GC = DC − 0x10. Le joueur :
  GC +0xCFC = DC +0xBC4 `pending_part_loads` (confiance haute de `gc-dc-fields.tsv`).
- Correction d'une ligne de la table des champs : `TWindowMessage` GC +0x7C est le tableau des entrées
  (`line_entries`, DC +0x90) et GC +0x80 est `text_cursor_y` (DC +0x8C) ; la table donnait +0x80 → +0x90
  (« déduite »). Lu dans le constructeur GC 80269744 (mesuré).

## 2. I1 — fenêtres d'équipe

### 2.1 Comportement GC (mesuré)

| Élément | GC | DC (`TWindowSimpleStatus`) |
|---|---|---|
| Création | 3 fenêtres par le ctor de `TWindowCtrl` (8024BB50), coéquipier (local + i + 1) & 3, en mode 1 joueur et hors salon | 3 fenêtres par 8C0DCD10, même règle |
| Constructeur | 8030B69C : ctor de `TWindowSimpleStatus` avec la définition 804E8710 et la position 0xAB de la table de disposition 8044FC00 (30, 116) | 8C0E35F8 : définition 8C313274 (8, 103) |
| Cadre | 114 × 46, parties 804E8658 | 125 × 59, parties 8C3131BC |
| Tâche (slot 1, 8030B5D0) | nom ; PV (jauge, tremblement 4 images si les PV baissent, vert ou jaune sous 20 %) ; niveau ; marque de chaîne ; icônes de chaîne et d'état ; ouverture, rectangle, parties ; tremblement | 8C0E36EC : même suite |
| Nom | caché si pas de joueur, pas de nom, ou modèle en chargement (+0xCFC GC) ; sinon montré, rouge ou couleur du nom | posé si le joueur existe ; jamais caché |
| Rendu (slot 2, 8030B580) | plaque texturée 114 × 46 au coin de la fenêtre (texture HUD GC, UV (0, 0,703)-(0,445, 0,883)), puis parties | plaque 107 × 33 en (9, 13), UV (0,582, 0,871)-(1, 1) de 8C480900 |
| Empilement (8024B6C8) | y = 116 puis + 55 ; mêmes conditions de fermeture (menu, blocages, PNJ, PK) | 8C0DD37C : y = 103 puis + 43 |

Parties (position dans la fenêtre) :

| Partie | DC | GC |
|---|---|---|
| marque de chaîne (sprite) | (3, 2) | (7, 7) |
| nom (texte) | (35, 27) | (45, 40) |
| PV (jauge) | (37, 4), longueur 56 | (44, 7), longueur 57 |
| « Lv » (texte) | (37, 11) | (48, 19) |
| niveau (nombre) | (91, 11) | (100, 19) |

Les index des parties diffèrent (GC : niveau 2, jauge 3) ; le portage garde l'ordre DC, que le code
DC lit.

### 2.2 Portage (`ext/ui143/party.cpp`, `party.json`)

| Branchement | Mot | Avant → après |
|---|---|---|
| définition de fenêtre | 8C0E3654 (littéral de 8C0E35F8) | 8C313274 → `ext_party_def` |
| tâche | 8C272D0C (slot 1 de 8C272D00) | 8C0E36EC → `ext_party_run_task` |
| rendu | 8C272D10 (slot 2) | 8C0E37E4 → `ext_party_render` |
| premier y | 8C0DD470 (littéral de 8C0DD37C) | 103.0 → 116.0 |
| pas | 8C0DD49C (littéral de 8C0DD37C) | 43.0 → 55.0 |

- Définition des parties : copie de 8C3131BC dont seules les positions et la longueur de la jauge
  changent (11 mots, vérifié par comparaison).
- Tâche : la tâche DC, puis la règle GC du nom (bit 2 de la partie 1).
- Rendu : `TWindowBase_render` (cadre ordinaire, comme les menus) au lieu de la plaque DC, dessinée
  pour l'ancienne disposition. La plaque GC est dans une texture GC (non portée).
- Les deux littéraux appartiennent à la réserve de 8C0DD37C seule (relu au désassemblage).

## 3. I2 — messages défilants, oui/non, coût

### 3.1 `TWindowMessageScroll` (mesuré)

- Fille de `TWindowMessageQuest`, 0x9C octets GC. Créée par 8035C93C : disposition (position, taille,
  1 ligne), drapeaux de définition 0x23 (fenêtre muette) le temps de la construction.
- Tâche (8035C9A8) : le décalage de défilement avance de la vitesse à chaque image ; les lignes sorties
  sont retirées ; ouverture, rectangle, parties. Quand la fenêtre est ouverte et que le défilement a
  dépassé la dernière ligne, l'entier pointé par l'appelant passe à 1. Pas de délai de ligne ni de
  défilement vers une cible (contrairement à `TWindowMessage`).
- Seul appelant : 801E77B8, gestionnaire de l'entrée 0x234 de la table des opcodes de quête GC
  (804C6E78, paires {décodeur, gestionnaire}). Arguments : x, y, colonnes, lignes, texte, vitesse,
  registre de fin. Opcode F934 si la table commence à l'opcode 0 (supposé). Le DC ne décode que la
  page F8 (table de 512 entrées, decomp/docs/arch/36-quetes.md §14) : **aucun usage DC sans quête GC**.
- Portage : `TWindowMessageScroll_create(pos, taille, &fin)`, `_set_text` (texte posé en bas de la
  fenêtre, drapeaux 0x13), `_set_speed`, tâche `ext_scroll_run_task`. Objet DC de 0xAC (+ vitesse,
  pointeur de fin, référence du propriétaire remise à 0 par le destructeur).

### 3.2 `TWindowMessageYesNo` (mesuré)

- Fille de `TObject` (0x30 GC). Ouverture (802A5040) : un menu d'une ligne (question, entrée copiée,
  validation muette), gelé et sans curseur, à largeur imposée et hauteur selon le texte (80265544) ;
  puis un menu Oui/Non posé à (droite − 111, bas − 10) de la question. Variante sans réponse (802A4FC4).
- Tâche (802A5130) : quand Oui/Non est validé, la question est validée aussi.
- Accès : réponse (−1 sans menu), validé, annulé, curseur, croix seule.
- Appelants GC : téléporteur du défi (80187ABC, curseur sur Non), option de capture du symbol chat
  (802816A8), demande d'échange (802B1248). Sur DC, le défi a son propre code ; les deux autres
  n'existent pas. **Aucun usage DC direct.**
- Portage : `TWindowMessageYesNo_create(parent)`, `_open(largeur, titre, texte, pos)`, `_open_info`,
  accès, `_release` ; marges DC (18 de côté, 26 de haut) pour la largeur imposée.

### 3.3 `TWindowCost` (mesuré)

- Fille de `TWindowMeseta` (0x74 GC) : même fenêtre, étiquette « coût » (texte GC 0x109), valeur posée
  par l'appelant (nombre mis à jour sans défilement), tâche réduite à l'ouverture et aux parties.
- Créée par 803089AC seulement si le nombre de joueurs locaux (805D1044, posé par l'écran
  `TAdSelectGameModeGC`) vaut 3 ou plus ; appelée par trois listes de boutique (outils, équipement,
  vente) avec le prix de l'article sous le curseur. **Jamais créée sur DC** (un seul joueur local).

### 3.4 Prix en boutique (`cost_shop.cpp`, `cost.json`) — écart assumé

La règle GC est levée pour un joueur, dans la liste d'achat d'outils (`TShopItemListWindow`) :

| Branchement | Mot | Avant → après |
|---|---|---|
| destructeur | 8C27D6C0 (slot 0 de 8C27D6B8) | 8C188B08 → `ext_shop_item_list_dtor` |
| `update_state` | 8C27D6D4 (slot 5) | 8C188BA8 → `ext_shop_item_list_update_state` |

- Après l'état d'origine : fenêtre de prix créée en (26, 361), sous la meseta (26, 308, hauteur 53) ;
  prix de l'article sous le curseur (+0x58 + 0x14 v + 0x10) posé quand le curseur change.
- Étiquette « Price » (le texte GC 0x109 n'existe pas sur DC).
- Fermée par le destructeur de la liste ; la fenêtre remet son pointeur à 0 si elle meurt avant.
- Les listes d'équipement et de vente ne sont pas branchées (même mécanisme possible).

### 3.5 Démonstration au titre (`demo.cpp`, `demo.json`)

| Branchement | Mot | Avant → après |
|---|---|---|
| tâche de l'écran titre | 8C26D0E8 (slot 1 de 8C26D0DC) | 8C03F678 → `ext_title_run_task` |

Un objet `TExtDemo143`, enfant de l'écran titre, attend 180 images, ouvre une fenêtre défilante
(140, 96, 360 × 200, vitesse 0,75) avec un texte, puis à la fin la question « Revoir le defilement ? »
(curseur sur Non). Oui relance après 30 images ; Non ou B termine. Pendant la question, la tâche du
titre n'est pas appelée : son menu ne lit pas la manette. L'objet meurt avec l'écran titre.

## 4. Contrôles sans émulateur (mesuré)

- `decomp/tools/relink.sh` : `cf11fa9e…` identique.
- `tools/dc/extension.py ext/ui143/ext.json` : 49 symboles du jeu, aucun manquant ; extension
  8CF80000..8CF80D60 (3 424 octets) + `.bss` ..8CF80D80, hors du tas, sous 8CFFFC00 ; exécutable =
  relink A + 198 octets (réserve, talon, mot d'entrée) ; 8 mots de branchement relus après le talon ;
  aucun en 8C004000..8C008000.
- Chaque manifeste seul se lie (`party` 352 octets, `demo`, `cost`) ; `ext/demo142` donne le même paquet
  qu'en phase 142.
- Désassemblage relu : appels du jeu (this en r4, flottants en fr4/fr5), vtables de l'extension (en-tête
  de deux mots, slots du jeu recopiés), définition des parties (11 mots changés).
- Talon sous `qemu-sh4` : paquet valide, somme fausse, magie fausse : OK. L'essai sortait 0x800 octets
  de la zone copiée : il sort maintenant toute la charge (correction de `stub_selftest`).
- Pas d'essai `qemu-sh4` des fenêtres : tout leur code appelle le jeu (rien de pur à isoler).
- CDI : `DP_ADDRESS.JPN` 4 236 736 octets (2 069 secteurs), `1ST_READ.BIN` 358 786 → 358 788, relus
  identiques.

## 5. Procédure d'essai (T006, utilisateur)

Flycast ou console, `pso/scratch/p143/PSOV2_EP_ui143.cdi`, hors ligne de préférence.

1. **Titre** : attendre ~3 s sans toucher la manette. Une fenêtre s'ouvre au milieu ; un texte
   (« PSO EXT 143 … ») monte lentement de bas en haut et sort par le haut (~10 s). Puis une fenêtre
   « Revoir le defilement ? » avec Oui/Non sous son coin droit, curseur sur Non. Oui : le défilement
   recommence ; Non ou B : tout se ferme et le titre répond de nouveau. Pendant la question, le menu
   du titre ne bouge pas.
2. **Fenêtres d'équipe** : partie hors ligne avec au moins un coéquipier (PNJ exclus : le DC les
   cache), ou en ligne à plusieurs. Les fenêtres des coéquipiers, à gauche sous l'état du joueur, sont
   des cadres ordinaires plus étroits (114 × 46) à partir de y = 116, espacés de 55 ; dans chacune :
   marque de chaîne à gauche, jauge de PV en haut, « Lv » et niveau au milieu, nom en bas. Un joueur
   qui arrive n'a pas de nom tant que son modèle charge.
3. **Boutique d'outils** (Pioneer 2) : acheter. Sous la fenêtre de meseta, une fenêtre « Price » montre
   le prix de l'article sous le curseur ; elle change avec le curseur et se ferme avec la liste.
4. À noter si quelque chose manque : fenêtre absente, cadre ou texte illisible, position. Un vidage
   RAM aide : 8CF80000 doit commencer par le code de `ext_party_run_task`, et les mots du §2.2, §3.4,
   §3.5 doivent valoir les adresses de `ext.map` (`pso/scratch/p143/ext/`).

## 6. Mesuré, supposé, limites

| Point | Niveau |
|---|---|
| Rôle et contenu des classes GC, appelants, conditions | mesuré (lecture du code GC) |
| Opcode F934 pour le défilement | supposé (index 0x234 de la table) |
| Texte `\n` coupé en lignes dans une fenêtre de message | supposé (comme les messages du jeu) |
| Cadres de fenêtre corrects à l'écran titre (texture de cadre chargée) | supposé (les écrans `TAd*` utilisent des menus) |
| Aspect du cadre ordinaire autour des parties d'équipe | supposé |
| Position de la fenêtre de prix sans recouvrement | supposé |
| Destruction : question détruite avec la démonstration, fenêtres sous `window_root` | supposé sûr (même schéma que le jeu) |

- `TWindowMenuTeamStatus` n'est pas porté (texture GC). La plaque GC des coéquipiers non plus.
- Le défilement n'a pas d'opcode DC : un portage de quêtes GC devrait décoder une page F9.
- En ligne, les fenêtres changent l'affichage seulement (aucun paquet) ; la démo est hors partie.

## 7. Fichiers

- `ext/ui143/include/ui143.h` (structures DC, fonctions du jeu), `party.cpp`, `messages.cpp`, `demo.cpp`,
  `cost_shop.cpp` ; manifestes `party.json`, `demo.json`, `cost.json`, `ext.json`.
- `tools/dc/extension.py` : `include`, mot `value`, `@sym` des en-têtes propres, essai du talon sur toute
  la charge.
- Brouillon `pso/scratch/p143/` : `gcdump.py`, `dcdump.py`, `refs.py`, sorties `party/`, `demo/`,
  `cost/`, `ext/` (`report.txt`, `ext.map`, `ext.dis`), CDI et `.sha1`.
