# 644 — Attributs des monstres et confusion, comme sur GC (phase 498)

Spec : [`specs/498-attributs/spec.md`](../../specs/498-attributs/spec.md). Demande de l'utilisateur : une capture montrait Olga Flow « Native ».

## 1. Relevé

Sur GC, l'attribut est un mot de l'objet (+0x2E4), écrit par 800195A0 (OU logique) ; sur DC, +0x2BC, écrit par
`entity_set_attribute_*` (8C05B9C0..8C05B9FC). Chaque appel GC (71 fonctions dans l'export Ghidra de `PsoV3.dol`) a été comparé à
l'attribut que pose notre code pour la même classe. Bits : 1 Native, 2 A.Beast, 4 Machine, 8 Dark.

Identiques (rien à faire) : Gibbon Ul/Zol 1, Gee 1, Gibbles 1 (+0x10), Gi Gue 1 (+0x10), Gol Dragon 1 ; Merillia 2, Mericarol 2 (+0x10),
Dolmolm 2, Barba Ray 2 (et ses jointures), Gal Gryphon 2 ; Sinow Berill 4, Sinow Zoa 4, Recobox et Recon 4, Epsilon (corps et gardes) 4 ;
Delbiter 8, Deldepth 8, Ill Gill 8, Morfos 8, Del Lily 8. Les classes de l'épisode 1 gardent celles du DC, égales au GC.

Olga Flow, seconde forme : l'attribut change pendant le combat (faiblesse tirée parmi les quatre), comme sur GC ; « Native » à un moment
donné est normal.

## 2. Écarts corrigés

| Classe GC | GC | Avant | Fichier |
|---|---|---|---|
| TBoss6Type1 (Olga Flow, 1re forme) | 8 Dark | 0 | `ext/enemy193a/olga1.cpp` |
| TBoss6Mine (mines de la 1re forme) | 8 Dark | 0 | `ext/enemy193a/olga1_fx.cpp` |
| TBoss6MagMine (mines de la 2e forme) | 8 Dark | 1 Native | `ext/enemy193b/olga2_fx.cpp` |
| TBoss7Crawfish (Pig Ray, Ul Ray) | 2 A.Beast | 0 | `ext/enemy173/crawfish.cpp` |

Sans attribut, aucun bonus d'arme en % (Native %, A.Beast %, Machine %, Dark %) ne s'appliquait contre eux.

## 3. Confusion

Le bit 0x10 du GC n'est lu qu'à un endroit : `TObjAction_inflict_confusion` (800157D8) ne fait rien s'il est posé. Gi Gue (0x11),
Gibbles (0x11) et Mericarol/Merikle/Mericus (0x12) sont donc insensibles à la confusion sur GC. Le DC n'a pas ce test
(`TObjAction_inflict_confusion`, 8C046CE0). Leur vtable reçoit une fonction vide à l'emplacement 56 (inflict_confusion) ; rien d'autre
ne change. La mise à jour réseau de l'état (TObjEnemy_v87, bit 0x10) passe par le même emplacement : même effet à plusieurs.

## 4. Essais

- Suite complète : 1574 tests, 0 échec. Tests lents des modules touchés (enemy167a/b, enemy173, enemy193, 193a/b/c, zone167) : 0 échec.
- Image d'essai (master 21dbf7c + 498, `zone249.py build`) : « contrôle : OK », 0 matériau mal aligné.
- Flycast strict, hors ligne, Olga Flow en Normal (banc `scratch/p498/olga_photo.py`, hors dépôt) : voir §5.

## 5. Olga Flow en Flycast strict

Image d'essai, hors ligne, Normal, une console, RAcaseal niveau 200 au pistolet (banc `olga368.images` : face à la forme, tirs, cercle de
l'âme). Relevé en mémoire (+0x2BC) :

- première forme (4 900 PV) : **Dark** ;
- seconde forme (6 500 PV) : Native au relevé, puis la faiblesse tirée par le combat ; la fenêtre de cible affiche « Attribute:Native » ;
- Mag de la seconde forme (490 PV) : l'attribut de la forme, comme sur GC (TBoss6Mag recopie une valeur du parent) ;
- mines de la seconde forme (50 PV) : **Dark** ;
- un objet de 6 500 PV présent dès l'entrée, sans attribut : le contrôleur de la scène, hors de portée des coups. Sur GC, il n'a pas
  d'appel 800195A0 non plus.

8 avertissements « P484 » dans le journal de Flycast, autant que sur les essais de l'image i8 : rien de neuf.

## 6. Image finale

`zone249.py build` sur 7583372, mêmes options qu'i8 (quêtes servies de la 483) : « contrôle : OK », 0 matériau mal aligné,
extension 506 496 sur 523 264 (marge 16 768), track03 `2bd4ca78dce3fe9635fb1ada2e94b421dc27a874`. Journal de construction égal à
celui d'i8, sauf trois adresses de tables décalées de 32 octets.
