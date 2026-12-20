# 291 — Le Temple, Alpha et Beta (phase 175)

_2026-12-20. Suite de `289-arene-gol-dragon.md`. Spec : `specs/175-temple/`. Outil : `tools/dc/zone175.py`, code `ext/zone175/`._

## 1. En jeu

Guilde, troisième quête « Ep.II VR Temple », garde en ville. Trois choix : « Temple Alpha » (deux parcours), « Temple Beta »
(deux parcours), « Barba Ray ». Les zones s'enchaînent comme sur GC :

| Parcours | Étage | Carte GC | Variante | Le téléporteur de fin mène à |
|---|---|---|---|---|
| Alpha 1 | 0x0A | `map_ruins01_00` | 9 | Beta 1 |
| Alpha 2 | 0x09 | `map_ruins01_01` | 10 | Beta 2 |
| Beta 1 | 0x11 | `map_ruins02_00` | 11 | Barba Ray |
| Beta 2 | 0x10 | `map_ruins02_01` | 12 | Barba Ray |
| Barba Ray | 0x05 | `map_boss07` | 7 | la ville, quête réussie |

**L'ordre des étages compte.** Le jeu compare l'étage quitté et l'étage d'arrivée (`area_transition_get_kind`) : plus haut, il
prend les départs d'aller ; plus bas, ceux du retour. Alpha est donc avant Beta. L'arène du boss est plus bas : ses départs y sont
en double, dans les deux genres.

Le téléporteur du boss s'ouvre avec l'interrupteur 47 ou 40, puis demande « Are you ready? ».

Sur GC, la carte est tirée au sort. Ici, le garde la fait choisir, comme pour la jungle.

## 2. Presque tout existe déjà sur le DC

Le Temple reprend les décors et les monstres de l'épisode I. Les sept types d'ennemis et tous les objets placés, sauf deux, ont
leur classe dans la Ver.2. Cette phase ne porte donc qu'**un** objet (§3) ; le reste est du branchement.

- **Archive** `GSL_TEMPLE.GSL` : faite à la construction avec les fichiers du disque DC de l'utilisateur. C'est celle de la zone
  de duel 2 (portes, conteneurs, ponts), sans ses ennemis inutiles ici, plus le Rag Rappy, la Poison Lily, le Dimenian, le Dark
  Belra, le plafond piégé, la clé, l'anneau de soin, le piège et le téléporteur du boss.
- **Init et libération** : `ext175_area_init` et `ext175_area_release` ont leurs propres listes. Rien de la jungle n'est chargé.
- **Combat** : les classes DC lisent `BattleParamEntry.dat`, l'épisode I. À l'entrée, les fiches sont remplacées par celles de
  l'épisode II (`BattleParamEntry_lab.dat`, copié en `ZONE175_BP.DAT`, mêmes numéros). À la sortie, `battle_param_load` remet
  celles d'origine. Exemple en Normal : Hildebear 303 PV au lieu de 180, Dimenian 62 au lieu de 270.
- **Ultimate** : les modèles `*_A.BML` sont lus sur le disque, comme dans l'épisode I.
- **Lumière** : entrées GC 0x13 (Alpha) et 0x14 (Beta). **Musique** : `R_N.adx`, musique de quête n° 7. La version de combat
  (`R_B.adx`) n'est pas jouée : les quêtes du DC n'ont qu'une piste par étage.

## 3. La porte à quatre lampes (0x01AB, `TODoorFourLightRuins`)

Sœur DC : `TODoorBase`. Modèle `bm_obj_door_ruins.bml`, et une deuxième texture pour les lampes allumées.

| Paramètre | Rôle |
|---|---|
| param4 | premier interrupteur ; négatif : libre ; au-delà de 0x100 : toujours fermée |
| param5 | nombre d'interrupteurs, donc de lampes à allumer (1 ou 2 dans les placements) |
| param6 | négatif : reste ouverte une fois ouverte ; sinon elle suit les interrupteurs |

Fermée, elle montre ses quatre lampes ; celles qui n'attendent rien sont déjà allumées. Elle s'ouvre à 70 unités et se referme
au-delà de 100.

## 4. Les sons

`SE_TEMPLE.MLT` part de `SE_DUEL02.MLT`. Hildebear, Mothmant et Grass Assassin y sont déjà. Les quatre autres monstres jouent des
**numéros écrits en dur** dans leur code, justes dans leur zone d'origine seulement. Leurs 31 sons sont recopiés des banques DC à
partir de 0x30044. À l'entrée du Temple, les 34 constantes du code sont changées en mémoire ; à la sortie, elles sont remises.
Chaque ancienne valeur est contrôlée, à la construction et en jeu. Un test vérifie qu'il n'y a pas d'autre constante de ce genre
dans ces classes.

## 5. Les cartes

- Sols recoupés (`--split-floor 120,-1,70`) : le GC a des triangles de 311 unités.
- `map_ruins02` a un ciel fixe, `map_ruins01` n'en a pas.
- `ext168_is_boss_area` disait « boss » pour toute variante à partir de 6. Elle s'arrête maintenant à 8.
- Les cartes de la construction sont converties quatre à la fois (`zone154.convert_maps`).

## 6. Les noms

Le téléporteur disait « RUINS 3 » : le jeu lit le nom de l'étage de l'épisode I. `ext175_area_name` le remplace dans les deux
fonctions qui l'affichent (invite du téléporteur, carte en grand). Toutes les zones de l'épisode II ont maintenant leur nom, aussi dans les
deux premières quêtes. Ailleurs, rien ne change.

## 7. Écarts avec le GC

- Capsules 0x0229 retirées (trois par parcours) : sans le script de zone du GC, elles ne font rien (phase 169).
- Pas de synchronisation en ligne de la porte.
- Objets rares : tables du DC.
- Le plafond piégé (0x00C3) garde le modèle des Cavernes ; le GC a le sien pour le Temple (`bm_obj_ruins_turiten.bml`).
- Le piège 0x0167 garde le modèle des Ruines, sans le pilier propre au Temple (`bm_obj_ruins_pillar.bml`).
- Deux sons de toile du Grass Assassin ne jouent pas.

## 8. Essais dans Flycast

Écran virtuel, image construite par `zone175.py`.

- Les quatre parcours : arrivée au bon départ, Alpha vers Beta, Beta vers Barba Ray (démo d'entrée), retour vers Alpha et vers la ville
  pour le parcours 1.
- Les sept types de monstres sortent, trois d'entre eux aussi par vagues suivantes. Vagues vues jusqu'à la troisième (salle 40 d'Alpha 1).
- Porte : lampes vertes et rouges selon les interrupteurs, ouverture, état « reste ouverte » et état « suit l'interrupteur ».
- Tas libre : 683 Ko à l'arrivée dans Alpha 1, 650 à 680 Ko ensuite. En ville après le Temple : identique à l'octet près, fiches et
  sons d'origine remis.
- Ultimate forcé en mémoire : modèles et PV Ultimate (Indi Belra), 664 Ko libres.
- Quêtes 1 (Montagne) et 2 (Jungle Est) : arrivée normale.

**Non vus** : la console, les sons et la musique (jamais écoutés), le nom sur la carte en grand (testé sous qemu seulement), une
partie à plusieurs, l'enchaînement complet d'un parcours à pied.
