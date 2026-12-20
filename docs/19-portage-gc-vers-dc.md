# 19 — Étude et plan : porter PSO Ep1&2 (GameCube) sur Dreamcast

_2026-12-20. **Étude et plan : rien n'est programmé.** Question de l'utilisateur : faire l'inverse du chantier actuel, partir du
jeu GameCube et l'amener sur Dreamcast, avec le code bas niveau de la version DC et nos optimisations._
_Périmètre donné par l'utilisateur : des fonctions peuvent être retirées, par exemple le **multijoueur local**._

**Mesuré** : sorti d'un script ou lu dans le code. **Supposé** : déduit, à vérifier. **Estimation** : ordre de grandeur.

## 1. Réponse courte

**C'est faisable, mais pas en recompilant le jeu GameCube tel quel.** Nous n'avons pas son source. Nous avons mieux : le
source exact de la Ver.2, et la preuve que le GC est ce même source, enrichi.

Le plan est donc de **reconstruire le jeu GC à partir du source DC** : on prend chaque fonction DC, on y reporte ce que le GC a
changé, on ajoute ce qu'il a créé, et on lie le tout avec les bibliothèques Dreamcast.

| Question | Réponse |
|---|---|
| Le bas niveau est-il séparable ? | **Oui, très bien.** Le jeu GC parle à Ninja, comme le DC (§3) |
| La mémoire suffit-elle ? | Oui pour presque tout. **Fonds marins** : il faut plusieurs réductions (§5) |
| Le processeur suffit-il ? | **Inconnu** pour les grandes cartes. À mesurer sur console avant de s'engager (§6) |
| Le plus gros travail ? | Environ 4 000 fonctions à comparer, 8 600 à écrire ou à reconnaître (§4) |
| Le plus gros risque ? | Unifier notre source, écrit en morceaux indépendants (§7) |

## 2. Trois chemins

| | Chemin | Avis |
|---|---|---|
| A | **Traduire la machine** : convertir le PowerPC en SH-4 automatiquement | **Non.** 4,35 Mo de code PowerPC, qui grossirait encore, pour 16 Mo de RAM. GC gros-boutiste, DC petit-boutiste : chaque accès mémoire serait à inverser |
| B | **Recompiler le C sorti de Ghidra** pour le GC | **Non.** Ce C n'a ni vrais types ni vraies classes. 15 800 fonctions sur 27 300 y sont sans nom |
| C | **Source DC + différences du GC** | **Oui.** 98,8 % du code de jeu DC est en source exacte ; jeu jouable à chaque étape |

Le chantier actuel (contenu Ep2 ajouté par une extension) et le chemin C partagent presque tout : convertisseurs, monstres,
boss, zones. La différence est le but :

| | Chantier actuel | Portage GC |
|---|---|---|
| Base | Ver.2, exécutable d'origine + extension | exécutable entièrement relié |
| Règles du jeu | Ver.2 | GC : équilibrage, objets, techniques, quêtes |
| Compatible avec la Ver.2 en ligne | oui, hors contenu ajouté | **non** |
| Mémoire prise | 512 Kio réservés | rien de réservé, code mort retiré |

**Le travail déjà fait n'est pas perdu** : environ 30 000 lignes de C++ dans `ext/` (monstres, boss, objets) se réutilisent.

## 3. Le bas niveau : la bonne surprise

`tools/study/portage_inverse.py`, sur les 24 059 fonctions du jeu GC (mesuré) :

- **6 fonctions** seulement écrivent des sommets directement à la puce graphique (2,4 Ko avec leurs appelants).
- **Environ 88 fonctions** (22 Ko) appellent la bibliothèque graphique GX : caméra, lumières, effets d'écran. À réécrire avec Ninja.
- Aucun calcul vectoriel propre au GC, aucune gestion de cache.
- Tout le reste passe par **525 fonctions du SDK**, appelées depuis 2 966 fonctions.

| Bloc GC | Contenu | Fonctions | Appels |
|---|---|---:|---:|
| 803Dxxxx | **Ninja pour GC** | 140 | 9 341 |
| 8039xxxx | C standard, C++ | 29 | 1 405 |
| 803Exxxx | suite de Ninja, dessin | 70 | 866 |
| 8036 à 8038 | système, GX | 126 | 402 |
| 803Cxxxx | CRI : musique, fichiers | 34 | 151 |
| reste | son MusyX, carte mémoire, réseau, navigateur | 126 | 203 |

Ninja existe des deux côtés. Un appariement automatique relie déjà 122 fonctions, soit **72 % des appels**, à leur jumelle DC :
`njPushMatrixEx`, `njRotateY`, `njSetTexture`, `njSin`, `njCnkSimpleDrawModel`… Les noms sont à confirmer un par un.

| Service | Sur GC | Remplacé par |
|---|---|---|
| Dessin, matrices | Ninja GC sur GX | Ninja du Katana, déjà lié au jeu DC |
| Modèles GJ | listes GX | modèles chunk, convertis par `gj2nj` |
| Textures CMPR | 24 Mo partagés | PVR, en VRAM séparée |
| Musique, films | CRI ADX, Sofdec | mêmes produits, version DC |
| Bruitages | MusyX, 12 Mo | banques MLT, 2 Mo |
| Sauvegarde | carte mémoire GC | VMU |
| Réseau | pile TCP d'ACCESS | pile du jeu DC |
| Mémoire auxiliaire (ARAM) | données du jeu | rien d'équivalent : tas ou disque (§5) |
| Manettes, clavier | 4 ports | code DC |

**Règle** : pour tout ce qui touche la machine, on garde la fonction DC. Le code GC ne sert que pour le jeu.

## 4. Le code du jeu : ce qui change vraiment

Les 24 059 fonctions du jeu GC, 3,53 Mo (mesuré ; le classement est un **indice**, pas une preuve : il compare appels,
constantes et taille) :

| État | Fonctions | Octets PPC | Travail |
|---|---:|---:|---|
| jumelle DC, rien ne les distingue | 2 806 | 357 896 | garder le source DC |
| jumelle DC, courte, sans indice | 1 605 | 69 464 | garder, contrôle rapide |
| jumelle DC, proche | 2 431 | 799 904 | comparer, reporter les écarts |
| jumelle DC, remaniée | 1 158 | 325 436 | comparer de près |
| jumelle DC, sans indice | 360 | 86 516 | comparer |
| sans jumelle, répétition d'une autre | 7 108 | 354 584 | une seule fois chacune |
| **sans jumelle, distincte** | **8 591** | **1 535 728** | nouvelle, ou jumelle pas encore trouvée |

- La dernière ligne est la grande inconnue. Le DC a lui-même 6 761 fonctions (723 Ko) sans jumelle : une partie se correspond.
- **Sûrement nouveau** : 327 classes propres au GC, 460 Ko PPC. Une partie est déjà dans `ext/` : les monstres des zones faites et trois des quatre boss.

### Ce qu'on retire

| Retiré | Pourquoi | Gain mesuré |
|---|---|---|
| **Multijoueur local** (écran partagé, défi à 4) | quatre rendus par image ; demande de l'utilisateur | 16 classes, 25 Ko PPC ; 54 Mo de fichiers allégés |
| Écrans GC du menu (`TAd…GC`) | on garde ceux du DC, plus le choix de l'épisode | 77 classes, 77 Ko PPC |
| Carte mémoire, horloge, logos | remplacés par le VMU | 8 classes, 8 Ko PPC |
| Navigateur intégré | DC : menu d'options d'origine | 19 Mo de disque |
| Liaison Game Boy Advance | pas de port | un fichier de 183 Ko |
| Éditeurs de debug restés dans le DC | inutiles en jeu | 44 Ko de SH-4 |

Les classes d'écran et de multijoueur retirées font 110 Ko, soit **un quart du code propre au GC**.
Une fonction retirée est **absente du menu**, pas seulement bloquée. Son code n'est pas lié.

## 5. Mémoire

### Budget

Le DC laisse **4,25 Mo** à une zone (doc 11 §2.4). Le portage GC en reprend un peu :

| Poste | Effet |
|---|---:|
| code plus gros : 3,53 Mo PPC / 1,57 = 2,25 Mo de SH-4, contre 1,96 | −0,29 Mo (majorant : sans retrait) |
| `obj_heap` et `alt_heap` aux tailles GC | −0,14 Mo |
| plus d'extension réservée | 0 (elle coûterait 0,52 Mo aujourd'hui) |
| **reste pour une zone** | **environ 3,83 Mo** (estimation) |

| Zones (tas, doc 11) | Besoin | Marge sans réduction |
|---|---:|---:|
| Barba Ray, Gol Dragon, Tour, Vaisseau, Temple | 1,34 à 2,94 | +0,9 et plus |
| Gal Gryphon, CCA, Côte de nuit, Montagne, Labo | 3,00 à 3,39 | +0,4 à +0,8 |
| Olga Flow, Jungle Nord, Côte | 3,72 à 3,78 | +0,05 à +0,1 : **trop juste** |
| Jungle Est | 3,98 | −0,15 |
| Fonds marins bas, haut | 4,21, 4,43 | −0,4, −0,6 |

### Réductions, dans l'ordre

Avec un exécutable relié depuis le source, on peut modifier des choses que l'extension ne pouvait pas atteindre.

| # | Réduction | Gain | Coût |
|---|---|---:|---|
| M1 | **Mouvements des joueurs à la demande**. Le GC les lit par morceaux dans l'ARAM ; le DC garde 1,89 Mo en RAM | jusqu'à 1,4 Mo (supposé) | fort |
| M2 | Monstres de l'étage seulement, pas ceux de toute la famille de zones | 0,3 à 0,8 Mo (supposé) | moyen |
| M3 | Placements de l'étage courant seulement (le GC les met en ARAM) | environ 0,25 Mo (supposé) | moyen : l'état des autres étages doit rester |
| M4 | Police réduite aux caractères utiles | jusqu'à 0,5 Mo (supposé) | moyen ; japonais perdu |
| M5 | Tampon de démo libéré, une seule lecture de musique | 0,13 + 0,18 Mo | faible |
| M6 | Compilation du décor bornée (déjà dans nos outils) | compris dans les chiffres | fait |
| M7 | Cartes allégées `nm.rel` du mode 4 joueurs, pour les Fonds marins | environ 0,3 Mo | faible ; décor moins détaillé |

M5 + M2 suffisent à toutes les zones sauf les Fonds marins. Ceux-ci demandent M1, ou M2 + M3 + M5.
M1 a un piège : les mouvements ne doivent **jamais** être lus sur le disque pendant un combat. Charger par classe présente,
au changement d'étage.

Les autres mémoires :

- **Textures** : pas de problème, 2,42 Mo au plus pour 2,95 Mo de place.
- **Son** : 0,78 à 0,83 Mo de place pour la zone. Il faut du 11 kHz, et un tri pour Olga Flow.
- **Piles et tas d'objets** : à suivre par un compteur affiché en test.

## 6. Vitesse

Le GC tourne à 485 MHz, la Dreamcast à 200 MHz. Les deux versions visent 30 images par seconde (33,3 ms).

- La logique des zones de l'épisode 1 est la même : elle tient déjà sur DC.
- **Le vrai doute est le décor.** Les cartes Ep2 ont 1,5 à 2 fois plus de triangles. Nous n'avons **aucune mesure sur console**.
- La Ver.2 ralentit déjà sur la vraie console avec 3 PNJ et beaucoup de monstres (phase 180).

Ce que la phase 180 nous a appris :

| Piste | Résultat |
|---|---|
| Recompiler avec un compilateur plus récent | presque rien : 1 % de la logique |
| **Réécrire le test des murs** | fait, mêmes résultats au bit près ; image entière −7 à −21 % en foule (simulé, pas mesuré sur console) |
| Chemins des PNJ calculés une image sur deux | gain réel en foule ; change leur comportement |
| Recherche du sol | 24 % de la logique ; pas encore réécrite |
| Changer les calculs flottants « équivalents » | interdit : le dernier bit change, donc la position |

À ajouter pour les grandes cartes :

1. **Découper les cartes** en sections plus petites, pour ne dessiner que ce qui se voit.
2. **Fusionner les bandes de triangles** et trier par texture dans le convertisseur.
3. **Écarter tôt** les sections hors de la vue, avant tout calcul de matrice.
4. Modèles et animations simplifiés au loin, avec l'accord de l'utilisateur sur photos.
5. Ranger côte à côte les fonctions les plus appelées : possible, puisqu'on relie tout.

## 7. Les risques

| # | Risque | Parade |
|---|---|---|
| R1 | **Notre source n'est pas un projet.** 1 149 fichiers d'essai, chacun avec ses classes. 2 576 types, dont 869 sous plusieurs formes. `TObjPlayer` en a 46 (mesuré) | chantier P1 : des en-têtes uniques, tirés de `symbols/` et vérifiés par le sha1 |
| R2 | **Les données DC n'ont pas de source** : 966 Ko repris de l'image | table des pointeurs déjà complète (136 185 mots) ; mettre en source seulement les tables qui grandissent |
| R3 | Taille d'une classe changée : toutes ses filles se décalent | garder les tailles DC des bases ; nouveaux champs en fin de classe feuille ou dans une table à part |
| R4 | Trop lent sur console | mesurer d'abord (P0), avant tout gros travail |
| R5 | Erreur en reportant un écart du GC | faire tourner l'original GC et la copie DC côte à côte (§8) |
| R6 | Disque trop plein | §9 |
| R7 | Pas de GameCube ni d'émulateur ici | comparaison visuelle impossible sans Dolphin : demander l'accord de le télécharger |
| R8 | Appariement faux : 2 erreurs sur 563 contrôlées | relire la paire avant de reporter |

## 8. Vérifier le travail

Trois filets, du plus simple au plus complet :

1. **Fonction contre fonction.** `qemu-ppc` et `qemu-sh4` sont installés. On exécute la fonction GC et sa version DC avec les
   mêmes entrées, puis on compare les sorties champ par champ. Il faut traduire les structures (table GC ↔ DC : 4 078 champs)
   et l'ordre des octets. Les sauvegardes de registres propres au GC (`psq_st`) sont à remplacer avant l'essai.
   L'égalité au bit près n'est pas toujours possible : le GC fusionne multiplication et addition (2 206 fois dans le jeu). Fixer une tolérance par champ.
2. **Le jeu DC comme témoin.** Nos tests (invariants, scènes de référence, jeu piloté) tournent sur chaque image. Un écart
   doit être **déclaré**, avec sa cause dans le GC.
3. **Le jeu réel** : Flycast à chaque étape, console à chaque jalon.

Chaque fonction changée porte son adresse GC en commentaire. Le code est **écrit par nous** d'après la lecture ; aucune ligne
reprise de pso-gc ni du SDK.

## 9. Disque

Place d'un GDI : 504 000 secteurs, soit 1 032 Mo. Fichiers du GC : 1 426 Mo (mesuré).

| Poste | Mo |
|---|---:|
| fichiers GC | 1 426 |
| navigateur, exécutables, fichiers « 4 joueurs », banques MusyX | −134 |
| banques DC, conversions (cartes Ep2 : −17 % mesuré) | environ −30 |
| **sous-total** | **environ 1 260** |
| place | 1 032 |
| **à gagner** | **environ 230** |

Les films font 347 Mo à eux seuls : la fin 123, deux ouvertures 85 et 57. Garder une seule ouverture et réencoder le reste
suffit. Les langues inutilisées ne rendent qu'environ 11 Mo. **Un CD-R (CDI) est exclu** : il faut un GDI et un lecteur GDEMU ou
équivalent.

## 10. Plan d'action

Un **lot** est le travail d'un agent en une séance. Les nombres de lots sont des estimations.

### P0 — Savoir si ça vaut la peine (5 à 7 lots). **Point d'arrêt**

| Lot | Contenu | Fini quand |
|---|---|---|
| P0.1 | Version DC entièrement reliée, **avec tout le code déplacé** d'un bloc | elle démarre et les tests passent : aucun pointeur oublié |
| P0.2 | Mesure sur **vraie console** des zones Ep2 déjà faites : Jungle Est, Côte, Montagne, avec `FrameTimes` | temps processeur et graphique notés |
| P0.3 | Banc GC / DC du §8 sur 20 fonctions, dont 5 remaniées | il voit une panne mise exprès |
| P0.4 | Relire 100 paires tirées au hasard dans chaque état du §4 | part réelle de fonctions vraiment changées |
| P0.5 | Inventaire des 8 591 fonctions sans jumelle, par famille | vrai volume de code nouveau |

**On continue si** Jungle Est tient 30 images par seconde sur console en terrain normal, ou s'il manque moins d'un tiers du
temps. Sinon, on fait d'abord les points 1 à 3 du §6.
P0.2 ne demande presque rien de neuf : réunir une image Ep2 et l'affichage des temps (`chrono180`). **C'est le premier essai à faire.**

### P1 — Un vrai projet (12 à 18 lots)

| Lot | Contenu |
|---|---|
| P1.1 | En-têtes uniques pour le tronc : `TObject` … `TObjEnemy`, `TObjPlayer`, `TWindowBase` |
| P1.2 | Les unités passent sur ces en-têtes, famille par famille ; **le sha1 final ne doit pas changer** |
| P1.3 | Les tables qui grandissent deviennent du source : zones, création d'objets et de monstres, armes, sous-commandes, opcodes de quête |
| P1.4 | Une seule commande construit l'exécutable et le GDI, puis lance les tests |
| P1.5 | Retrait des éditeurs de debug ; ordre des fonctions libre |

Jalon : la Ver.2 reconstruite, jouable, identique à l'original tant qu'on n'a rien changé.

### P2 — La couche machine (6 à 8 lots)

| Lot | Contenu |
|---|---|
| P2.1 | Table des 525 fonctions : équivalent DC, écart, ou « inutile » |
| P2.2 | Les 88 fonctions GX. Petites différences de Ninja : ordre des paramètres, états de mélange, éclairage des GJ |
| P2.3 | Remplaçant de l'ARAM : une API unique (réserver, copier vers la RAM) sur un bloc du tas |
| P2.4 | Réductions M5 et M3 |
| P2.5 | Réduction M2 : ressources de monstres par étage |
| P2.6 | Réduction M1, une fois le fichier de mouvements compris |

### P3 — Les données (8 à 10 lots)

- Reprendre nos convertisseurs, et faire une commande unique « disque GC → dossier DC ».
- Tables de combat, d'objets, de niveaux, de butin, de boutiques : **format GC** dans le code, ordre des octets inversé à la
  conversion. Les tampons du DC sont à agrandir (ItemPMT : 37 Ko pour 0x6800 octets).
- Découpage et tri des cartes (§6), sons en 11 kHz, films réencodés.

### P4 — Les règles du jeu GC (25 à 35 lots)

Reporter les écarts des 3 949 fonctions à comparer, par familles, chacune avec ses tests :

1. personnages : statistiques, niveaux, animations ;
2. combat : précision, dégâts, spéciaux, techniques, photon blasts ;
3. objets : armes, mags, combinaisons, butin, boutiques ;
4. monstres et boss de l'épisode 1 ;
5. quêtes : opcodes GC, compteurs, récompenses ;
6. interface en jeu ;
7. défi et bataille.

Jalon : l'épisode 1 complet avec les règles GC, hors ligne.

### P5 — L'épisode 2 (25 à 40 lots)

- Choix de l'épisode et tables d'étages : [doc 18](18-choix-episode.md), avec la table du GC écrite directement en source.
- Reprendre le code de `ext/`, en remplaçant les détours par de vraies fonctions.
- Zones, dans l'ordre : Temple, Vaisseau, Labo, CCA et jungles, Côte, Tour, puis **Fonds marins et Olga Flow en dernier**.
- Objets manquants : docs 16 et 17. Quêtes du Labo : doc 15.

Jalon : l'épisode 2 jouable du début à la fin, hors ligne.

### P6 — Sauvegarde (3 à 4 lots)

- Le fichier GC range **sept** personnages dans 0x1156C octets (71 Ko) ; un personnage en prend 0x2798, contre 0x16FC pour tout
  le fichier DC actuel [tailles : en-têtes de newserv].
- Proposition : un personnage par fichier VMU, avec un nom de fichier neuf, pour ne **jamais** écraser une sauvegarde Ver.2.
- Conversion d'un personnage Ver.2 : en option, plus tard.

### P7 — En ligne (8 à 12 lots)

- Remplacer les messages de la Ver.2 par ceux du GC : connexion, parties, sous-commandes. Garder le modem et l'adaptateur réseau DC.
- L'ordre des octets diffère dans certains messages : à relire champ par champ.
- But idéal : jouer avec de **vraies GameCube**. Possible en théorie si tout est identique ; à ne pas promettre.
- Essais seulement sur le newserv local. Numéro de version à part, comme la V2.5 (docs 14 et 303).

### P8 — Finition (8 à 12 lots)

Vitesse (§6), endurance, fuites mémoire, longues parties, textes, GDI final.

### Total

**Environ 100 à 145 lots**, P4 et P5 pour plus de la moitié. P0.4 et P0.5 peuvent déplacer ce chiffre du simple au double.

## 11. Ordre conseillé

```
P0 ──► décision ──► P1 ──► P2 ──► P3 ──► P4 ──► P5 ──► P8
                                          └──► P6 ──► P7
```

P4 et P5 peuvent avancer en parallèle après P3. Chaque jalon donne un jeu jouable : on peut s'arrêter là.

**Deux étapes utiles même si on abandonne** : P0.2 (vitesse réelle des zones Ep2) et P1 (un vrai projet). Elles servent aussi au
chantier actuel.

## 12. À décider par l'utilisateur

| Question | Proposition |
|---|---|
| Remplacer le chantier actuel, ou en parallèle ? | continuer l'actuel pendant P0 ; choisir après |
| Multijoueur local | retiré (déjà dit) |
| Écrans du menu | ceux du DC, plus « Episode Select » |
| Défi et bataille | gardés, mais en fin de P4 |
| Langue | anglais seul au début |
| En ligne avec la Ver.2 | abandonné pour ce jeu |
| Où ranger le code | un nouveau dépôt ; `pso-v2-decomp` reste à la décompilation |
| Outils à télécharger | Dolphin, pour comparer au vrai jeu |

## 13. Reproduire les chiffres

```sh
python3 -I tools/study/portage_inverse.py ../pso-v2-ep2 [--tsv SORTIE.tsv]
```

Brouillon : `../scratch/p182/` (`front.py` : jumelles Ninja ; `fonctions.tsv`, `frontiere.tsv`).

**Limites.** Le classement du §4 se fonde sur des indices. La partie fixe de la mémoire est mesurée en ligne, sur la Ver.2.
Le budget du §5 suppose le même rapport PPC / SH-4 partout. Aucune zone Ep2 n'a tourné sur une vraie console.
