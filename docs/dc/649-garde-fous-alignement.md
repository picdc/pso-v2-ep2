# 649 — Garde-fous contre les accès mal alignés (phase 503)

_2027-01-02. Spec : `specs/503-garde-fous-alignement/spec.md`. Étude : `docs/dc/648-recompiler-extensions.md`. Code :
`tools/dc/extension.py`, `ext/octets503/`, `tools/dc/decalages503.py`, `tools/convert/alignement.py`, `ext/filet503/`,
`tools/dc/filet503.py`. Tests : `tests/test_alignement503.py`, banc `tests/jeu/filet503.py`. Brouillon : `../scratch/p503/`._

## En bref

- Une vraie Dreamcast se fige sur un accès de 16 ou 32 bits mal aligné. Le compilateur ne protège de rien (doc 648).
- Cinq garde-fous, du plus simple au plus large :

| # | Garde-fou | Où | Dans l'image par défaut |
|---|---|---|---|
| 1 | Données de l'extension alignées sur 4, refus à la liaison | `tools/dc/extension.py` | oui : 128 octets |
| 2 | Accesseurs octet par octet `ext_rd16/32`, `ext_wr16/32` | `ext/octets503/` | oui : 96 octets |
| 3 | Décalages des structures de `ext/` contrôlés | `tools/dc/decalages503.py`, suite | — |
| 4 | Contrôle des données converties étendu | `tools/convert/alignement.py` | — |
| 5 | Filet à l'exécution : l'accès est refait, le jeu continue | `ext/filet503/`, `--filet-alignement` | **non** : prototype, 2 176 octets |

- Le retour propre depuis le traitant d'exception est **prouvé** : sous un SH-4 émulé complet avec le vrai traitant du SDK
  (32 cas, deux fois), puis en jeu sur le Flycast strict (§5).
- Image d'essai : « contrôle : OK », extension 506 720 sur 523 264, **marge 16 544** (16 768 avant).
- **Rien n'a été essayé sur une vraie console.**
- La recherche et la correction des sites fautifs sont la phase 501. Ce que j'ai vu en passant est au §7.

## 1. Liaison : les données sur un multiple de 4

- mwshc aligne un tableau d'octets sur 1. L'outil gardait cet alignement : une table pouvait tomber à une adresse impaire.
- `object_to_asm` met maintenant 4 au moins pour `.rodata`, `.data` et `.bss`. Le code garde son alignement.
- Après le lien, `refuse_misaligned` arrête la construction si une étiquette de données n'est pas à un multiple de 4.
  Même contrôle pour chaque module chargé à la demande, à ses deux adresses de lien.
- `ext190_floors`, `ext278_specials` et `ext296_ancien` étaient en 8CFDF7F6, 8CFDFFAA et 8CFE51F6 (image i9). Adresses dans
  l'image d'essai : 8CFDF8A4, 8CFE0058 et 8CFE52B8.
- Coût mesuré : 128 octets.
- Ce que cela ne couvre pas : un pointeur calculé dans un tampon (fichier, script, paquet). Voir §2.

## 2. Accesseurs et règle de revue

`ext/octets503/include/octets.h` (à lier dans un autre dossier par un lien, comme `regles.h`) :

```c
unsigned long ext_rd16(const void *p);    // signé : (short)ext_rd16(p)
unsigned long ext_rd32(const void *p);
void ext_wr16(void *p, unsigned long v);
void ext_wr32(void *p, unsigned long v);
```

- Hors ligne, 84 octets en tout. Une copie en ligne coûterait 52 octets par lecture de 32 bits.
- Le test vérifie que leur code ne touche la mémoire que par `mov.b`.

**Règle de revue.** Dans `ext/` :

1. Une adresse qui vient d'un **tampon d'octets** ne se lit jamais par `*(short *)`, `*(long *)`, `*(float *)`, ni par une
   structure posée dessus. Tampon d'octets : fichier lu, script ou étiquette de quête, fiche de sauvegarde, paquet, table
   `unsigned char[]`, tout ce qui vient d'un `+ décalage` calculé à l'exécution.
2. Exception : l'alignement est prouvé, et la preuve est écrite sur la ligne (`// aligné : …`).
3. Sinon : `ext_rd16`, `ext_rd32`, `ext_wr16`, `ext_wr32`, ou une copie octet par octet vers une variable locale.
4. Un champ d'un objet du jeu (structure, `FIELD`) n'est pas concerné : l'objet est alloué aligné, ses champs le sont.
5. `#pragma pack` et `-pack` n'existent pas pour mwshc 2.4 : ne pas compter dessus.
6. Une table d'octets de l'extension est alignée sur 4 par le lien (§1). Sa lecture par mots au décalage 0 est donc sûre ; à un
   autre décalage, la règle 1 s'applique.

L'outil de la phase 501 (`tools/dc/alignement501.py`) suit les registres dans le code lié et classe chaque accès : c'est lui
qui fait respecter la règle. Aucun site n'est converti ici.

## 3. Décalages des structures de `ext/`

- Une structure qui calque un objet du jeu écrit ses décalages deux fois : en commentaire (`// +0x18`) et dans le nom du
  bourrage (`_pad_0006`). Le compilateur ne lit ni l'un ni l'autre. Un bourrage faux décale la suite sans un message.
- `tools/dc/decalages503.py` compare chaque décalage écrit à `offsetof()`, par `g++ -m32`. Conventions lues : en tête du fichier.
- Résultat : **1 801 décalages, 0 écart.** Un seul défaut, de commentaire : `OlgaTube` (`ext/enemy193/include/plot193.h`)
  donnait les décalages GC ; ils sont marqués « GC ».
- Dans la suite : `tests/test_alignement503.py`, classe `Decalages`. Sauté si `g++ -m32` manque.
- Limite : il prouve que la structure dit ce qu'elle écrit, pas qu'elle est celle du jeu.

## 4. Contrôle des données converties

`python3 -I tools/convert/alignement.py IMAGE.gdi|IMAGE.cdi|FICHIER…` contrôlait les matériaux (phase 484). Il contrôle aussi :

| Élément | Règle | Pourquoi |
|---|---|---|
| nœud d'un arbre NJCM | multiple de 4 | lu par mots de 32 bits ; **était sauté en silence** (signalé par la phase 501) |
| modèle, liste de sommets | multiple de 4 | idem |
| liste de polygones | adresse paire | lue par mots de 16 bits |
| table et clés d'un mouvement NMDM ou NCAM | multiple de 4 | `motion_player_set_track_evaluators` (8C0C4854) |
| pointeur relogé d'un `.rel` | pas de cible impaire, sauf du texte | tables lues par mots |

- Règle de choix : chaque contrôle donne 0 faute sur le disque d'origine.
- Un conteneur (BML, GSL, AFS) n'est pas jugé lui-même : il porte des morceaux compressés. Seuls ses contenus le sont.
- Un bloc NJCM ou NMDM qui ne commence pas à un multiple de 4 dans un contenu reste sauté : les en-têtes de SEGA le sont parfois.

| Image | Contenus | Arbres, mouvements, pointeurs | Mal alignés | Matériaux | Mal alignés |
|---|---:|---:|---:|---:|---:|
| Disque d'origine (Enhancement Pack) | 4 147 | 226 168 | 0 | 48 693 | 0 |
| i9 (phase 498) | 5 636 | 288 716 | 0 | 75 854 | 0 |
| Image d'essai de cette phase | 5 636 | 288 716 | 0 | 75 854 | 0 |

- Noté, sans faute : **2 091 noms de textures** de nos `n.rel` convertis sont à une adresse non multiple de 4. Le disque
  d'origine n'en a aucun. Un nom se lit octet par octet. Voir §7.

## 5. Le filet à l'exécution (prototype)

### 5.1 Ce qu'il fait

- Le SH-4 lève l'erreur d'adresse : code 0x0E0 en lecture, 0x100 en écriture, adresse dans TEA.
- `ext/filet503` prend ces deux entrées de la table du SDK (VBR + 0x1DC et + 0x1E0). Il relit l'instruction, refait l'accès
  octet par octet, avance le programme d'une instruction, et compte.
- Instructions refaites : `mov.w` et `mov.l` (toutes les formes avec registre, décalage, R0, GBR, avec ou sans incrément),
  `fmov.s` de 32 bits. Dans le créneau de retard d'un branchement aussi : `bra`, `bsr`, `jmp`, `jsr`, `rts`, `braf`, `bsrf`,
  `bt/s`, `bf/s`.
- Laissé au traitant d'avant (le jeu s'arrête comme avant) : exception pendant une interruption, adresse qui ne correspond
  pas à l'instruction, `fmov` de 64 bits, toute autre instruction, `rte`. Une pile mal alignée n'est pas rattrapable.
- Il couvre le **code d'origine du jeu** comme le nôtre. C'est le seul des cinq garde-fous dans ce cas. Exemple réel trouvé par
  la phase 501 : l'opcode F841 copie par mots une fiche de PNJ depuis une étiquette de quête qui peut être impaire.

### 5.2 Pourquoi le retour est propre

- `syIntMasterISR_2` (8C3799D8) range tout le programme interrompu sur la pile d'interruption : SSR, SPC, PR, GBR, VBR, MACH,
  MACL, r14 à r0, SR, FPUL, FPSCR, les 32 registres flottants. r15 va dans `syIntLastStack` (8C379B74).
- Il appelle le traitant de la table (r4 = code), puis **recharge tout depuis cette pile** et fait `rte`.
- Le filet n'a donc qu'à changer les valeurs rangées : le registre lu, le registre incrémenté, et SPC.
- r0 à r7 : si le programme tourne dans l'autre banc de registres (SR.RB), ils sont lus et écrits par `stc` / `ldc Rn_BANK`.
  Les deux cas sont essayés.

### 5.3 Preuve 1 : SH-4 émulé complet

`python3 -I tools/dc/filet503.py --selftest DOSSIER`, aussi dans la suite (`Filet.test_retour_du_traitant`).

- `qemu-system-sh4`, machine r2d : un SH-4 avec ses exceptions. Il lève l'erreur d'adresse sur un accès mal aligné (vérifié).
- L'exécutable du jeu est chargé à son adresse. L'entrée d'exception du SDK (`syIntExpISRTop`, 8C3797AC) est copiée en
  VBR + 0x100 avec les deux mots que le jeu y pose. Le chemin est donc le vrai : entrée, `syIntMasterISR_2`, table, `rte`.
- **32 cas sur 32, 33 accès rattrapés sur 33, avec SR.RB = 0 puis SR.RB = 1.** Chaque forme d'instruction, chaque créneau de
  retard, registres hauts et bas, les deux bancs flottants, et un refus (64 bits).
- Contre-épreuve dans le test : une valeur attendue fausse fait échouer son cas, et lui seul.
- Limite : rien de la Dreamcast n'est imité. Pas d'interruption pendant l'essai.

### 5.4 Preuve 2 : en jeu, Flycast strict

`python3 -I tests/jeu/filet503.py IMAGE.gdi NOM --carte …/reloc/ext/ext.map`, sans fenêtre. Le Flycast strict lève la même
exception que la console et entre dans le vecteur du jeu.

- Image construite avec `--filet-alignement`. Ville de l'épisode 2, hors ligne. Trois fonctions **d'origine du jeu** sont appelées
  avec une adresse impaire :

| Fonction | Accès | Résultat | Compteur |
|---|---|---|---:|
| `ovLibGetLibIf` (8C374E2E) | `mov.l @r4,r0` dans le créneau d'un `rts` | valeur juste | 1 |
| `SJMEM_GetUuid` (8C365AD4) | `mov.l @(8,r4),r0` dans le créneau d'un `rts` | valeur juste | 2 |
| `mpslib_SetErrFnSub` (8C367EC4) | `mov.l r5,@r4`, puis `mov.l r6,@(4,r4)` dans le créneau | octets justes, voisins intacts | 4 |

- `ext503_pc` et `ext503_adresse` donnent l'instruction et l'adresse. `ext503_refus` = 0.
- Ensuite le jeu tourne : 300 images en ville, un changement d'étage (Jungle), 600 images. Compteur inchangé : 4.
- Journal du Flycast strict : les quatre exceptions provoquées, rien d'autre.
- **Témoin**, image sans le filet (`--temoin`) : au premier accès, le jeu s'arrête (« SH4 exception when blocked »).
- Piège à connaître : les bancs posent leur propre vecteur d'exception (`tests/jeu/piege.py`, appelé par `etage440.hors_ligne`).
  Il remplace le début de celui du jeu. Un banc qui veut voir le filet remet les 12 octets d'origine, comme `filet503.py`.
  Avec le piège en place, le jeu se fige à la première faute, filet ou non : les autres bancs restent donc aussi sévères.

### 5.5 Mode d'emploi

- Construire : `zone249.py build … --filet-alignement`. Sans l'option, rien de `ext/filet503` n'est dans l'image.
- Symboles (dans `ext.map`) : `ext503_compteur` (accès rattrapés), `ext503_pc` et `ext503_adresse` (le dernier),
  `ext503_refus` (erreurs laissées au traitant d'avant).
- Sur la console : le **bord de l'image devient magenta** au premier rattrapage (`VO_BORDER`). `ext503_bord = 0` l'éteint.
- **Le compteur doit valoir 0 dans tous les bancs.** Le filet n'est pas une réparation : un accès rattrapé coûte des centaines
  d'instructions, et signale un défaut à corriger. Le Flycast strict note toujours l'exception dans son journal.
- Coût par image, compteur à 0 : le rappel vidéo d'origine, puis `stc vbr` et deux comparaisons de mots de la table. 27
  instructions comptées dans le code lié, sans boucle ni écriture (moins d'un millionième d'une image). Hors faute, le traitant n'est jamais appelé : aucun autre code ajouté.
- Le mot 8C01BFB8 (rappel vidéo de `game_system_init`) est pris : incompatible avec `ext/diag485`, qui prend le même.

### 5.6 Ce qui reste à décider et à faire

- L'essai sur une vraie console, avec une faute provoquée. Sans lui, le filet reste un prototype.
- Le mettre ou non dans l'image par défaut : décision de l'utilisateur. Coût : 2 176 octets sur la marge.
- Un affichage du compteur à l'écran, si le bord ne suffit pas.
- Non couvert, à savoir : `mac.w`, `mac.l`, `tas.b`, `ldc.l` / `lds.l @Rm+`, `stc.l` / `sts.l @-Rn`, `movca.l`, `fmov` de 64 bits.

## 6. Contrôles

| Contrôle | Résultat |
|---|---|
| Suite complète (`tests/run.py -j`) | 1 590 tests, 0 échec, 0 erreur, 19 sautés (voir la note) |
| Tests lents (`--slow test_image_reconstruction test_image_gdi`) | 28 tests, 0 échec |
| `tests/test_alignement503.py` | 16 tests : liaison, accesseurs, données, décalages, filet sous qemu |
| Image d'essai par défaut (`../scratch/p503/e3`) | « contrôle : OK » ; 506 720 sur 523 264, **marge 16 544** ; track03 f29efb26… |
| Image avec `--filet-alignement` (`../scratch/p503/e2`) | « contrôle : OK » ; 508 896, marge 14 368 ; track03 f28c72dc… |
| `alignement.py` sur l'image d'essai | 0 mal aligné ; 2 091 noms notés |
| `decalages503.py` | 1 801 décalages, 0 écart |
| Filet, qemu-system-sh4 | 32/32 cas, deux bancs |
| Filet, Flycast strict | RÉUSSI ; témoin RÉUSSI |

Note sur la suite. Pendant la phase, les anciennes images de `../scratch` (p149, p155 à p157, p269 et d'autres) et le brouillon
commun `p181/work-tests` ont été vidés par ailleurs. La suite verte ci-dessus date d'avant. Relancée après, avec un brouillon
neuf : 1 590 tests, 0 échec, 108 sautés (images absentes), 1 erreur, `test_newserv_export.Reel.test_cartes_ep2`, qui cherche
l'image de la phase 269 disparue. Rien de cette erreur ne vient de la phase.

Marge : 16 768 avant (i9). Alignement : −128. Accesseurs : −96. Reste 16 544. Le filet, en option : −2 176.

## 7. Vu en passant, non corrigé (pour la phase 501)

- **Noms de textures des `n.rel` convertis** : 2 091 pointeurs de texte à une adresse non multiple de 4, dans toutes les cartes de
  `/PSO/EP2` (`MAP_*N.REL`). Le disque d'origine aligne tous ses noms. Supposé sans danger (lecture octet par octet) ; à
  confirmer sur le lecteur de noms du jeu, ou à aligner dans le convertisseur.
- `ext190_floors`, `ext278_specials`, `ext296_ancien` : alignés par le lien désormais. Je n'ai pas regardé comment ils sont lus.
- L'étude 648 compte 39 noms de structures aux corps différents d'un module à l'autre (`Player` : 6 versions). Pas un défaut.

## 8. Limites

- Aucun essai sur console.
- Le filet ne rattrape ni un pointeur nul, ni une adresse fausse, ni une pile mal alignée.
- Le contrôle des données ne connaît que les formats du tableau du §4. Les scripts de quête, les `.dat` et les tables de texte
  n'y sont pas.
- Le contrôle des décalages ne lit que les décalages écrits selon ses conventions.
