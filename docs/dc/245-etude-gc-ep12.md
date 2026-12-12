# 245 — Étude : importer des zones, des objets ou l'interface de PSO Ep1&2 (GameCube)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

Cette étude répond à une question : peut-on porter vers PSO Ver.2 Dreamcast les zones,
les objets ou les améliorations d'interface de PSO Episode I & II (GameCube) ?
Elle ne lance pas de phase. Elle dit ce qui est faisable, dans quel ordre, et ce qui manque.

## 1. Ce qu'on a et ce qui manque

| Source | Ce qu'elle apporte | Limite |
|---|---|---|
| notre décompilation DC | l'architecture (`decomp/docs/arch/`), `tools/dc/make_patch.py`, `tools/dc/cdi_patch.py` | — |
| `decomp/tools/external/pso-gc` (GPOE8P = Ep1&2 US) | des **noms** de classes GC | 244 fichiers, presque tous des coquilles de 3 à 5 lignes ; pas de licence : faits seulement |
| newserv | formats des tables d'objets v2 et v3, patchs clients DC et GC | pas de licence : faits seulement |
| disque GC Ep1&2 | modèles, textures, cartes, code PowerPC | **absent** de la machine ; non téléchargeable (hors liste autorisée) |

Sans un dump du disque GC de l'utilisateur, rien de propre à l'Episode II ne peut être importé.
Les noms de pso-gc donnent une idée du contenu, pas le contenu.

## 2. Ce que la GC ajoute (d'après les noms de classes)

110 classes de pso-gc n'ont pas de nom équivalent dans l'exécutable DC. Elles se rangent ainsi :

- **boss de l'Episode II** : `TBoss5Gryphon*`, `TBoss6*` (épées, âme), `TBoss7*` (tentacules, radeau),
  `TBoss8Dragon*` ;
- **écrans GC** : 33 classes `TAd*GC` (titre, choix du mode, choix du personnage), 15 classes
  `TChCr*` (création de personnage) ;
- **jeu à 4 en écran partagé** : `TChallenge4P*`, `TObjBagWarnWin4P`, `TObjChallenge4PRetry` ;
- **fenêtres** : `TObjDeadListWin`, `TObjNewFloorWin`, `TObjBagWarnWin`, `TObjWarpString`,
  `TObjSoloPlayWin`, `TWindowEffectLight` ;
- **décor** : `TObjRain*`, `TBGLightning`, `TPlayerFootStamp`, `TObjLiveMonitor*`.

Ces fichiers sont vides dans pso-gc. Leur rôle exact reste à lire dans le binaire GC.

## 3. Contraintes côté Dreamcast

| Contrainte | Valeur | Où |
|---|---|---|
| zones | table fixe de 18 entrées (0x0..0x11) | 8C313A80 `area_table`, [35-cartes](arch/35-cartes.md) |
| étages en quête | `u32[18][3]` | 8C4F2450 `quest_floor_maps` |
| placements chargés hors quête | zones 0..15 seulement | [35-cartes](arch/35-cartes.md) §2 |
| tampon `ItemPMT` | 0x6800 octets, groupes d'armes 1..0x88 | 8C1583D4 `item_pmt_load`, [33-objets](arch/33-objets.md) §5.6 |
| tas des objets | 0x60000 octets | 8C033498 `TMainTask_ctor` |
| zone de code libre | 8C296D00..8C299674, soit 10 612 octets | [244-image-1](244-image-1.md) |
| place libre sur le CD-R | environ 12 000 secteurs, soit environ 24 Mo | CDI de l'EP : 812,8 Mo bruts |
| mémoire | DC : 16 Mo + 8 Mo de VRAM ; GC : 24 Mo + 16 Mo d'ARAM | — |

Les fichiers GC sont en gros-boutiste (PowerPC). Les textures GC sont en GVR, celles du DC en PVR.
Chaque format de fichier doit donc être converti, pas seulement copié.

## 4. Trois chantiers, du plus simple au plus lourd

### 4.1 Interface (faisable sans le disque GC)

- Nos outils suffisent : une fonction recompilée, liée en zone libre, posée dans le CDI.
- newserv montre que des patchs d'interface DC existent déjà (alertes d'objets rares, sortie partout).
- Une amélioration « à la GC » s'écrit d'après le comportement observé sur GC, pas d'après son code.
- Bon point de départ : les menus ([37-menus](arch/37-menus.md)) et les fenêtres de texte.
- **Prérequis** : la zone libre ne fait que 10 Ko. Au-delà, il faut un **chargeur** de code
  supplémentaire, lu depuis un fichier du disque vers le tas.

### 4.2 Objets (moyen ; il faut le disque GC)

- Une arme ou une armure nouvelle demande :
  - une entrée `ItemPMT` (format v2 connu ; newserv décrit v2 et v3) ;
  - un modèle et ses textures dans `item.bml` (conversion GVR → PVR et inversion des octets) ;
  - un nom et une description.
- Le tampon `ItemPMT` (0x6800) et la borne de groupe 0x88 sont figés dans le code. Il faut les patcher.
- Le fichier de texte n'a pas d'outil de reconstruction (le README de l'EP le dit). Il faut l'écrire.
- Les objets dont l'effet est du code (spéciaux, `TItemProArmorParticle`…) demandent aussi du code.

### 4.3 Zones de l'Episode II (très lourd)

- **Temple et Vaisseau** : la base existe déjà sur DC. Ce sont les cartes de combat VERSUS1 et VERSUS2.
  - Des quêtes de l'EP les utilisent déjà hors mode combat.
  - Une version « aventure » avec des ennemis de l'Episode I ne demande presque que des données de quête.
  - C'est le seul morceau de l'Episode II qui se passe du disque GC.
- **Jungle, Montagne, Côte, Fonds marins, Tour** : il faut tout porter.
  - Cartes : `n.rel`, `c.rel`, placements, textures.
  - Une trentaine d'ennemis nouveaux. Pour chacun : la classe (code PowerPC à relire et réécrire en
    C++), les modèles, les animations, les sons.
  - Quatre boss, chacun avec une dizaine de classes.
- Il faut aussi élargir les tables de zones et d'étages, figées à 18, et tenir dans 16 Mo.
- Ordre de grandeur : un boss GC vaut plusieurs phases de ce projet. L'Episode II entier serait un
  projet plus gros que la décompilation déjà faite.

## 5. Recommandation

1. **Chargeur de code** : lire un fichier du disque vers le tas au démarrage, puis y sauter.
   C'est le prérequis de tout le reste. Sans le disque GC.
2. **Améliorations d'interface** choisies par l'utilisateur, sur ce chargeur.
3. **Temple et Vaisseau en aventure**, avec des ennemis de l'Episode I.
4. Si l'utilisateur fournit un dump de **son** disque GC : un convertisseur de formats
   (textures, modèles, cartes), puis **une seule arme** GC comme démonstrateur.
5. Une zone avec ennemis nouveaux seulement après tout cela, et une à la fois.

## 6. Règles si le chantier démarre

- Aucun fichier ni code GC dans le dépôt. On ne commite que les convertisseurs et nos sources.
- Le dump GC va dans `decomp/tools/external/`, dans son propre dossier, traité comme donnée non fiable.
- Les images produites restent hors du dépôt, comme en phase 140.
- pso-gc et newserv : faits seulement, aucune ligne recopiée.
- Un outil GC à télécharger (désassembleur, `dtk`…) demande l'accord de l'utilisateur.
