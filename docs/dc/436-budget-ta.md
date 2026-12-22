# 436 — Budget de la zone de paramètres du TA (phase 316)

_2026-12-22. Suite des docs 428 (phase 308) et 429 (phase 309). Code : `ext/temoin316/`, `tools/dc/temoin316.py`. Test :
`tests/test_temoin316.py`. Sonde et scripts de mesure (hors dépôt) : `../scratch/p316/`._

**Remède fait en phase 354 : `464-budget-ta.md`.**

## En bref

- **Non, pas en l'état.** À la Jungle Est, le volume rangé estimé atteint **0x17F3B0** octets : 1,41 fois la zone de la
  puce (0x10F700), et **1,14 fois la taille la plus grande** que Kamui sait lui donner (0x14F700). Des polygones manqueront à
  chaque image de ces vues, sur console.
- Même cas : Jungle Nord (jusqu'à 0x19D4C8, 1,52), Côte de nuit (0x1771A4, 1,38). Au-dessus de 0x10F700 seulement : Côte,
  arène v8. Toutes nos autres cartes tiennent.
- **Le jeu d'origine ne dépasse jamais 0x67984** (Mines 2), soit 38 % de la zone. Nos jungles en demandent 3,5 à 3,7 fois plus.
- La cause : le nombre de sommets (environ 64 000 rangés par image, contre 21 000 au pire de l'épisode 1), pas leur format.
- **Remède le plus fort mesuré : distance d'affichage 800** (−46 % à la Jungle Est, sous 0x10F700 partout). 1500 ne suffit pas
  à la Jungle Est (+1 %), même avec le brouillard du GC.
- Témoin console : option `--temoin-ta`, désactivée par défaut, affiche les débordements comptés par Kamui (§7).

## 1. Ce que fait la console

- Le TA range les polygones d'une image dans une zone de VRAM, `TA_ISP_BASE` à `TA_ISP_LIMIT`. Opaque, translucide et percée s'y
  partagent la place.
- **Taille : 0x10F700 octets par banc.** Lue dans le vidage d'origine (`pso-ram.bin`, `kmi_ta_buffers` 8C5B91D8 : +0 base, +0x1C
  limite) et dans Flycast, jeu d'origine, Ruines 1 : 0x50F700 − 0x400000 et 0x10F700 − 0. Le « 0xCF700 » d'une note de Lieux était
  une valeur posée sans lecture ; il ne vaut pas.
- Au débordement, Kamui compte (8C5B9294), agrandit la zone de 0x2000, jusqu'à **0x14F700** au plus, en prenant la réserve des listes
  d'objets. L'image s'affiche quand même : les polygones de trop manquent. Flycast ne contrôle pas cette limite.

## 2. Méthode

### 2.1 La sonde

Une sonde (C++ compilé par mwshc, `../scratch/p316/sonde/`) est chargée par Lua au démarrage, dans les 16 Mo hauts de Flycast
(option « 32 Mo »). Rien dans l'image. Elle prend le mot 8C38D590 (njWaitVSync → kmRender), comme le chronomètre de la phase 180.

- Image suivante : le pointeur de la liste opaque est détourné de la FIFO du TA vers la RAM haute (0xAD000000).
- Avant kmRender : la liste opaque est décodée, puis recopiée vers la FIFO par les files d'écriture (`pref`). La puce reçoit la même
  chose, dans le même ordre. Translucide et percée sont décodées dans le bloc 8CDB8660.
- Chaque image : octets envoyés par liste, et **volume rangé estimé** ; on garde l'image la plus lourde de chaque vue.
- Contrôle : à la même vue, détour coupé puis remis, la liste opaque a la même taille à 0x100 octets près (jeu d'origine, Ruines 1 ;
  notre image, Jungle Est).
- Piège trouvé : le garde-fou 308 des modèles compilés prend une liste opaque en RAM haute pour la translucide et saute ces modèles.
  La sonde remet les cinq mots d'origine (8C3CEFA0…) pendant la mesure. Une première passe sans cela sous-comptait l'opaque de nos
  cartes (de 0x30000 à 0x70000 octets) : refaite.

### 2.2 Le modèle de rangement

Faits publics sur la puce (lxdream, `tacore.c`, lu, rien recopié) :

- Chaque morceau de bande : en-tête de 12 octets (20 en deux volumes), puis ses sommets.
- Sommet : 12 octets de position, + 8 de coordonnées de texture (4 en UV16), + 4 de couleur, + 4 de couleur d'offset.
  Deux volumes : texture et couleurs deux fois.
- Les bandes sont coupées en morceaux de 3, 4, 6 ou 8 sommets selon la longueur du PCW ; les 2 derniers sommets sont recopiés.
- Un morceau entièrement hors des tuiles (640 × 480) **n'est pas écrit** (« entirely clipped, don't even write the polygon data »).
- Sprites : 84 octets comptés ; volumes modificateurs : 40 par triangle (estimés, très peu présents).

Trois chiffres par image :

| Chiffre | Ce que c'est | Statut |
|---|---|---|
| Envoyé | octets reçus par la FIFO (opaque + translucide + percée) | mesuré |
| Rangé, tout | modèle appliqué à tous les morceaux | déduit du flux réel |
| Rangé, à l'écran | sans les morceaux hors des tuiles : **l'estimation du besoin réel** | déduit du flux réel |

Le test « hors des tuiles » prend la boîte des sommets du morceau : il garde un peu trop. L'estimation est donc plutôt haute.

### 2.3 Le balayage

Comme la 308 : joueur posé au centre des sections (12 au plus, réparties), plus le point d'arrivée, 8 angles, 40 images par vue.
Pic de la carte : la plus lourde des images. Deux passes de la même carte varient de ±10 % (ennemis, caméra en mouvement).

## 3. Le jeu d'origine : la borne « connue bonne »

CDI de l'Enhancement Pack, sans mod, Flycast. Normal, toutes les variantes des cartes lourdes.

| Carte (zone:variante) | Envoyé | Rangé, tout | Rangé, à l'écran | /0x10F700 | /0x14F700 |
|---|---|---|---|---|---|
| Ville (0:0) | 0x26C60 | 0x1FCA4 | 0xE3FC | 0.05 | 0.04 |
| Forêt 1 (1:0) | 0x9C200 | 0x75F24 | 0x513AC | 0.30 | 0.24 |
| Forêt 2 (2:0) | 0x97A80 | 0x70E84 | 0x4E020 | 0.29 | 0.23 |
| Grottes 1 (3:0) | 0x5D9A0 | 0x494BC | 0x32DE0 | 0.19 | 0.15 |
| Grottes 1 (3:1) | 0x60A80 | 0x4B27C | 0x2BED8 | 0.16 | 0.13 |
| Grottes 1 (3:2) | 0x55180 | 0x42578 | 0x2AD74 | 0.16 | 0.13 |
| Grottes 2 (4:0) | 0x831E0 | 0x65BB0 | 0x3ED60 | 0.23 | 0.19 |
| Grottes 2 (4:1) | 0x73E80 | 0x58918 | 0x3C168 | 0.22 | 0.18 |
| Grottes 2 (4:2) | 0x70B40 | 0x56F64 | 0x36C10 | 0.20 | 0.16 |
| Grottes 3 (5:0) | 0xA3420 | 0x79708 | 0x5BFBC | 0.34 | 0.27 |
| Grottes 3 (5:1) | 0x91AE0 | 0x6CECC | 0x5905C | 0.33 | 0.27 |
| Grottes 3 (5:2) | 0x87B20 | 0x6779C | 0x4DAC0 | 0.29 | 0.23 |
| Mines 1 (6:0) | 0xB9400 | 0x89E7C | 0x64E6C | 0.37 | 0.30 |
| Mines 1 (6:1) | 0xC3000 | 0x8CB98 | 0x59FAC | 0.33 | 0.27 |
| Mines 1 (6:2) | 0xB0C20 | 0x8077C | 0x615F0 | 0.36 | 0.29 |
| Mines 2 (7:0) | 0xAB000 | 0x795E8 | 0x56AE0 | 0.32 | 0.26 |
| Mines 2 (7:1) | 0xB2280 | 0x82454 | 0x67984 | 0.38 | 0.31 |
| Mines 2 (7:2) | 0x99260 | 0x6EAE0 | 0x51870 | 0.30 | 0.24 |
| Ruines 1 (8:0) | 0xC3020 | 0x8F960 | 0x58B80 | 0.33 | 0.26 |
| Ruines 1 (8:1) | 0xC1F20 | 0x8F1BC | 0x5D5D4 | 0.34 | 0.28 |
| Ruines 1 (8:2) | 0xD0780 | 0x9975C | 0x64A94 | 0.37 | 0.30 |
| Ruines 2 (9:0) | 0x9DB00 | 0x73998 | 0x41324 | 0.24 | 0.19 |
| Ruines 2 (9:1) | 0xB67A0 | 0x8622C | 0x46CC0 | 0.26 | 0.21 |
| Ruines 2 (9:2) | 0xB1AE0 | 0x81F84 | 0x4B080 | 0.28 | 0.22 |
| Ruines 3 (10:0) | 0xB4AE0 | 0x8B2A8 | 0x53DD8 | 0.31 | 0.25 |
| Ruines 3 (10:1) | 0xC2E80 | 0x96DA4 | 0x59A74 | 0.33 | 0.27 |
| Ruines 3 (10:2) | 0x9F6A0 | 0x7A910 | 0x555C8 | 0.31 | 0.25 |

- **Pic du jeu d'origine : 0x67984 octets rangés à l'écran** (Mines 2, variante 1), soit 0,38 de la zone. Envoyé au plus : 0xD0780
  (Ruines 1, variante 2).
- Le jeu d'origine n'utilise donc que 40 % de sa zone, au pire de ce balayage. Il n'a jamais besoin de l'agrandir.

## 4. Nos cartes

Image de master da0e11d (avec la 309), jeu libre et quêtes. Trié par volume rangé à l'écran.

| Lieu (variante) | Étage | Source | Envoyé | Rangé, tout | Rangé, à l'écran | /0x10F700 | /0x14F700 | /origine |
|---|---|---|---|---|---|---|---|---|
| Jungle Est (4) | 7 | q494 | 0x1FF360 | 0x1AD35C | **0x17F3B0** | **1.41** | 1.14 | 3.7 |
| Jungle Est (4) | 7 | libre | 0x203FC0 | 0x1B2534 | **0x17CDF8** | **1.40** | 1.14 | 3.7 |
| Côte de nuit (27) | 16 | q216 | 0x207F40 | 0x1A3538 | **0x1771A4** | **1.38** | 1.12 | 3.6 |
| Jungle Nord (2) | 6 | libre | 0x2291A0 | 0x1D5F90 | **0x169894** | **1.33** | 1.08 | 3.5 |
| Côte (5) | 9 | libre | 0x1F4D00 | 0x19287C | **0x14771C** | **1.21** | 0.98 | 3.2 |
| Côte (5) | 9 | q494 | 0x1F47E0 | 0x194314 | **0x145610** | **1.20** | 0.97 | 3.1 |
| Côte de nuit (27) | 16 | q201 | 0x1E8920 | 0x18EB14 | **0x142E78** | **1.19** | 0.96 | 3.1 |
| Côte de nuit (27) | 16 | q222 | 0x1F0AE0 | 0x190220 | **0x142668** | **1.19** | 0.96 | 3.1 |
| arène v8 (8) | 14 | q222 | 0x1A00A0 | 0x154A6C | **0x1387E0** | **1.15** | 0.93 | 3.0 |
| arène v8 (8) | 16 | libre | 0x19E520 | 0x1531F8 | **0x136068** | **1.14** | 0.92 | 3.0 |
| Jungle Nord (2) | 6 | q494 | 0x21E300 | 0x1CD644 | **0x12AB4C** | **1.10** | 0.89 | 2.9 |
| Montagne (0) | 8 | libre | 0x1801A0 | 0x135568 | 0x107270 | 0.97 | 0.78 | 2.5 |
| Montagne (0) | 8 | q494 | 0x17AC20 | 0x132138 | 0xF0AE0 | 0.89 | 0.72 | 2.3 |
| Vaisseau v14 (14) | 3 | q494 | 0x19B8C0 | 0x12B87C | 0xECCD8 | 0.87 | 0.71 | 2.3 |
| Vaisseau v13 (13) | 3 | libre | 0x1713A0 | 0x10AD4C | 0xE0DA8 | 0.83 | 0.67 | 2.2 |
| Fonds marins v19 (19) | 10 | libre | 0x1F3460 | 0x191E70 | 0xD7830 | 0.79 | 0.64 | 2.1 |
| Vaisseau v16 (16) | 4 | libre | 0x1717C0 | 0x10A9BC | 0xD3CA8 | 0.78 | 0.63 | 2.0 |
| Fonds marins v19 (19) | 10 | q494 | 0x1D3880 | 0x17DA44 | 0xD3C6C | 0.78 | 0.63 | 2.0 |
| Fonds marins v21 (21) | 11 | libre | 0x1D5FE0 | 0x184F34 | 0xBB5E4 | 0.69 | 0.56 | 1.8 |
| CCA (3) | 5 | q494 | 0x1142A0 | 0xEF368 | 0xB37FC | 0.66 | 0.54 | 1.7 |
| CCA (3) | 5 | libre | 0x111BC0 | 0xED400 | 0xB3310 | 0.66 | 0.53 | 1.7 |
| Vaisseau v15 (15) | 4 | q222 | 0x121A40 | 0xD2624 | 0x9F7D8 | 0.59 | 0.48 | 1.5 |
| arène v6 (6) | 12 | libre | 0x12E920 | 0xFE21C | 0x88120 | 0.50 | 0.41 | 1.3 |
| Temple v12 (12) | 2 | libre | 0xF1C60 | 0xB5AB0 | 0x79284 | 0.45 | 0.36 | 1.2 |
| arène v7 (7) | 14 | libre | 0xA9060 | 0x94FD0 | 0x6EE6C | 0.41 | 0.33 | 1.1 |
| Fonds marins v18 (18) | 13 | libre | 0x936C0 | 0x89490 | 0x6A258 | 0.39 | 0.32 | 1.0 |
| Temple v12 (12) | 2 | q222 | 0xE6420 | 0xACF0C | 0x5D2B4 | 0.34 | 0.28 | 0.9 |
| Temple v10 (10) | 1 | libre | 0xB1D40 | 0x80E50 | 0x57480 | 0.32 | 0.26 | 0.8 |
| Tour (17) | 17 | q222 | 0x772E0 | 0x61F2C | 0x52360 | 0.30 | 0.25 | 0.8 |
| Temple v11 (11) | 2 | q494 | 0xC3DE0 | 0x929B4 | 0x49AC4 | 0.27 | 0.22 | 0.7 |
| Tour (17) | 17 | q494 | 0x81100 | 0x68B7C | 0x3724C | 0.20 | 0.16 | 0.5 |

- Jungle Est, Jungle Nord, Côte de nuit : au-dessus de 0x14F700 dans au moins une passe. D'autres passes de la même carte
  (§6.1, distance d'origine) : Jungle Nord 0x19D4C8 (1,52), Jungle Est 0x184900 (1,43).
- q239 (Côte de nuit) : joueur posé sous le sol à la première passe, vue fausse ; non refaite. q216 : seule la Côte de nuit
  a été balayée dans la deuxième passe.
- Envoyé à la puce : 0x1F0000 à 0x229000 octets dans les jungles. Les pics de Lieux (opaque + translucide au vblank, notre
  image) sont du même ordre : Jungle Nord 0x221640, Jungle Est 0x1FF520 ; vérifié ici : 0x2291A0 et 0x203FC0.

Le volume rangé est plus petit que l'envoyé (−25 à −40 %) : morceaux hors écran écartés, sommets rangés en 20 à 28 octets
au lieu de 32 envoyés. L'envoyé seul surestime donc le besoin ; il ne faut pas le comparer à 0x10F700.

## 5. Ce qui dépasse

| Carte | Rangé à l'écran (pire passe) | Contre 0x10F700 | Contre 0x14F700 | Contre l'origine |
|---|---|---|---|---|
| Jungle Nord (étage 6) | 0x19D4C8 | 1,52 | **1,23** | 4,0 |
| Jungle Est (étage 7) | 0x184900 | 1,43 | **1,16** | 3,7 |
| Côte de nuit (étage 16) | 0x1771A4 | 1,38 | **1,12** | 3,6 |
| Côte (étage 9) | 0x14771C | 1,21 | 0,98 | 3,2 |
| Arène v8 (étages 14 et 16) | 0x1387E0 | 1,15 | 0,93 | 3,0 |
| Montagne (étage 8) | 0x107270 | 0,97 | 0,78 | 2,5 |

- Au-dessus de 0x14F700 : la zone ne peut plus grandir, les polygones envoyés après la limite manquent. Lesquels : ceux de la fin
  des listes (translucide et percée passent après l'opaque, donc l'eau, le feuillage et les personnages translucides d'abord).
- Entre 0x10F700 et 0x14F700 : les premières images débordent, Kamui agrandit la zone de 0x2000 par débordement. Il prend sur la
  réserve des listes d'objets : un débordement de ces listes peut suivre (compteur `o` du témoin).
- Toutes les autres cartes, jeu d'origine compris, restent sous 0x10F700. Montagne en est à 3 % près.
- La part opaque seule dépasse déjà le pire total de l'origine (Jungle Est 0xCE8B4, Fonds marins 0xC4F24).

## 6. Remèdes chiffrés

Gains mesurés ou estimés à la vue la plus lourde, en octets rangés à l'écran. Rien n'est fait dans cette phase.

### 6.1 Distance d'affichage (mesuré)

`TScene_update_section_visibility` (8C031C98) dessine une section si son centre est à moins de la distance de la carte (flottant à
+4 de la racine du n.rel) et dans le cône de vue ; une section dont le rayon contient la caméra est toujours dessinée. Valeurs
relevées par la coordination : origine 600 à 800 (Vaisseau 1500) ; nos jungles 3000 à 5000. Mesure : le flottant réécrit en
mémoire, même balayage.

| Carte | Distance | Envoyé | Rangé à l'écran | /0x10F700 | Gain | Part ≤ 800 | Part ≤ 1600 |
|---|---|---|---|---|---|---|---|
| 5:3 | 5000 | 0x10C0C0 | 0xB3104 | 0.66 | +0 % | 0x1CB4C (16 %) | 0x39E70 (32 %) |
| 5:3 | 1500 | 0x109D40 | 0xB1E50 | 0.66 | -1 % | 0x1CE04 (16 %) | 0x39E10 (33 %) |
| 5:3 | 800 | 0xEBB80 | 0x98524 | 0.56 | -15 % | 0x184BC (16 %) | 0x24738 (24 %) |
| 6:2 | 3000 | 0x229AA0 | 0x19D4C8 | 1.52 | +0 % | 0x7754C (28 %) | 0x19597C (98 %) |
| 6:2 | 1500 | 0x201700 | 0x1541A0 | 1.25 | -18 % | 0x962C0 (44 %) | 0x150BAC (99 %) |
| 6:2 | 800 | 0x18C2A0 | 0xFEAB4 | 0.94 | -38 % | 0xBF064 (75 %) | 0xFB5A4 (99 %) |
| 7:4 | 5000 | 0x204480 | 0x184900 | 1.43 | +0 % | 0xB39FC (46 %) | 0x17F0EC (99 %) |
| 7:4 | 1500 | 0x20AE00 | 0x18A3C0 | 1.45 | +1 % | 0xB0614 (45 %) | 0x183B98 (99 %) |
| 7:4 | 800 | 0x1942A0 | 0xD0978 | 0.77 | -46 % | 0xB5A8C (88 %) | 0xCC34C (99 %) |
| 8:0 | 3000 | 0x180520 | 0x10665C | 0.97 | +0 % | 0x31FF4 (19 %) | 0xC2F80 (75 %) |
| 8:0 | 1500 | 0x1654A0 | 0xD6BDC | 0.79 | -18 % | 0x6A404 (50 %) | 0xD34F8 (99 %) |
| 8:0 | 800 | 0xEBF00 | 0x7DA34 | 0.46 | -52 % | 0x6D6E0 (89 %) | 0x7A56C (99 %) |
| 9:5 | 3000 | 0x1D4340 | 0x134DE8 | 1.14 | +0 % | 0x57DA8 (28 %) | 0xF3600 (80 %) |
| 9:5 | 1500 | 0x183900 | 0xED020 | 0.87 | -23 % | 0x6B7E8 (45 %) | 0xE5054 (97 %) |
| 9:5 | 800 | 0xDEC60 | 0x8B40C | 0.51 | -55 % | 0x7CCA0 (92 %) | 0x862D0 (98 %) |
| 16:27 | 3000 | 0x1E8920 | 0x142E78 | 1.19 | +0 % | 0x5E310 (30 %) | 0xF87E8 (79 %) |
| 16:27 | 1500 | 0x184440 | 0x100194 | 0.94 | -21 % | 0x7ABD0 (48 %) | 0xF97A0 (98 %) |
| 16:27 | 800 | 0xF0340 | 0x8ADE0 | 0.51 | -57 % | 0x77F4C (88 %) | 0x87C78 (99 %) |

« Part ≤ 800 » : octets rangés dont le sommet le plus proche du morceau est à moins de 800 de la caméra (z du TA). C'est ce qui
resterait si les sections étaient assez fines pour couper exactement à cette distance.

- **800 : −38 à −57 % dans les jungles ; tout passe sous 0x10F700** (Jungle Nord 0,94, Jungle Est 0,77). C'est la valeur des
  Forêts et Ruines d'origine.
- **1500 : −18 à −23 %, sauf la Jungle Est (+1 %)** : ses sections sont grosses (rayon 201 à 612) et toute sa géométrie est à
  moins de 1600 (99 %). Jungle Est et Jungle Nord restent au-dessus de 0x14F700 ou tout près.
- CCA : peu de gain (−15 % à 800) ; sa géométrie est loin, dans de grosses sections.

### 6.2 Brouillard

- Le brouillard ne change pas le volume : il est appliqué par pixel, après le rangement. Il ne fait ni gagner ni perdre de VRAM.
- Il sert à cacher la coupure. Le brouillard GC de la Jungle finit à 1500 (doc 255 §2.4) ; nous avons celui du Temple (4000).
  Avec une distance de 1500, le brouillard GC cache la coupure ; avec 800, il faudrait un brouillard plus court (fin vers 800)
  pour ne pas voir les salles apparaître.

### 6.3 Découper les sections du n.rel (estimé)

- Avec la distance 800, la Jungle Est garde 0xD0978 ; la part ≤ 800 de la vue d'origine est 0xB39FC. Des sections fines
  feraient gagner environ **0x1D000 de plus (−8 %)**, à 800.
- À 1500, la découpe n'aide pas la Jungle Est : 99 % de sa géométrie visible est à moins de 1600.
- Conclusion : la découpe des sections aide peu seule ; elle rend la distance 800 plus propre (moins de grosses salles qui
  apparaissent d'un coup).

### 6.4 Format et bandes (estimé sur l'image la plus lourde)

| Remède | Jungle Est | Jungle Nord | Côte | Côte de nuit (q216) |
|---|---|---|---|---|
| Sommets UV16 partout (−4 octets par sommet texturé) | −0x22CD2 (−9 %) | −0x2449C (−10 %) | −0x1D0A6 (−9 %) | −0x21511 (−9 %) |
| Bandes idéales (une seule longue bande par objet ; borne haute) | −0x46A9A (−18 %) | −0x4EFC2 (−22 %) | −0x50262 (−24 %) | −0x58F60 (−24 %) |
| Longueur de bande du PCW à 6 triangles | 0 (déjà 6 partout) | 0 | 0 | 0 |

- Bandes actuelles : 5 à 7 sommets en moyenne (3 à 5 triangles). Chaque bande coûte un en-tête et 2 sommets de plus. Une
  conversion qui fait des bandes plus longues (« stripify ») gagne au plus la ligne ci-dessus.
- UV16 : perte de précision des coordonnées de texture (16 bits hauts du flottant) ; à vérifier sur les textures répétées.
- Octets par sommet rangé : 22 en moyenne, comme l'épisode 1. Le format n'est pas la cause.

### 6.5 Moins de géométrie (non mesuré)

- La Jungle Est range environ 64 000 sommets par image (opaque 39 000, translucide 32 000 sur la pire vue), l'épisode 1 au plus 21 000.
- La moitié environ est translucide (feuillage, eau). Passer en « percée » ne change pas le volume : même zone.
- Simplifier les modèles lointains (LOD) ou retirer du feuillage : gain proportionnel aux sommets retirés.

### 6.6 Ce qu'il faut pour tenir

| Carte | Pire rangé | Pour 0x10F700 | Pour 0x14F700 | Combinaison qui suffit (estimée) |
|---|---|---|---|---|
| Jungle Est | 0x184900 | −30 % | −14 % | distance 800 seule (−46 %) ; ou UV16 + bandes (−27 %) pour 0x14F700 |
| Jungle Nord | 0x19D4C8 | −34 % | −19 % | distance 800 (−38 %) ; 1500 + UV16 + bandes (environ −45 %) |
| Côte de nuit | 0x1771A4 | −28 % | −11 % | distance 1500 + UV16 (−30 %) ; 800 (−57 %) |
| Côte | 0x14771C | −17 % | 0 | distance 1500 (−23 %) |
| Arène v8 | 0x1387E0 | −13 % | 0 | UV16 + bandes (environ −30 %) ; une seule section : la distance n'aide pas |

Une marge est conseillée : l'origine reste à 38 % de la zone. Viser 0x10F700 avec la distance 800 et un brouillard court donne le
même rapport que le jeu d'origine (Forêts et Ruines à 800).

## 7. Témoin pour console (`--temoin-ta`)

- Option de construction de l'image commune (`tools/dc/zone249.py … --temoin-ta`). **Absente par défaut** : sans elle, la chaîne ne
  reçoit rien et l'image est celle d'avant la phase (`tests/test_temoin316.py`).
- Avec : en haut à droite, une ligne `TA n o TAILLE`, verte sans débordement, rouge sinon.
  - `n` : débordements de la zone de paramètres depuis le démarrage (8C5B9294) ;
  - `o` : débordements des listes d'objets (8C5B9290) ;
  - `TAILLE` : taille courante de la zone, en hexa (limite − base, le plus grand des deux bancs). 10F700 au départ, 14F700 au plus.
- Un mot du jeu : vtable de `TWindowCtrlMain` (render, 8C280B70), comme le chronomètre de la phase 180.
- Essai Flycast (image de master da0e11d construite avec l'option, piste 3 hors dépôt) : la ligne `TA 0 0 10F700` s'affiche en vert,
  en ville du Labo et à la Jungle Est. Flycast ne déborde jamais : les compteurs restent à 0. Le vrai essai est sur console
  (`docs/TODO-essais.md`).

## 8. Limites

- Le modèle de rangement vient d'un émulateur (lxdream), pas d'une mesure sur console. Le témoin le vérifiera.
- Les vues sont celles du balayage : une vue plus chargée peut exister. Le pic d'origine est mesuré de la même façon.
- Les quêtes ajoutent leurs objets et PNJ ; tous les étages des quêtes n'ont pas été balayés (§4).
- Flycast affiche tout : aucun essai ne montre ici ce qui manquerait à l'écran.
