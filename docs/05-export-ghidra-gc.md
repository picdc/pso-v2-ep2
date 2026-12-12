# 05 — Export Ghidra de PsoV3.dol (chantier M1)

_Rédigé le 2026-12-12. Exécutable : `disc/extract/files/PsoV3.dol` (Europe, GPOP8P,
sha1 `cc97d526d286339fc5c44620198c89a567c4675b`). Ghidra 12.1.2 officiel, celui de
`decomp/tools/external/`._

Niveaux employés :

- **mesuré** : sorti d'un passage de `tools/ghidra_gc/run.sh`, reproductible ;
- **supposé** : déduction plausible, non vérifiée fonction par fonction.

## 1. Commande

```sh
tools/ghidra_gc/run.sh              # tout : environ 2 minutes
SKIP_DECOMP=1 tools/ghidra_gc/run.sh  # sans le C décompilé
```

Variables : `GHIDRA` (par défaut la 12.1.2 de `decomp/tools/external/`), `WORK` (par défaut
`../scratch/p141/ghidra-gc`), `MAXMEM` (tas Java, 16G), `THREADS` (décompilateurs en parallèle, 6).
Le script refuse une autre version de Ghidra et un autre DOL.

Sorties :

| Sortie | Où | Versionné |
|---|---|---|
| liste des fonctions (adresse, taille, nom, provenance, section) | `analysis/gc-functions.tsv` | oui |
| C décompilé, un fichier par bloc de 64 Ko (`8001xxxx.c`…) | `build/decomp/` | **non** (`.gitignore`) |
| projet Ghidra `psov3` | `$WORK/project/` | non |
| journaux, noms préparés, langage compilé | `$WORK/logs/`, `$WORK/work/`, `$WORK/config/` | non |

Le C contient la logique du jeu GC : il reste hors dépôt.

## 2. Méthode

Fichiers de `tools/ghidra_gc/` :

| Fichier | Rôle |
|---|---|
| `run.sh` | point d'entrée unique |
| `lang/gekko.sinc`, `lang/ppc_32_gekko_be.slaspec`, `lang/gekko.ldefs` | langage `PowerPC:BE:32:Gekko_Broadway` |
| `prepare_names.py` | noms et débuts de fonctions tirés de `analysis/*.tsv` |
| `LoadDol.java` | sections du DOL, bss, `r2`/`r13`, point d'entrée |
| `ApplyNames.java` | débuts de fonctions, noms, vtables typées |
| `ExportFunctions.java` | `analysis/gc-functions.tsv` et mesures |
| `ExportDecomp.java` | C décompilé, en parallèle |

### 2.1 Langage Gekko

Ghidra 12.1.2 n'a pas de langage Gekko/Broadway (vérifié : seulement `default`, `4xx`, `MPC8270`,
`QUICC`, `e500`, `e500mc` en 32 bits). Avec `PowerPC:BE:32:default`, `psq_l`, `psq_st`, `psq_lu`,
`psq_stu` et `dcbz_l` ne se décodent pas (mesuré sur 5 adresses). Or CodeWarrior sauve f14–f31 par
`psq_st`/`psq_l` dans les prologues : 2 393 `psq_st` et 2 414 `psq_l` dans le texte. Chaque fonction
qui sauve un flottant aurait été coupée.

J'ai donc écrit `gekko.sinc` (encodages publics du manuel Gekko, aucun fichier tiers). `run.sh` le
compile avec le `sleigh` de Ghidra, avec les `.sinc` PowerPC de l'installation, dans une extension
locale sous `$WORK/config`. `XDG_CONFIG_HOME` pointe là pour ce seul passage. L'installation Ghidra et
les réglages de l'utilisateur ne changent pas. Aucun téléchargement.

Modèle (approximation, **supposé** suffisant pour la lecture) :

- un registre flottant porte `ps0` en double ; `ps1` n'est pas modélisé ;
- `psq_l`/`psq_st` avec W=0, I=0 (paire de simples, GQR0) déplacent 8 octets comme `lfd`/`stfd` :
  le décompilateur voit une sauvegarde de registre ordinaire et la masque ;
- W=1, I=0 : un simple, comme `lfs`/`stfs` ;
- I≠0 (quantifié par GQR1–7) : opérations `psq_load`/`psq_store` ;
- arithmétique, fusions et comparaisons en paires : opérations nommées comme l'instruction
  (`ps_madd(...)`…) ; AltiVec est retiré (l'opcode primaire 4 appartient aux paires).

### 2.2 Chargement

Ghidra 12.1.2 n'a pas de chargeur DOL. `run.sh` importe le fichier brut (`BinaryLoader`, base 0).
`LoadDol.java` lit l'en-tête, crée un bloc par section à son adresse, puis supprime le bloc brut :

| Bloc | Adresse | Taille | Droits |
|---|---|---:|---|
| `.init` | 8000C000 | 0x2520 | r-x |
| `extab`, `extabindex` | 8000E520, 8000EC60 | 0x740, 0xAE0 | r-- |
| `.text` | 8000F740 | 0x423A80 | r-x |
| `.ctors`, `.dtors` | 804331C0, 804332C0 | 0x100, 0x20 | r-- |
| `.rodata` | 804332E0 | 0x4D5E0 | r-- |
| `.bss` (non initialisé) | 804FEFE0 | 0xCF820 | rw- |
| `.data` | 804808C0 | 0x7E720 | rw- |
| `.sdata` | 805CE800 | 0x23E0 | rw- |
| `.sbss` (non initialisé) | 805D0BE0 | 0x3360 | rw- |
| `.sdata2` | 805D3F40 | 0x9500 | r-- |
| `.sbss2` (non initialisé) | 805DD440 | 0x24 | rw- |

L'en-tête donne un seul bss (804FEFE0 + 0xDE484). Il recouvre `.sdata` et `.sdata2` : les trous
deviennent `.bss`, `.sbss`, `.sbss2`. Les sections en lecture seule laissent le décompilateur
remplacer une constante de `.sdata2` ou `.rodata` par sa valeur.

`r2` et `r13` sont lus dans le code (paires `lis`/`ori` de `__init_registers`, 8000C178) :
`r2 = 805DBF40`, `r13 = 805D6800` (mesuré, comme [03](03-code-gc-dc.md) §2.1). Ils sont fixés sur tous
les blocs de code avant l'analyse.

### 2.3 Noms

`prepare_names.py` garde un nom par adresse, par priorité :

| Priorité | Provenance | Nom | Source |
|---:|---|---|---|
| 1 | `pso-gc` | nom pso-gc (décoré CodeWarrior ou `Classe__vtN`) | `pso-gc-us-vers-eu.tsv`, même taille |
| 2 | `apparieur-vtable`, `-calls`, `-string` | `dc_` + nom DC | `gc-dc-fonctions-correspondance.tsv` |
| 3 | `vtable` | `Classe_ctor`, `Classe_dtor` | `gc-vtables.tsv` |
| 4 | `creation` | `Classe_create` (fabrique) | `gc-tables-creation.tsv` |
| 5 | `vtable-slot` | `Classe_vtN` : slot N de la classe la plus basse qui le porte, si elle est unique | vtables lues dans le DOL |

Les autres candidats vont dans le commentaire d'en-tête de la fonction (« autres noms »), avec la
provenance. Les 23 noms pso-gc de taille différente ne sont que des commentaires. Un nom pris par
plusieurs adresses reçoit le suffixe `_ADRESSE`. Les 1 549 vtables reçoivent une étiquette
(`__vt__Classe`, ou `vtable_ADRESSE` sans nom) et le type tableau de pointeurs `{0, 0, slots…}`.

Tous les débuts connus (noms, slots de vtables, fabriques : 9 093) deviennent des fonctions avant
l'analyse automatique. L'analyse par défaut de Ghidra trouve le reste.

## 3. Chiffres (mesuré)

| Mesure | Valeur |
|---|---:|
| Fonctions créées | **27 278** (pso-gc US : 27 561) |
| dont jeu (8000F740–8036E378) | 24 059 (pso-gc US : 24 304) |
| Texte couvert par un corps de fonction | **4 331 428 / 4 349 856 octets (99,58 %)** |
| Échecs de décompilation | **0** sur 27 278 |
| Fonctions nommées | 6 722 (24,6 %) ; jeu : 6 362 |
| `r2`/`r13` non résolus dans le C (`in_r2`, `unaff_r13`…) | 0 |
| Instructions non décodées (`halt_baddata`) | 0 |
| Durée | 116 s (import et analyse 84 s, C 30 s avec 6 processus) |
| Mémoire | tas Java plafonné à 16 Go |
| C produit | 68 fichiers, 18 Mo |
| Reproductible | deux passages : `gc-functions.tsv` et C identiques à l'octet |

Noms par provenance :

| Provenance | Fonctions |
|---|---:|
| `pso-gc` | 2 002 |
| `apparieur-vtable` | 1 556 |
| `apparieur-calls` | 311 |
| `apparieur-string` | 95 |
| `vtable` (ctor, dtor) | 1 049 |
| `vtable-slot` | 1 346 |
| `creation` | 363 |
| `ghidra` (nom `FUN_` par défaut) | 20 500 |
| `ghidra-analysis` (`caseD_…`), `ghidra-imported` (`__start`) | 55, 1 |

Contrôle des bornes : sur 2 005 noms pso-gc placés à taille égale, **1 997 fonctions Ghidra ont
exactement la taille pso-gc** (8 différentes). Sur 2 380 fonctions de l'apparieur, 2 327 ont la taille
du prototype ; les 53 autres sont surtout des fonctions à `switch`, que le scanner du prototype
coupait à une cible de saut.

Avertissements du décompilateur (lignes) : 262 « Removing unreachable block », 251 « Globals
starting with '_' », 18 « Type propagation not settling », 11 boucles infinies, 15 divers.

## 4. Contrôle contre le DC (mesuré, lu à la main)

- **`TObject` ctor** (GC 8022A424, DC 8C0330E4, preuve mwshc `tests/mwshc/tobject.cpp`). Même
  logique ligne à ligne : vtable en +0x18 (`__vt__TObject`), drapeaux à 0, parent, enfant, chaînage
  `prev`/`next` à l'identique de `TObject_ctor` DC. Le nom de classe est lu par `r13 - 0x6ECC` :
  le C affiche `PTR_s_TObject_805cf934`, c'est-à-dire la bonne case de `.sdata` (805D6800 − 0x6ECC).
- **`TObjEneMoja_run_task`** (GC 800AF254, DC 8C038AE0, `build/src/game/units/TObjEneMoja.c`). Même
  test `is_edit_mode() == 1`, même `switch` à 10 états (0–9) sur le champ de phase (GC +0x326), mêmes
  appels de fin. La GC ajoute en tête un choix de cible (champ +0x2A8) et un compteur flottant
  (`+ 1.0`, constante de `.sdata2` lue par `r2` et remplacée par sa valeur).
- Les appels déjà nommés se lisent directement (`dc_is_edit_mode`, `dc_radar_add_marker`,
  `dc_LockOn_offer_object_as_target`).

## 5. Limites

- **Paires flottantes** : `ps1` n'est pas modélisé. Les opérations en paires (`ps_*`) n'apparaissent
  que dans 4 fichiers, tous du SDK (8037xxxx, 803Bxxxx, 803Dxxxx, 803Exxxx) : 325 lignes. 11 lignes
  `psq_load`/`psq_store` quantifiées. Le jeu n'en contient pas (mesuré ; [03](03-code-gc-dc.md) §2.2
  le disait déjà).
- **Types** : aucun type ni prototype appliqué. Les objets sont des `int param_1` et des décalages.
  C'est le rôle de M3.
- **55 fonctions `caseD_…`** : des cibles de `switch` devenues fonctions (supposé : débuts tirés des
  slots ou de l'analyse). À vérifier avant de s'y fier.
- **Noms de l'apparieur** : prototype non relu fonction par fonction. Le préfixe `dc_` le rappelle.
  Les noms `vtable-slot` ne disent que la place dans la vtable.
- 0,42 % du texte (18 Ko) n'est dans aucune fonction : bourrage, tables ou code non atteint (non
  classé).
- Le nom de classe d'un objet est un pointeur vers une chaîne : Ghidra l'affiche comme
  `PTR_s_Classe_adresse`, sans type.

## 6. Pour la suite

- **M2 (apparieur complet)** : `analysis/gc-functions.tsv` donne les bornes de 27 278 fonctions,
  contrôlées par pso-gc. Le projet Ghidra donne les appels (références), les chaînes et les
  constantes flottantes résolues par `r2`, et les vtables typées. Un script Ghidra peut exporter le
  graphe d'appels et les constantes par fonction ; l'apparieur les comparera au `functions.csv` DC.
  Les 20 500 `FUN_` sont la cible.
- **M3 (table des champs)** : le C donne, pour chaque fonction appariée, les accès
  `*(type *)(param_1 + off)`. On les mettra en face des champs nommés du C DC (`this->phase`…),
  fonction par fonction (exemple : Moja, phase GC +0x326). Il faudra ensuite appliquer les types
  GC dans le projet pour relire le C avec des champs.
- Relancer `run.sh` après chaque ajout de noms dans `analysis/` : le passage est déterministe et
  court.
