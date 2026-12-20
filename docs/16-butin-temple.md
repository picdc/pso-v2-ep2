# 16 — Butin rare du Temple VR (épisode II) : objets absents de la Ver.2

_2026-12-20. Demandes de l'utilisateur : quels objets exclusifs à Ep1&2 trouve-t-on dans la première zone de
l'épisode II, et pourrait-on les porter dans la Ver.2, même sans les rendre accessibles ? **Étude seulement : rien n'est
converti, rien n'est essayé en jeu.**_

Sources : `itemrt.gsl` du disque GC européen, lu par newserv (5 628 lignes communes sur 5 629 avec sa table V3 ; l'autre
a une probabilité nulle) ; tables `item-parameter-table-*` et `names-*` de newserv ; cartes `map_ruins01/02` de newserv
pour les monstres ; preuves de pso-v2-decomp. « Absent » = ni le code ni le nom n'existent en Ver.2.

Bilan : 135 objets rares dans les tables du Temple (Alpha, Beta, Barba Ray), dont **28 absents de la Ver.2**. Deux faux
nouveaux : Luck Material (030B07 en V2, 030B06 en V3) et YASMINKOV 9000M (9200M en V2, même code 006C00).

## 1. Où ils tombent

Chance par monstre = taux de la table × taux de butin du monstre (DAR, `common-table-v3-v4.json`). N, H, VH, U =
difficultés. Les caisses donnent le taux de la table seul.

| Objet | Code GC | Source au Temple | Section ID | Chance |
|---|---|---|---|---|
| FLOWEN'S SWORD | 008F00 | Hildebear U | Greennill | 1/80 |
| FLOWEN'S SWORD | 008F02 | Hildebear U | Bluefull | 1/80 |
| FLOWEN'S SWORD | 008F05 | Hildebear U | Redria | 1/80 |
| FLOWEN'S SWORD | 008F07 | Poison Lily U | Yellowboze | 1/213 |
| DB's SWORD | 009001 | Grass Assassin U | Skyly | 1/160 |
| DB's SWORD | 009008 | Rag Rappy U | Whitill | 1/10 082 |
| Christmas Present | 031500 | Saint Rappy, toutes difficultés | toutes | 1/1 |
| Easter Egg | 031501 | Egg Rappy, toutes difficultés | toutes | 1/1 |
| Jack-O'-Lantern | 031502 | Hallo Rappy, toutes difficultés | toutes | 1/1 |
| YAMATO | 008901 | Barba Ray VH | toutes sauf Skyly, Redria, Yellowboze | 1/11 |
| ASUKA | 008902 | Barba Ray U ; Hildebear U | Pinkal ; Viridia | 1/5 ; 1/394 |
| YASHA | 008A01 | Dark Belra U | Skyly | 1/28 807 |
| KAMUI | 008A02 | Hildeblue U ; Hildebear U | Viridia ; Purplenum | 1/2 ; 1/394 |
| RED SCORPIO | 008B02 | Barba Ray U | Oran | 1/5 |
| MAHU | 008C01 | Hildeblue VH ; So Dimenian U | Skyly | 1/1 ; 1/213 |
| RECOVERY BARRIER | 01024A | caisses Beta H | Purplenum, Viridia | 1/1 820 |
| ASSIST BARRIER | 01024B | caisses Beta H ; U | Oran, Redria, Skyly ; Redria | 1/1 820 ; 1/1 170 |
| RED BARRIER | 01024C | caisses Beta H ; U | Yellowboze | 1/1 820 ; 1/1 170 |
| BLUE BARRIER | 01024D | caisses Beta H | Bluefull, Greennill, Pinkal, Whitill | 1/1 820 |
| YELLOW BARRIER | 01024E | caisses Beta H | Whitill | 1/1 820 |
| Cure/Poison | 010342 | Nar Lily U ; Poison Lily U | Whitill ; Viridia | 1/2 ; 1/1 707 |
| Cure/Slow | 010344 | So Dimenian U | Redria | 1/1 050 |
| magic rock "Moola" | 030E08 | Hildebear VH ; Dark Belra U | Greennill | 1/46 ; 1/900 |
| Parts of EGG BLASTER | 030E0C | Rag Rappy U | Oran | 1/315 |
| Amplifier of Resta | 030E16 | caisses Alpha VH | toutes sauf Oran, Pu., Viridia | 1/1 170 |
| Amplifier of Barta | 030E1D | caisses Beta N à U | Greennill, Pinkal, Pu., Viridia, Whitill, selon la difficulté | 1/1 170 (Pinkal U 1/630) |
| Amplifier of Zonde | 030E20 | caisses Alpha N à U | Bluefull, Oran, Pinkal, Pu., Redria, selon la difficulté | 1/1 170 (Pinkal U 1/630) |
| AddSlot | 030F00 | caisses N à U ; Hildeblue et Nar Lily N | selon la difficulté ; Redria | 1/1 170 ; 1/1 |

(Pu. = Purplenum.) Hildeblue et Nar Lily sont des variantes rares : leurs taux ne valent qu'une fois le monstre apparu. Les neuf
premières lignes ne tombent, parmi les objets rares, qu'au Temple.

## 2. Fiche par objet : ce que demande un portage

Les codes GC ne peuvent pas être gardés : les groupes d'armes ≥ 0x89 et les outils 030E08 à 030E20 ont déjà un autre sens
en Ver.2. Il faut des codes neufs : une variante de plus dans un groupe existant (méthode de
[dc/251-arme-gc-1.md](dc/251-arme-gc-1.md)), un outil après 030E24.

### 2.1 Armes

Requis : ATP sauf mention. Toutes 10 étoiles, YASHA 11. Modèle = entrée d'`ItemModel.afs` GC, au format GJ ; taille
avant conversion.

| Arme | ATP | ATA | Requis | Meules | Spécial | Genre GC | Modèle (octets) |
|---|---|---:|---:|---:|---:|---:|---|
| FLOWEN'S SWORD 00 | 135–243 | 7 | 378 | 12 | 0 | 2 | 158 (5 324) |
| FLOWEN'S SWORD 02 | 200–256 | 5 | 379 | 21 | 0 | 2 | 158 |
| FLOWEN'S SWORD 05 | 211–273 | 17 | 388 | 12 | 0 | 2 | 158 |
| FLOWEN'S SWORD 07 | 300–320 | 34 | 680 | 85 | 13 | 2 | 158 |
| DB's SWORD 01 | 100–143 | 29 | 131 | 14 | 0 | 1 | 153 (3 520) |
| DB's SWORD 08 | 140–168 | 30 | 139 | 9 | 0 | 1 | 153 |
| YAMATO | 380–390 | 40 | 470 | 60 | 18 | **15** | 171 (2 752) |
| ASUKA | 560–570 | 50 | 650 | 30 | 26 | **15** | 172 (3 392) |
| YASHA | 500–550 | 50 | 650 | 0 | 3 | **16** | 157 (2 352) |
| KAMUI | 650 | 55 | 700 | 0 | 33 | **16** | 155 (2 284) |
| RED SCORPIO | 280–300 | 42 | 150 (ATA) | 50 | 26 | **17** | 140 (7 032) |
| MAHU | 120–200 | 40 | 480 (MST) | 9 | 7 | **18** | 175 (1 264) |

- **Spéciaux** : les numéros utilisés (3, 7, 13, 18, 26, 33) ont le même type et la même valeur sur les deux versions.
- **Bonus de stats** : seul FLOWEN'S SWORD en a un (entrée 4), le même numéro que l'arme de la Ver.2.
- **Genres** : la Ver.2 s'arrête à 14. Les genres 15 à 18 demandent donc des animations et un comportement nouveaux,
  ou un genre de remplacement. Précédent : AGITO est de genre 16 sur GC et de genre 1 (sabre) en Ver.2. YASHA et KAMUI
  pourraient faire pareil ; pour MAHU (cartes), rien d'équivalent.
- **Apparence** : sur GC, les répliques partagent le modèle de FLOWEN'S SWORD (000205) et de DB'S SABER (000105). En
  Ver.2, le modèle suit le **groupe** (8C0759A8) : ces deux armes ont l'allure d'une Sword et d'un Saber ordinaires
  (lu dans le code, pas regardé en jeu). Sans modèle à convertir, les répliques auraient donc cette allure ; l'allure
  GC demande les modèles 153 et 158.
- **Place d'un modèle** : 0x1C00 en Ver.2, 0x2000 avec la phase 146. La taille après conversion reste à mesurer, surtout
  pour RED SCORPIO.

### 2.2 Boucliers

Les cinq BARRIER ont la même fiche : DFP 2 (+5), EVP 25 (+5), niveau 5, 7 étoiles, aucune résistance. Les index de bonus
de stats et de techniques sont à 0 : pas d'effet dans la table. Un effet écrit dans le code GC n'a pas été cherché.
Le code 01023A est l'entrée « ???? » de la Ver.2 : insérer avant elle change sa place, à vérifier.

### 2.3 Unités

Cure/Poison a l'effet 22, Cure/Slow l'effet 25. `TItemProUnit` (8C17B884, 8C17B8FC) ne traite que les effets 15 à 21 parmi
les effets particuliers : 22 et 25 ne feraient rien. Il faut du code dans le traitement des états.

### 2.4 Outils

| Outil | Sert à (GC) | En Ver.2 |
|---|---|---|
| Moola | une Cane, Stick, Mace ou Club assez meulée → SUMMIT MOON ; SPIRIT GARMENT → AURA FIELD | les objets d'arrivée existent |
| Parts of EGG BLASTER | Handgun et ses variantes → EGG BLASTER | l'arme existe |
| Amplifier of Resta | RECOVERY BARRIER → RESTA MERGE | MERGE absents |
| Amplifier of Barta | BLUE BARRIER → BARTA MERGE | MERGE absents |
| Amplifier of Zonde | YELLOW BARRIER → ZONDE MERGE | MERGE absents |
| AddSlot | ajoute un emplacement à l'armure | code à écrire |
| Les trois cadeaux | s'ouvrent et donnent un objet tiré au sort | table et code à écrire |

L'ItemPMT de la Ver.2 n'a pas de table de combinaisons : sans code nouveau, ces outils existeraient sans servir.
`item_object_create_funcs` (8C313A34) a 15 entrées : les sous-types 0x0F (AddSlot) et 0x15 (cadeaux) sont en dehors.

## 3. Contraintes communes

| Point | Fait |
|---|---|
| Table des objets | tampon de 0x6800 (26 624 octets) ; 25 184 pris avec DARK BRIDGE, donc 1 440 libres ; ajouter une variante recopie son groupe : à mesurer, agrandir si besoin |
| Identifiants, étoiles, textes | un id neuf par objet, trois tables à prolonger (doc 251 §3) |
| Support | image disque : modèles, textures et textes sont des fichiers du disque |
| Sauvegarde | sur un jeu sans patch, l'objet devient « ???? », sans plantage (vu avec DARK BRIDGE) : essayer sur une copie |
| En ligne | objets à ajouter aux tables DC V2 de newserv ; même image pour tous (V2.5, [14](14-newserv-contenu-ajoute.md)) |
| Accès | même objet caché, il faut un moyen d'essai : la boutique, comme DARK BRIDGE |

## 4. Ordre conseillé

1. DARK BRIDGE (phase 146) : essayée dans Flycast, la méthode marche (doc 251 §7). Reste sa couleur trop vive à éclaircir.
2. FLOWEN'S SWORD et DB's SWORD (6 variantes des groupes 2 et 1), avec l'allure ordinaire ; leurs modèles ensuite.
3. Les cinq BARRIER, données seules.
4. YASHA et KAMUI en genre sabre, comme AGITO.
5. Outils, unités, cadeaux : utiles seulement avec leur code.
6. YAMATO, ASUKA, RED SCORPIO, MAHU : genres absents de la Ver.2.

**État (phase 176, [dc/292](dc/292-objets-temple.md))** : points 1 à 4 faits, 14 objets essayés dans Flycast. Codes DC :
DARK BRIDGE 000B07, FLOWEN'S SWORD 000208 à 00020B, DB's SWORD 000108 et 000109, YASHA 001007, KAMUI 001008, BARRIER 01023A à
01023E. Unités Cure/… faites aussi (phase 177,
[dc/293](dc/293-unites-cure.md)) : 010344 à 010349. Point 6 fait en phase 178
([dc/294](dc/294-armes-genres-absents.md)), avec des classes voisines : YAMATO 000308, ASUKA 000309, RED SCORPIO 000708,
MAHU 000508. Phase 179 ([dc/295](dc/295-combinaisons.md)) :
Moola 030E25 et Parts of EGG BLASTER 030E26, avec leurs combinaisons. Phase 183 ([dc/297](dc/297-merge.md)) : les trois
amplificateurs et RESTA, BARTA, ZONDE MERGE. Phase 185 ([dc/299](dc/299-addslot-cadeaux.md)) : AddSlot,
Easter Egg et Jack-O'-Lantern. Reste Christmas Present, sans objet : ce qu'il donne sert à des mags absents de la Ver.2.

**Non-régression** : `tests/test_donnees_objets.py` contrôle déjà les objets d'origine (ItemPMT, textes, modèles, étoiles,
butin, boutiques). À lancer sur chaque image produite.
