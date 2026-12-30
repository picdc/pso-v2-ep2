# 312 — Code chargé à la demande : les trois boss (phase 192)

_2026-12-20. Demande : `docs/21-coordination.md`, « Lieux » ; ordre validé : boss, puis Olga Flow, puis Labo. Code `ext/zone192/`,
outil `tools/dc/extension.py` (clé `modules`), branché par `tools/dc/zone192.py`._

## 1. Le principe

Deux boss ne sont jamais chargés ensemble. Leur code n'a donc pas à rester en mémoire tout le temps.

- Un **module** est un groupe de sources lié à part. C'est un fichier de `/PSO/EP2`.
- À l'entrée d'une arène, le module du boss est lu dans le tas. À la sortie, il est libéré.
- La sortie se fait après la destruction des objets et la libération des modèles (ordre de `game_mode_offline_change_floor`).
- Pas d'emplacement fixe : le doc 311 proposait 64 Ko réservés. Le tas suffit, et rien n'est à figer pour Olga Flow.

## 2. Les modules

| Fichier | Sources | Code et données | bss | Mots relogés | Fonctions appelées par le résident |
|---|---|---:|---:|---:|---|
| `ZONE168_CODE.BIN` | Gal Gryphon : `gryphon`, `gryphon_fx`, `bp168`, données GC | 63 744 | 1 056 | 570 | création, modèles (2), `ext168_ptcl` |
| `ZONE173_CODE.BIN` | Barba Ray : `barba`, `barba_fx`, `crawfish`, `bp173`, données GC | 56 352 | 3 264 | 631 | création, modèles (2) |
| `ZONE174_CODE.BIN` | Gol Dragon : `goldragon`, `goldragon_fx`, `bp174`, données GC | 40 800 | 1 536 | 613 | création, modèles (2), fin de l'entrée, coup sur un pilier |

Les arènes (`arena172..174`, `zone168`) restent résidentes : elles servent aussi aux autres variantes de la zone 0x12.

## 3. Comment c'est fait

**L'outil** (`tools/dc/extension.py`) :
- Un manifeste peut déclarer `"modules": {"NOM": [sources]}`. Ces sources sont compilées comme les autres, mais liées à part.
- Chaque module est lié deux fois, à deux adresses. Les mots qui diffèrent sont ceux à reloger. Rien d'autre ne doit différer.
- Le module voit les symboles du jeu et de l'extension. Il ne voit pas ceux d'un autre module.
- Le résident appelle une fonction de module par un **relais** de 12 octets, qui saute par `ext_ovl_ptrs`. Sans module,
  le relais vaut `ext_ovl_absent`, qui rend 0. Une table du jeu peut donc garder l'adresse d'une création de boss.
- Le résident ne doit pas lire une donnée de module : l'outil refuse et nomme la donnée.

**Le fichier** : en-tête de 8 mots (`PSOM`, version, début de la charge, taille, bss, nombre de fonctions, nombre de relogements,
somme), puis les fonctions (rang, décalage), les relogements, la charge.

**Le chargeur** (`ext/zone192/modules192.cpp`) :
- lit le fichier (`TGStream_load_file_alloc`), contrôle l'en-tête et la somme ;
- prend un bloc dans le tas, y copie la charge, met le bss à zéro, ajoute l'adresse du bloc aux mots relogés ;
- réécrit le bloc par P2 (sans cache), puis vide le cache d'instructions (`ext_ici_p2`, appelé par P2 ; phase 486, doc 632, avant : `syCacheICI_P2_`) ;
- remplit `ext_ovl_ptrs`, libère le fichier. Un module à la fois.
- `ext192_area_init` / `ext192_area_release` encadrent ceux de la phase 190, pour les variantes 6, 7 et 8 de la zone 0x12.

**Deux données partagées déplacées** : `ext168_arena` (crochets de l'arène du Gryphon) passe dans `ext/enemy168/arena168.cpp`,
résident ; l'arène lit la table de particules par `ext168_ptcl()`, qui rend 0 sans le module.

## 4. Mots du jeu modifiés

Aucun mot de plus. `area_table` (entrée 18) vise `ext192_area_init` et `ext192_area_release` au lieu de ceux de la phase 190.

## 5. Place

| | Phase 191 (avec les objets 176 à 187) | Phase 192 |
|---|---:|---:|
| Extension : libre sur 523 264 | 50 464 | **216 096** |
| `/PSO/EP2` | 202 sur 256 | 205 sur 256 |

Mesures sur la base 191 sans les objets 186–187 : 52 480 → 218 112 octets libres (165 632 rendus).

Coût dans le tas, mesuré dans Flycast, module chargé : arène du Gryphon 363 680 octets libres, du Gol 958 880, de Barba 1 187 104.
La lecture prend un bloc temporaire de la taille du fichier, libéré aussitôt.

**Olga Flow** : son code n'est pas encore écrit. Les trois boss vont de 41 à 64 Ko. Sans emplacement fixe, il suffit que l'arène
garde cette place dans le tas. À mesurer avec la zone (doc 11 : Olga Flow « tient avec réductions »).

## 6. Pour la suite : les monstres des zones

Même mécanisme. Un module par zone, chargé dans l'`area_init` de la zone. Points à vérifier avant :
- une source ne peut être que dans un module ; un monstre partagé par deux zones reste résident ou est copié ;
- aucune donnée de module lue par le résident (l'outil le dit) ;
- aucune adresse de module gardée par le jeu après la sortie (tâches, sons, rappels).

## 7. Essais

- `tests/test_zone192.py`, sous qemu-sh4 : module chargé, relais, relogements, bss, copie P2, libération ; fichier abîmé ou absent ;
  refus de l'outil ; noms des fichiers.
- Image complète (base fusionnée, objets 176 à 187 compris) : « contrôle : OK », trois modules relus identiques dans `/PSO/EP2`.
- Suite complète : 554 tests, 0 échec, 17 sautés.
- Flycast (base 191) :
  - toutes les zones de l'épisode 2 et les trois arènes ; le bon module dans chaque arène, rien ailleurs ;
  - les trois boss tués, sortie, ville : module libéré, tas rendu (2 097 088 octets libres, comme avant) ;
  - passage direct d'une arène à l'autre (Gryphon, Gol, Barba) ;
  - mort du joueur dans l'arène, retour à Pioneer 2 : module libéré (32 octets de moins, comme après une mort en Jungle) ;
  - quête Ep2 : arènes du Gol, de Barba et du Gryphon, puis ville ;
  - retour au titre, épisode 1 (six zones, aucun module) ; Ultimate de l'épisode 2 dans les trois arènes.

- Flycast, image complète (base fusionnée) : les trois arènes et leur module ; Gryphon tué, sortie, ville, module libéré ; arène du
  Gol puis ville. Tas en ville : 2 089 984 octets libres, le même après chaque aller-retour (7 104 de moins qu'en phase 191 :
  les objets 186–187, dont le tampon d'ItemPMT agrandi de 4 096).

**Non vérifié** : console ; Gol tué en quête (essai mal visé, tué en jeu libre).
