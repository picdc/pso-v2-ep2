# 648 — Recompiler l'extension avec le jeu : étude (phase 502)

_2027-01-02. Étude seule : aucun dépôt modifié, rien de construit pour le disque. Essais et scripts : `../scratch/p502/essais/`.
Lu sur `pso-v2-ep2` à fa7393e (phase 499, contient master) et `pso-v2-decomp` master. Mesures d'extension : image i9
(`../scratch/p498/i9-final/work-img/reloc/ext/`). **Mesuré** = compté ou compilé ici ; **estimé** = jugement._

## En bref

- **Non : recompiler l'extension avec le jeu ne règle pas l'alignement.** Le compilateur ne « gère » pas l'alignement : il le suppose.
- mwshc 2.4 n'a **aucun** moyen de lire une donnée mal alignée : `#pragma pack`, `#pragma options align` et l'option `-pack` sont
  sans effet (mesuré). Il émet un `mov.l` sur une adresse impaire sans rien dire (mesuré).
- Sur les sept défauts des phases 484 à 488, **aucun** n'aurait été évité (§1). Le seul vrai défaut d'alignement était dans nos
  **données**, lues par le code d'origine du jeu.
- L'extension utilise déjà des structures : 986 définitions, contre 23 `FIELD` et une centaine de casts. Ses 1 799 décalages
  annotés sont justes (contrôlés ici, 0 écart réel).
- Le code du jeu doit rester identique à l'octet (décision de l'utilisateur). Un exécutable « refait ensemble » serait donc le
  même exécutable, plus la même extension. Le gain possible est dans les **en-têtes**, pas dans le lien.
- **Recommandé à la place**, du moins cher au plus cher : alignement forcé des données à la liaison, accesseurs octet par octet
  pour les tampons, contrôle des décalages dans la suite, puis un **filet à l'exécution** (traitant d'erreur d'adresse) si
  l'utilisateur le veut. Les types partagés sont un chantier de confort, à part.

## 1. Est-ce que cela réglerait l'alignement ?

### 1.1 Ce que fait le compilateur (mesuré, `essais/t2`)

| Source | Code produit par mwshc 2.4, `-O4` |
|---|---|
| `FIELD(p, long, 0x1D)` | `add #29,r4 ; mov.l @r4,r0` : accès 32 bits à une adresse impaire, aucun message |
| `*(const long *)(tampon + i)` | `mov.l @(r0,r4),r0` : idem |
| structure sous `#pragma pack(1)`, `pack(push,1)`, `options align=packed` | **ignoré** : `sizeof` inchangé, champs aux décalages naturels |
| option `-pack` (« align all structures on a one-byte boundary ») | **sans effet** : `sizeof` inchangé |
| `static const unsigned char t[9]`, lu par `*(const long *)t` | section `.rodata` alignée sur **1** ; `mov.l` direct |
| lecture octet par octet écrite à la main (`rd32`) | correct ; 52 octets en ligne (`rd16` : 22) |

Conséquences :

- Un champ de structure est bien aligné **si l'adresse de base l'est**. Le compilateur ne vérifie jamais la base.
- Une table d'octets de l'extension peut tomber à une adresse impaire : `extension.py` reprend l'alignement de la section
  (`.balign {align}`, ligne 166). Dans i9 : 173 sections de données alignées sur 1 ou 2 (`.rodata` 115, `.data` 50, `.bss` 8).
- Il n'existe pas de structure « compacte » avec ce compilateur. La seule lecture sûre d'un tampon est l'accesseur explicite.

### 1.2 Le jeu lui-même (mesuré)

- `symbols/types/*.h` de la décompilation : 10 846 champs annotés, **0 champ de 16 ou 32 bits mal aligné**, commandes réseau
  comprises. Le jeu n'a donc pas de structure compacte : tout accès par un bon décalage sur une base alignée est aligné.
- Le risque ne vient pas des types. Il vient des **bases** : tampon de fichier, table d'octets, pointeur nul ou faux.

### 1.3 Les défauts réels, un par un

| Phase | Défaut | Nature | Évité par une recompilation commune ? |
|---|---|---|---|
| 484 | 7 100 matériaux Ninja mal alignés (gel console) | **données converties**, lues par `njCnkSetMaterial` (SDK, code d'origine) | non |
| 484 | portes des Fonds marins, drapeau 0x10 absent | données : objet lu à l'adresse 0 | non |
| 484 | textures de l'anneau de soin et du piège | fichier absent : adresse nulle | non |
| 484 | animations des PNJ de quête | appel oublié : table lue à 0 | non |
| 486 | cache d'instructions | règle du SH-4, assembleur | non |
| 487 | table d'ItemDLL lue au mot +0 au lieu de +4 | mauvais mot d'un fichier chargé, typé `void *` dans la décompilation | non : il n'y a pas de type à partager |
| 488 | expérience lue à l'adresse 0x1C | pointeur nul | non |

- **0 sur 7.** Un seul est un défaut d'alignement, et le code fautif est celui de SEGA : le recompiler le laisse identique.
- Ce qui les a trouvés : le Flycast strict (doc 630). Ce qui aurait évité le premier : le contrôle des données (`alignement.py`).
- Le gel de la phase 500 (i8, inventaire, joueur paralysé) n'est pas encore expliqué. Sa cause dira dans quelle ligne il tombe.

### 1.4 Où une recompilation aiderait quand même

- Un `FIELD` ou un cast avec un **décalage faux** : une structure partagée l'éviterait. Volume : 23 `FIELD`, environ 113 casts
  déréférencés, une vingtaine de macros (`VT`, `NEXT`, `MAX_HP`…). C'est le champ de la phase 501.
- Une structure recopiée à la main avec un bourrage faux. Contrôlé ici (`essais/t4/chk.py`, `g++ -m32`) : 1 799 décalages annotés
  (`// +0xNNN`, `_pad_NNNN`) dans 61 fichiers, **0 écart réel**. Les 6 signalés : 5 commentaires qui donnent le décalage GC d'un
  objet à nous (`OlgaTube`), 1 limite de mon analyseur (`Pkt6x69`).
- Ce contrôle prouve la cohérence interne, pas l'accord avec le jeu.

## 2. Faisabilité technique

« Recompiler avec le jeu » recouvre trois choses très différentes.

### 2.1 Lien commun (les objets de l'extension dans le relink)

- Faisable : `relink.py` et `extension.py` font déjà la même conversion (objet mwshc vers assembleur GNU, `sh-elf-ld`).
- Déjà presque le cas : l'extension se lie par nom contre `functions.csv` et `globals.csv`. Les 3 400 lignes `@sym` (1 058 noms)
  ne sont qu'un complément.
- Gain pour l'alignement : **nul**. Le lien ne voit que des adresses de symboles.
- Effort : 1 lot. Intérêt : supprimer les `@sym`. Pas conseillé seul.

### 2.2 Types réellement partagés entre le jeu et l'extension

- Les sources du jeu **ne partagent pas de types entre elles**. Les 1 393 preuves sont autonomes : 4 664 structures locales,
  `TObjPlayer` redéfinie 45 fois, `Vec3f` 246 fois. 872 unités incluent un des 16 petits en-têtes de `tests/mwshc/include/`.
- Chaque preuve ne décrit que ce qu'il faut pour retrouver ses octets (méthodes virtuelles factices, bourrage).
- Les unifier sans changer un octet : toucher les 1 393 fichiers, avec 13 886 fonctions à garder identiques. Estimé : 8 lots ou
  plus, pour un gain d'alignement nul.
- Le vrai gisement de types est ailleurs : `decomp/symbols/types/*.h` (22 000 lignes, générées depuis `class-fields.csv`).
  Voir §3.5.

### 2.3 Exécutable entièrement refait et déplaçable (stratégie C du doc 04)

- **22,83 % en blobs** (966 151 octets) : `game_data` 735 571, vtables 135 732, 102 fonctions `near`, données du SDK. Aucune source.
- Pointeurs : 13 834 mots non expliqués, dont environ 2 400 ambigus (doc 04 §2.4). Un seul oublié plante tard.
- **Adresses fixes imposées de l'extérieur** : patchs envoyés par newserv (commande B2), `ItemDLL.dll` (code sur le disque, appelé
  par table), talon en 8C296D00, 522 branchements dans les manifestes de `ext/` (354 mots, 168 détours), environ 138 fonctions de preuve modifiées.
- Le chargeur décode une longueur **fixe** (0x0010241C mots). Un exécutable plus long n'est pas décodé : le talon et le paquet restent.
- Mémoire : l'image occupe 8C010000..8C419060, le `.bss` va à 8C5DDC20, le tas suit. Mettre l'extension « dans » l'exécutable ne
  libère rien : ses 506 496 octets sont pris sur la même RAM.
- Options et inline : le code du jeu ne doit pas changer sans essai console. Il reste donc à ses adresses, à l'octet. Ce que
  produirait ce chantier est l'exécutable d'aujourd'hui.
- Modules à la demande (docs 312, 354) : liés deux fois pour trouver les mots à reloger. Inchangés dans tous les cas.
- Effort du doc 04 : 4 lots et plus, risque élevé. Gain d'alignement : nul.

### 2.4 Ce qui marche tout de suite (mesuré)

- mwshc compile les en-têtes de la décompilation tels quels, en C et en C++ (`essais/t1`) : `sizeof(TObjPlayer) == 0xC7C`.
- 1 279 tailles annotées : **1 277 justes sous mwshc**, 2 fausses (`GuildCardDC` et `G_SendGuildCard_DC_6x06`), parce que mwshc
  ignore le `#pragma pack` de `commands.h` (`essais/t5`). `check_types.py` ne le voit pas : il passe par gcc.
- `ext/enemy154a/gibbon.cpp` précédé de tous ces en-têtes : aucun conflit de nom, **code identique** (`essais/t3`).
- Couverture : `TObjPlayer` a 1 158 octets typés sur 3 196 ; le reste est du bourrage. Confiance des 7 246 champs : 495 certains,
  4 878 probables, 1 873 spéculatifs. Les champs que l'extension lit sur un joueur (+0x184, +0x198, +0x308, +0x2C0, +0xBC8) y sont.

## 3. Alternatives, effort et gain

Unité : le lot habituel du projet. « Couvre » = classe de défaut rendue impossible ou détectée avant la console.

| # | Mesure | Effort | Place | Couvre | Ne couvre pas |
|---|---|---|---:|---|---|
| 1 | Données de l'extension et des modules alignées sur 4 à la liaison, et refus d'un symbole de données mal aligné | 0,25 lot | ≤ 519 octets | table d'octets lue par mots à une base impaire | tampons de fichiers |
| 2 | Accesseurs `ext_rd16/32`, `ext_wr16/32` hors ligne ; règle : pas de cast de `unsigned char *` vers un mot | 0,5 lot, plus les sites trouvés par la 501 | ~150 octets, ~8 par appel (estimé) | scripts de quête, sauvegarde, fichiers lus par notre code | code d'origine du jeu |
| 3 | `alignement.py` étendu aux autres formats convertis (selon la 501) | 0,5 à 1 lot | 0 | données du disque lues par le jeu, **le cas 484** | formats non décrits |
| 4 | Contrôle des décalages des structures de `ext/` dans `tests/run.py` (prototype : `essais/t4/chk.py`) | 0,25 lot | 0 | bourrage faux, commentaire faux | base fausse |
| 5 | **Filet à l'exécution** : traitant d'erreur d'adresse qui refait l'accès octet par octet et compte | 1 lot + essai console | ~1 à 1,5 Ko (estimé) | **tout accès mal aligné**, code du jeu compris : plus de gel | pointeur nul, adresse fausse |
| 6 | En-tête de types du jeu pour l'extension, généré depuis `decomp/symbols/types` | 1 lot d'outillage ; migration 3 à 5 lots, au fil de l'eau | 0 | décalage faux dans un `FIELD` ou une copie | rien de ce qui a planté jusqu'ici |
| 7 | Options de mwshc sur l'alignement | — | — | rien : sans effet (§1.1) | — |
| 8 | Recompilation commune (§2) | 1 à 8 lots et plus | 0 | rien de plus que 6 | tout le reste |

Précisions :

- **1.** `max(align, 4)` pour `.rodata`, `.data` et `.bss` dans `object_to_asm`. Les chaînes y gagnent au plus 3 octets chacune.
  À regarder par la 501 : `ext190_floors`, `ext278_specials`, `ext296_ancien` sont aujourd'hui à des adresses non multiples de 4.
- **5.** Le SH-4 donne l'adresse fautive (TEA) et le code 0x0E0 (lecture) ou 0x100 (écriture). Linux fait ce rattrapage sur SH.
  `ext/diag485` sait déjà brancher la table des traitants du SDK et lire les registres sauvés. À écrire : décodage de
  l'instruction, cas du créneau de retard, `fmov.s`, retour par `rte`. **Non prouvé** : le retour propre depuis le traitant du SDK
  (celui de la 485 ne revient pas). C'est la première chose à essayer.
  Règle d'emploi : le compteur doit valoir 0 dans tous les bancs stricts. Le filet sert à la console, pas à cacher un défaut.
- **6.** Piège mesuré : inclure `commands.h` sous mwshc donne 2 tailles fausses. Il faut des contrôles de taille compilés par mwshc.
  39 noms de structures ont aujourd'hui des corps différents d'un module à l'autre (`Player` : 6 versions, `NjObject` : 12).
  C'est voulu (chacun ne décrit que ses champs), mais c'est là qu'un en-tête commun a de la valeur.

## 4. Risques

| Sujet | Recompilation commune | Mesures 1 à 4 | Filet (5) |
|---|---|---|---|
| Régression du jeu | élevée pour §2.3 ; faible pour §2.1 si le sha1 du relink reste la règle | nulle à faible : extension seule | moyenne : touche les exceptions |
| Tests à refaire | tout : 204 tests, bancs stricts (236 passages), console | suite + une tournée stricte | suite, tournée stricte, **console** |
| En ligne (newserv, disque 0x2A) | intact seulement si chaque adresse du jeu est gardée | intact | intact : rien ne part sur le réseau |
| Place (marge 16 768) | aucune gagnée | ~700 octets | ~1,5 Ko |
| Effet sur le gel en cours | inconnu, probablement nul | selon la cause | certain si c'est un accès mal aligné |

- Pour 1 et 2, les adresses de l'extension bougent : l'image change, les sommes aussi. Pas de changement de comportement attendu.
- Pour 6, la règle simple : un fichier migré doit donner le même code objet (comme `essais/t3`).

## 5. Recommandation

**Ne pas recompiler l'extension avec le jeu.** Le bénéfice attendu n'existe pas avec ce compilateur, et le coût va de 1 à plus de
8 lots. Le risque d'alignement se traite là où il naît : les données, les tampons, la liaison, et un filet sur la console.

Plan proposé, chaque étape utile seule :

1. **Attendre les phases 500 et 501.** La cause du gel et la liste des sites à risque fixent le contenu des étapes 2 et 3.
2. **Liaison** (mesure 1) : alignement sur 4 et contrôle. Un test dans la suite. Image reconstruite, tournée stricte courte.
3. **Accesseurs et règle** (mesure 2) sur les sites de la 501 ; **contrôle des décalages** (mesure 4) ajouté à `tests/run.py`.
4. **Contrôle des données** (mesure 3) pour les formats que la 501 aura montrés sans garde.
5. **Filet à l'exécution** (mesure 5), si l'utilisateur est d'accord : d'abord l'essai du retour d'exception en Flycast strict,
   puis le traitant, puis un essai console avec une faute provoquée. Décision de l'utilisateur : le filet change le traitement
   des exceptions.
6. **Types partagés** (mesure 6), plus tard et sans urgence : un en-tête généré, contrôlé par mwshc, adopté fichier par fichier
   quand on y touche.

Si l'utilisateur veut malgré tout un lien commun (§2.1), il se fait en 1 lot sans toucher au jeu. Il ne change rien à l'alignement.

## 6. Limites de cette étude

- Aucun essai en jeu, ni sur console. Les essais sont des compilations.
- La classification des accès de `ext/` est un comptage de texte, pas une analyse : c'est la phase 501.
- Le filet (mesure 5) n'est pas prototypé. Son coût est estimé.
- L'accord des structures de `ext/` avec celles du jeu n'est pas contrôlé, seulement leur cohérence interne.

## 7. Brouillon

`../scratch/p502/essais/` : `t1` (en-têtes de la décompilation sous mwshc), `t2` (code produit : adresse impaire, `pack`, `-pack`,
accesseurs), `t3` (`gibbon.cpp` avec les types du jeu), `t4/chk.py` (contrôle des décalages de `ext/`), `t5` (1 279 tailles sous mwshc).
