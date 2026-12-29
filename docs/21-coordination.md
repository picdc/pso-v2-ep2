# 21 — Répartition du travail : lieux, objets, règles

_2026-12-20. Demande de l'utilisateur : une session importe les objets, une autre les lieux, une troisième coordonne.
But : le contenu de PSO Ep1&2 dans la Ver.2, selon [00](00-plan.md) et [18](18-choix-episode.md). Ensuite seulement, les petites
règles ([20](20-regles-gc.md) §2), puis les statistiques de l'Ultimate d'Ep1&2. Les améliorations du jeu seul avec PNJ
(phase 170) restent._

## 1. Qui fait quoi

| | Lieux | Objets | Coordination |
|---|---|---|---|
| Session | « Portage PSO EP1&2 vers PSO V2 » | « Portage objets PSO épisode 2 » | « Dépôt pso-v2-solo-playground » |
| Dossier | `pso-v2-ep2` | `pso-v2-ep2-176` | `pso-v2-ep2-168` |
| Phases | 190 à 199, 230 à 249, 280 à 284, puis 300 à 309 | 186 à 189, 200 à 219, 250 à 259, 270 à 279, 285 à 294, 297, 298, puis 320 à 329 | 220 à 229, 260 à 269, 295, 296, 299, puis 310 à 319 et 330 et suivantes |
| Docs `docs/dc/` | 310 à 319, 350 à 369, puis 420 à 429 | 304 à 309, 320 à 339, 370 à 379, 390 à 399, 400 à 409, 412, 413, puis 440 à 449 | 340 à 349, 380 à 389, 410, 411, 414 à 419, 430 à 439, puis 450 et suivantes |
| Contenu | zones, monstres, boss, choix d'épisode, Labo, quêtes, progression | armes, armures, outils, mags, combinaisons, butin | règles, statistiques, image commune |

Les docs 300 à 303 sont prises.

## 2. Ordre

**Lieux**

1. Phase 190 : choix de l'épisode hors ligne (**faite**, f8ae44e, doc 310).
2. Phase 191 : place dans l'extension, code des monstres et boss par zone (§3). Avant tout nouveau monstre.
3. Olga Flow, puis les Fonds marins haut et bas. Ces derniers dépassent la mémoire : mesurer d'abord (doc 11).
4. Labo à l'étage 0, quêtes du Labo (doc 15), progression de l'épisode 2 (doc 18, étape 2).
5. Côte de nuit (étage 0x10 pris par le Gol Dragon : il lui faut un autre numéro), variante `_02` de la Montagne.
6. Fonds marins (2026-12-21) : mémoire libérée par les phases 197 (classes Ep1 à la demande, tampon de démo) et 198 (modèles
   partagés, étude 340) ; carte dans le jeu en 199. Familles d'ennemis : Lieux porte Dolmolm/Dolmdarl, Morfos, Recon ;
   Objets porte Sinow Zoa/Zele et Deldepth (phases 212 à 219). Tas commun (~0,52 Mo) partagé par la coordination.
   Si la place manque : retirer des sections hors du chemin principal (choix de l'utilisateur), pas de coupe en deux étages.

**Objets**

1. Phases 186 (Vaisseau) et 187 (limites, derniers amplificateurs, trois CARD) : faites, fusion en attente de l'accord de l'utilisateur.
2. Les autres zones de l'épisode 2, puis celles de l'épisode 1, puis les objets hors zones (doc 17).
3. Butin par monstre et par zone (ItemRT, ItemPT) : les objets tombent au lieu d'être vendus en boutique.
4. En dernier : armes de rang S, anneaux de couleur.

**Règles**, quand les deux listes ci-dessus sont finies ou que l'utilisateur le demande : doc 20 §2, puis l'Ultimate d'Ep1&2.

**Petites règles (doc 20 §2), lancées le 2026-12-21 avec l'accord de l'utilisateur.** Import fini : Labo et ses 18 quêtes
(phases 216 à 219). Chaque règle a une option (activée par défaut, désactivable), un test, et une ligne dans
`docs/TODO-essais.md`. Une seule série de patchs pour les deux sessions : l'extension, en mode « règles GC ».

| Session | Règles | Phases |
|---|---|---|
| Objets | rares en quête (hors ligne seulement) ; mesetas à la mort ; tekker : plafond 100 % et grind des rares ; antidote et antiparalysie refusés hors maladie ; Scape Doll | 250 à 259 |
| Lieux, après la 235 | Shifta/Deband plus faible n'écrase pas ; repos Newman et androïde ; pièges d'androïde ; anti de groupe dès le niveau 2 ; bogue de Rabarta | 236 à 249 |

Les rares en quête **en ligne** restent interdits : le butin du serveur est un autre chantier.

**Hors de cette liste** : synchroniser en ligne les monstres et boss de l'épisode 2 (doc 18, étape 4). À décider avec l'utilisateur.

## 3. Ce qui est partagé

| Ressource | État | Responsable | Règle |
|---|---|---|---|
| Extension, 512 Ko en 8CF80000 | 185 344 octets libres avec `image260.py --equilibrage gc` (2026-12-21, tout le portage, règles, équilibrage) | Lieux | proposer le chargement du code par zone ; l'agrandir prend sur le tas des zones |
| Numéros de modèles d'objets (8C19373C) | 258 avec la phase 187, 464 au plus par le type 1 (vu en jeu jusqu'à 258) | Objets | levée, doc 305 |
| Tampon d'ItemPMT, 30 720 octets depuis la phase 187 | 26 688 | Objets | levée, doc 305 ; mot 8C15840C |
| ItemPMT, textes d'objets, ItemRT, ItemPT | — | Objets | les règles passeront par leur outil |
| BattleParam de l'épisode 2 | déplacé par zone (docs 291, 296) | Lieux | garder les quatre difficultés du GC, Ultimate compris |
| BattleParam de l'épisode 1 | celui du disque en ep ; GC en gc (phase 242) | Lieux | par `equilibrage.gc(d)` seulement |
| Zone ou étage donné au tirage du butin (8C1642C4) | phase 190 | Lieux | étages → zones de butin en Ep2 : 1 à 4 inchangés, 5→8, 6→5, 7→6, 8→7, 9→8, 0xC→9, 0xE→3, 0x10→5 ; quêtes Ep2 : 10 ; tables encore de l'Ep1 |
| Bloc des règles GC, 8C2B7D40..8C2B7D5F | règles 0 à 4 (Lieux), 16 à 21 (Objets) | Objets (phase 250) | numéros 0 à 15 Lieux, 16 à 31 Objets ; tableau au doc 370 |
| Opcodes de quête neufs (table DC 8C3243xx) | F8BC (216, Objets), F8BD à F8C4 (248, Lieux) | Coordination | prochain libre : F8C5 ; le dire avant de le prendre |
| Traducteur de quêtes `tools/dc/quest216.py` | Labo (Objets) ; décodage par étiquettes et q201 (Lieux, 248) | Objets | les 18 quêtes du Labo identiques à l'octet près (test) |
| PNJ, `ext/npc170` | fait ; dans l'image commune par défaut (phase 317, doc 437 : unité de l'extension, 11 mots, `--pnj off`) | Coordination | aucune régression ; signaler tout mot du jeu modifié en commun ; mots pris : doc 437 §2 |
| Fichier de sauvegarde `PSO_V25__SYS`, `ext/sauve296` (phase 296, doc 411) | socle fait : 20 blocs, bloc d'extension 0xE84 ; `--sauvegarde v25` (défaut) | Coordination ; banque 297 et matériaux 298 : Objets | passer par `ext296_ext()` (`ext/sauve296/include/sauve296.h`) ; ne pas changer la taille du bloc sans nouvelle version ; l'ancien `PSO______SYS` n'est jamais écrit |

Dans chaque doc de phase : octets pris dans l'extension et mots du jeu modifiés.

## 4. Fusions

- Chacun reste dans son dossier et n'écrit que ses fichiers. `master` avance en avance rapide, sans fichier d'un autre.
- Fichiers communs (`journal.md`, `README.md`, `00-plan.md`, `TODO-essais.md`, `extension.py`) : petits ajouts, les deux côtés gardés
  en cas de conflit. Prévenir avant de changer le comportement d'`extension.py` ou d'une table commune.
- Les objets se construisent sur la dernière base des lieux fusionnée, jamais sur une base en cours.
- Après chaque phase : suite de tests complète, puis un court message à la coordination.
- Machine partagée : quatre cœurs en tout pour les gros calculs, donc `-j 2` si l'autre session travaille.
- Ne rien pousser.

## 5. Statistiques de l'Ultimate d'Ep1&2

À faire après les petites règles. Les monstres GC seuls rendraient l'Ultimate trop facile avec les armes de l'Enhancement Pack :
hors ligne, 0,54 fois les PV et 0,25 fois la défense (doc 20 §7). Monstres, armes et butin doivent donc venir ensemble du GC.
Des PNJ équipiers suivent : leur équipement et leurs dégâts sont à mesurer dans cet équilibre.
Tables des joueurs aussi : la table d'attaque par classe diffère (RAcaseal : GC 1/5/730, DC 1/3/680 ; doc 343).
Décider s'il faut porter la table du GC, voire toute PlyLevelTbl, avec le reste. Armes de rang S reportées ici
(décision de l'utilisateur, 2026-12-21).

**Lancé le 2026-12-21 (accord de l'utilisateur).** Petites règles finies (phases 236 à 240, 250 à 255 ; image commune 260).
Étude d'abord, chacun dans son domaine, sans code ; la coordination vérifie que les études se tiennent avant tout patch.

| Session | Domaine | Phases, docs |
|---|---|---|
| Lieux | monstres Ep1 et Ep2 (BattleParamEntry : PV, ATP, DFP, EVP, ATA, LCK, EXP, résistances ; 4 difficultés, en ligne et hors ligne) ; tables des joueurs (PlyLevelTbl : gains par niveau, table d'attaque par classe, EXP par niveau) | 241 à 249, docs 357 à 369 |
| Objets | ItemPMT (armes, armures, boucliers, unités, mags, techniques : stats et bornes), ItemPT et ItemRT de l'épisode 1 (butin GC), taux des rares | 256 à 259, puis 270 à 279 ; docs 376 à 379, puis 390 à 399 |
| Coordination | doc 380 : relevé commun ; banc GC/DC (corrections du doc 343) pour vérifier l'équilibre ; PNJ équipiers dans cet équilibre | 261 à 269 |

Chaque table GC passe par une seule option de construction (« équilibrage GC »), pour garder l'Enhancement Pack
possible. Armes de rang S : toujours reportées.

## 6. Après l'équilibrage GC : ce qui avait été mis de côté

Demande de l'utilisateur (2026-12-21) : une fois l'équilibrage GC fini, reprendre tout ce qui avait été reporté.

| Sujet | Session | Phases | Avant de coder |
|---|---|---|---|
| Armes de rang S (SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE ; O4) | Objets | 274 à 279 | étude : groupes au-delà de 138, plage de rang S, spéciaux, modèles, place |
| Côte de nuit : étude 359 faite ; source = 7 quêtes d'événement et de VR de newserv (accord de l'utilisateur, 2026-12-21 ; local, jamais commitées) ; Montagne `_02` : attend le mode défi | Lieux | 247 à 249, puis 280 à 284 | traducteur quest216 (Objets) à étendre |
| Carte en grand et curseur de visée au style GC (reste de Z7, mini-carte) | Lieux, après la Côte de nuit | dans 245 à 249 | ce que fait le GC, coût de rendu |
| Butin tiré par le serveur (newserv, branche locale `feature/dc-v25`) : tables Ep2 au format V2, rares en quête en ligne | Coordination | 261 à 269 | étude des modes de butin de newserv ; rien n'est poussé |

Chaque sujet : étude d'abord, envoyée à la coordination, puis phases.

**Image commune (2026-12-22)** : `tools/dc/zone249.py` (Lieux) reprend `image260.py` et ajoute la Côte de nuit (q201).
C'est désormais la chaîne la plus complète : tout essai en jeu part d'elle, avec ou sans `--equilibrage gc`.

**Équilibrage GC par défaut (phase 287, 2026-12-22)** : décision de l'utilisateur. Sans option, toute chaîne prend les
tables du GC ; `--equilibrage ep` garde l'Enhancement Pack. Doc 377.
Rang S (O4) fini : phases 275 à 279 (Objets), docs 395 à 399.
2026-12-29 : l'utilisateur rouvre le rang S. Phase 474 (Objets, doc 622) : étude des sources (mode Défi Ep2, F862/F867, serveur), de newserv et de ce qui reste à vérifier. Étude seulement.

## 7. Règles mineures des objets (doc 20 §6), demandées par l'utilisateur le 2026-12-22

Objets, phases 288 à 294, docs 400 à 409. Chaque règle est un octet du bloc de la 250 (numéros 22 à 31), activé par défaut,
avec un test et une ligne dans TODO-essais. Les règles « petites » du §6 :

- soins Monomate à Difluid selon la difficulté (8011680C, 8011747C) ;
- grind d'une arme rare trouvée : aucun (80107650 ; Ver.2 8C219200) ;
- arme rare trouvée toujours non identifiée ;
- prix de vente des rares à 10 (8010E180 ; Ver.2 8C1C8370) ;
- invincibilité du mag, 900 images au plus (8011318C ; Ver.2 8C07DD04) ;
- mag, condition « PV bas » du GC (PV < 10 % et coup ≥ 20 % des PV max) ;
- photons (outil 0x10) en pile de 99, si l'étude le juge faisable sans toucher la sauvegarde.

Hors de ce lot : banque à 200 places, limites de matériaux et matériau n° 6, armes à desceller (sauvegarde touchée),
boutiques. Déjà faits : tables d'objets (259), combinaisons (179), AddSlot et cadeaux (185), mags du niveau 100 (209).

**Fait (2026-12-22)** : phases 288 à 291, règles 22 à 27 (docs 400 à 403) : soins (22), arme rare sans grind (23) et
non identifiée (24), rares vendus 10 (25, vente seule : nos boutiques vendent des rares), invincibilité du mag (26),
« PV bas » du mag (27). Photons en pile de 99 : étudiés, non faits (phase 292, doc 404 : code des photons portés,
pile de 10 en dur, désaccord en ligne). Octets 28 à 31 encore libres.

## 8. Travail en parallèle (2026-12-22, l'utilisateur demande de paralléliser)

| Qui | Travail | Phases, docs | Écrans |
|---|---|---|---|
| Lieux | cadence d'attaque du Booma | 300, docs 420+ | :93 à :99 |
| Objets | quêtes de la Côte de nuit sans détecteur de chat : q216, q239, q494, puis q222 | 320 à 329, docs 440 à 449 | :86 |
| Objets, après le socle 296 | banque à 200 places, limite des matériaux (règle 28) | 297, 298, docs 412, 413 | :86 |
| Coordination, agent | socle de la sauvegarde | 296, doc 411 | :154 à :156 |
| Coordination, agent | caisses fixes de l'Ep2 en mode serveur (cartes au serveur) | 269, doc 388 | :151 à :153 |
| Coordination, agent | carte en grand et curseur (aide, boussole, titre, modèles du verrou) | 299, doc 414 | :157 à :159 |
| Coordination, agent | campagne d'essais automatiques de TODO-essais | 310, doc 430 | :141 à :146 |

### 8 bis. Après la relance (2026-12-22)

| Qui | Travail | Phases, docs | Écrans |
|---|---|---|---|
| Lieux | recul du joueur (301), puis relecture GC du Rabarta (règle 4) | 301, doc 421 | :93 à :99 |
| Objets | banque à 200 places, limite des matériaux ; puis q222 | 297, 298, docs 412, 413 | :86 |
| Coordination, agent | correction des règles 17 (mésètes) et 21 (Scape Doll) | 311, doc 431 | :151 à :153 |
| Coordination, agent | suite de la campagne d'essais, avec Tempest | 312, doc 432 | :141 à :149 |
| Coordination, agent | entrée de q216, q239 et q494 dans l'image | 313, doc 433 | :154 à :156 |

## 9. Règles restantes du doc 20 (2026-12-22, accord de l'utilisateur)

Doc 450. Objets : R1 (réanimation, règle 29), R2 (coût en PT, MST entière, bonus de classe, sous gc), R6.
Lieux : R3 (Megid de Falz, rares 1/500, pièges et plafonds), R4 (plafonds de stats), R5 (combat), règles 7 à 15, 30, 31.
Ordre de Lieux : découpe de la nappe de la Jungle Est, puis R3 à R5 ; la 307 attend l'étude du volume envoyé à la puce.
Plages nouvelles : Lieux, phases 350 à 359, docs 460 à 469 (300 à 309 pleines). Phase 316 (coordination, doc 436) :
budget de la zone du TA par étage, témoin pour console, remèdes (distance d'affichage, brouillard GC, sections).

## 10. Décisions de l'utilisateur (2026-12-22, soir)

- Zone du TA (doc 436) : remède complet. Distance d'affichage 800 dans les zones Ep2, brouillard court, sommets UV16,
  bandes plus longues. Chaque étage Ep2 reste sous 0x10F700 en volume rangé estimé. Lieux, phase 354, doc 464, puis 307.
- Quêtes 20 et 21 (R6) : porter les 8 armes de Montague, puis les 8 recettes. Objets, phase 327 et suivantes, étude d'abord.
- Plages nouvelles : Objets, phases 370 à 379, docs 470 à 479 (après 329). Montague : 327 (armes, doc 446), 328 (recettes, doc 447).
- Classes GC HUcaseal, FOmar, RAmarl (2026-12-23) : demandées par l'utilisateur. Objets, phases 371 à 379, doc 471
  (étude d'abord : création, équipement, sauvegarde, réseau, PNJ, place). Lieux attend un nouveau chantier.
- Décisions de l'utilisateur sur les classes GC (doc 471, 2026-12-23) : tous les costumes et peaux du GC ; montrées
  aux DC d'origine comme HUcast, FOnewm, RAmar ; absentes avec `--sauvegarde v2` ; réservées à l'équilibrage gc.
- Test global DC contre GC (phase 390, doc 480, 2026-12-23) : le jeu tourne partout, sept écarts visuels. Lieux : six
  écarts de décor et d'éclairage, phases 330 à 339, docs 490 à 499, après la 358. Objets : couleur du mag. À refaire sur
  l'image finale, avec les classes GC.
- Apparences spéciales exclusives au GC (demande de l'utilisateur, 2026-12-23) : étudier si on peut les porter, si la place
  le permet. Objets, après les classes (376). Étude d'abord : liste GC contre DC (modèles 9 à 13 du DC, `9 + extra_model`),
  comment on les obtient, taille des modèles et textures contre la tranche par joueur (0x9500), VRAM, extension, disque, newserv.
- Numéro de disque (2026-12-23, décision de l'utilisateur) : l'image commune annonce toujours 0x2A (V2.5), même sans les
  classes GC. Un serveur qui ne connaît pas 0x2A peut refuser le disque. Objets, après la 376.
- Règle du monument des Ruines (2026-12-23, accord de l'utilisateur) : Objets, phase 403, doc 503, règle 31. Les autres règles
  de techniques « à éviter » (Resta MST/2, rayon 60, Anti limité, Megid à une cible, portée ×2, techniques interdites),
  critique /500, invincibilité d'une image et angle 77° : de côté.
- Recrutement de PNJ (2026-12-23, demande de l'utilisateur) : par le donneur de quêtes (guichet), Pioneer 2 et Labo.
  Menu court (quelques PNJ, avec niveau, classe, arme ou techniques), « équipe pleine » si besoin, autres joueurs comme
  avec `$npc`. En ligne d'abord, puis hors ligne. Objets, étude 404, doc 504, avant tout code.
- Recrutement de PNJ, décisions de l'utilisateur sur le doc 504 (2026-12-23) : petit menu « Quests / Recruit a partner » ;
  recrutement aussi en quête ; liste du §6 (9 PNJ, un par classe) ; refus du serveur à plusieurs humains gardé pour
  l'instant. Coordination : correction de newserv local (`npc_types` vidé en début et fin de quête). Objets, phases 405 et suivantes.
- Recrutement hors ligne (2026-12-23, décision de l'utilisateur) : pas pendant une quête pour l'instant. Plus tard, après
  analyse des quêtes qui créent leurs équipiers (quatre créations à détourner, doc 508).

## Objets après la 410 (2026-12-23)

Inventaire d'Objets : 324 des 327 codes du doc 17 couverts ; restent AMORE ROSE, Heart Key, Present.
- Lot A : trois rares vidés à tort (010232, 030D04, 030D05) et Photon Drop absent du butin Ep1. Défauts, lancé.
- Lot B, décision de l'utilisateur : Heart Key en boutique d'outils (un arrivage sur 30), code neuf, 6 combinaisons du GC ; AMORE ROSE.
- Lot C, décision de l'utilisateur : étude seulement de Gallon's Shop (q204), rapport avant tout code.
- De côté : descellement de SEALED J-SWORD, finitions d'armes (MAHU, projectiles, pièces mobiles).

## Gallon's Shop en ligne (étude 414, 2026-12-23)

Décisions de l'utilisateur : quêtes q204 (459), q223 (479), q224 (480) servies en ligne par newserv à la V2.5 ; pile de 99 du GC ;
conditions du GC via les deux Tours ; Photon Sphere au dernier palier ; conversion sans retour des photons acceptée, avec copie de
la carte mémoire avant. Ordre (Objets, phases 415 et suivantes) : pile de 99, compteurs et q223, q204, puis q224.
Lieux : carte map_seabed01_02 après ses défauts en cours, pour q224.

## Fin des défauts du test global et des quêtes de Gallon (2026-12-24)

- Lieux, 335 à 339 : terminaux, portes des Fonds marins, guichet du Labo, restes d'Olga Flow, carte map_seabed01_02 (variante 28).
  Les huit défauts du test 390 sont traités. Règle 14 : facteur de piège des cartes _02 corrigé (b766dd8).
- Objets, 415 à 418 : pile de 99, compteurs de quête, q223 (9223), q204 (9204), q224 (9224), en ligne, V2.5, un joueur.
  Déploiement : image 24 ou suivante avec les trois quêtes. Emballage cadeau : laissé de côté (décision de l'utilisateur).
- Lieux, plage 340 à 349, docs 520 à 529 : mesures TA refaites avec les bons placements ; Jungle Est (0,970) à ramener à 0,961.
- Décision de l'utilisateur (2026-12-24) : nouveau test global DC/GC sur l'image finale (phase 392, doc 482), avec photos et
  vidéo (VirtualGL), après la phase 340 de Lieux.

## Chantiers rouverts par l'utilisateur (2026-12-24)

Commentaires « à revoir » sur le bilan du portage. Ce sont des demandes d'implémentation.

| Chantier | Session | Phase | Doc |
|---|---|---|---|
| Descellement de SEALED J-SWORD | Objets | 419 | 519 |
| Trois cartes de MAHU, projectiles GC, pièces mobiles d'armes | Objets | 420 | 530 |
| Curseur de visée et carte en grand au style GC (docs 360, 361) | Objets | 421 | 531 |
| Écrans de titre et de création du GC | Objets | 422 | 532 |
| Quatre quêtes hors ligne de l'Ep1 propres au GC | Lieux, après la 340 | 341 | 540 |

- Réservés : Objets 419-424 et docs 519, 530-535 ; Lieux 341 et suivantes (plage 340-349) et docs 540-544.
- Si une vraie limite bloque (place, VRAM, TA, sauvegarde), la session écrit les options et l'utilisateur tranche.
- Le test global 392 reste après la fusion de la 340.
- 2026-12-24 : newserv local `feature/dc-v25` avancé à 312b02db (troisième attribut de SEALED J-SWORD laissé vide). Serveurs de test `scratch/p263` et `scratch/p269` reconstruits ; anciens binaires gardés en `newserv-avant-312b02db.bin`. test_guichet406 et test_newserv_export : 21 tests, 0 échec. Branche non poussée.
- 2026-12-24, décisions de l'utilisateur sur la place : 423 gardée (15 sources froides sans inline) ; aucune autre option de compilation ni inline à changer, faute d'essai sur console. 422 : lots A à D (titre, cercles et hexagones, création turquoise, menus d'avant-partie), logo « EPISODE I&II », ligne légale et mots NEW GAME / CONTINUE du DC. Lot E (choix de classe GC) abandonné. Ce qui ne tient pas est abandonné.
- 2026-12-25, décision de l'utilisateur : la règle « tas > 150 Ko » est remplacée par celle du doc 542 §5. Il faut 0 refus de syMalloc au banc de charge (phase 343 : quatre joueurs, beaucoup d'ennemis, un équipier qui arrive), un creux du tas d'au moins 64 Ko et un plus grand bloc libre d'au moins 32 Ko.
- 2026-12-25, reconsidérés par l'utilisateur (commentaires du bilan) :
  - les neuf règles GC mineures du doc 20 (critique /500, invincibilité d'une image, angle 77°, Resta MST/2, rayon 60, Anti limité, Megid à une cible, portée ×2, techniques interdites) : Objets, phases 431 à 435, docs 551 à 555, après la 430 ;
  - la synchronisation en ligne des monstres de l'Ep2 : Lieux, phase 345 (doc 544), une étude d'abord, après la 344.
- 2026-12-25 : étude chiffrée de la place (Objets, phase 430, doc 550), avant les règles mineures. Trois pistes : code chargé seulement hors des zones, données lues sur le disque au besoin, code mort de l'exécutable d'origine. Aucune option de compilation. Agrandir la réserve de l'extension prend sur le tas : environ 32 Ko au plus, d'après les creux de la 343 (q494 103 Ko, Fonds marins 107 Ko).
- 2026-12-25, décisions de l'utilisateur sur l'Ep2 à plusieurs (doc 544 §8) : étapes 0 à 2 lancées (banc, Labo à deux, les deux Tours à deux), tous les boss plus tard. Place : les règles mineures (Objets 431-435) passent avant ; le code client de Lieux (phases 346-349, docs 545-549) n'entre qu'avec la place restante après l'étude 430. q137 et q231 (quêtes de newserv, lot à quantité 0) laissées telles quelles.
- 2026-12-25 : l'utilisateur abandonne l'angle de vue de 77° (trop coûteux en TA). Il reste huit règles mineures (431-435).
- 2026-12-25 : l'utilisateur accepte le numéro de version 0x2B (au lieu de 0x2A, doc 478) pour refuser les images d'avant la 347 dans les parties Ep2 à plusieurs (Lieux, 348b). Le serveur passe avant les images.
- 2026-12-25, contre-ordre : on garde 0x2A. Les images d'avant la 347 n'ont pas été diffusées ; la 348b est annulée.
- 2026-12-25 : pointe de TA en Jungle Est (0,961 chez Lieux, 0,972 au banc d'Objets sur q494, pendant des morts en masse), au-dessus du plafond de 0,961 : étude confiée à Lieux, phase 349 (doc 548). Étape 3 de l'Ep2 à plusieurs : attend l'accord de l'utilisateur.
- 2026-12-25 : l'utilisateur accepte l'étape 3 de l'Ep2 à plusieurs (Temple Alpha en jeu libre à deux, Lieux, après la 349). Les étapes 4 et suivantes attendent un nouvel accord.
- 2026-12-25 : l'utilisateur accepte l'étape 4 de l'Ep2 à plusieurs, toutes les zones en jeu libre à deux, Fonds marins compris (Lieux). Boss (étape 5) et trois ou quatre joueurs (étape 6) : nouvel accord.

- 2026-12-26 : phases 360 à 363 fusionnées (étape 4). Étape 5 du doc 544 (tous les boss de l'Ep2, à deux en ligne) acceptée par l'utilisateur. Étape 6 (3 et 4 joueurs) attend son accord.

- 2026-12-26 : Objets, en parallèle des boss de Lieux. Phase 438 (doc 570) : butin de l'Ep2 à deux en ligne. Phase 439 (doc 571) : cas du Telepipe non essayés après la 364. Réservés à Objets : phase 440 et doc 572. Cœurs : Objets 0-3, Lieux 4-7.

- 2026-12-26 : phase 368 fusionnée, étape 5 finie. Étape 6 du doc 544 (3 et 4 joueurs, remesure du tampon de 56 Ko) acceptée par l'utilisateur, confiée à Lieux après la 369.

- 2026-12-26 : phases 438, 439 et 441 fusionnées. Décision de l'utilisateur : un monstre tué sur un plancher haut (Vaisseau) ne lâche rien, comme au GC ; on garde. Objets : phase 442 (doc 574), Ultimate à deux en ligne (quatre boss, étages, butin des boss).

- 2026-12-27 : phases 442, 443, 370 et 371 fusionnées. Décisions de l'utilisateur : l'onde de sabre d'Olga Flow en Ultimate en ligne reste comme au GC ; tampon des paquets de 56 à 40 Ko ; plus grand bloc sous 32 768 à quatre sur la carte 21, sans refus, accepté. Lieux : phase 372 (doc 577, tampon à 40 Ko), puis 373 (doc 578, q494 en ligne). Objets : phase 444 (doc 576), Ultimate à quatre ; réservés ensuite 445 et doc 579.

- 2026-12-27 : chantier ouvert par l'utilisateur : les quêtes en ligne du GC sur newserv pour notre version. Phase 450 (doc 590) : étude et inventaire, par la session de coordination ; l'exécution sera répartie ensuite. Accord de l'utilisateur aussi pour corriger dans newserv l'inversion Merikle / Mericus (Lieux, phase 376). Réservés à Lieux : 374 à 376, docs 580 à 582.

- 2026-12-27 : phases 374 à 376 et 460 fusionnées. Décisions de l'utilisateur pour la phase 462 (plusieurs rares par monstre) : dans chaque section de classe, chaque rare au meilleur taux du GC (« x5 »), total plafonné à 87,5 % là où c'est impossible ; Whitill garde tous les rares au total du GC partagé ; facteur et plafond dans une table (`ext/rares462`). Plus tard, sans chantier ouvert : taux plus généreux en solo, et un même objet réparti sur plusieurs monstres. Objets : le mode serveur à deux n'était pas prouvé en phase 438 (commande « cc » refusée par newserv à plusieurs) ; refait en phase 445. Lieux : phase 377 (doc 583) : q224, capsules de q424 et q429, action d'Olga manquée.

- 2026-12-27 : phases 451 à 453, 462, 445 et 377 fusionnées (1 380 tests). Capsules d'information 0x0229 : correctif minimal en 377 (étiquette 0 hors 100-999) ; version complète (fonctions de zone copiées dans 16 quêtes) approuvée par l'utilisateur pour la phase 379, après 378. Ce n'est pas l'objet des capsules de message de Red Ring Rico. Branche newserv locale phase451-reunion : y réunir 376-mericarand, 445 et 462, sans pousser.

- 2026-12-27 : phases 454, 455 et 463 fusionnées (1 387 tests). Décision de l'utilisateur sur la 463 : l'écart de dégâts entre consoles (coups croisés, défaut d'origine) reste tel quel ; aucun correctif dans le jeu ni dans newserv.

- 2026-12-28 : phase 467 fusionnée (1 431 tests) : Gouvernement de l'épisode 1, q181 à q186 et q188 servies ; q180 reste bloquée (outil seul). Les 20 quêtes Ep1 qui ont déjà un fichier DC d'origine dans newserv ne sont pas servies en double. Règle de l'utilisateur pour les quêtes : la mémoire (creux ≥ 65 536, 0 refus) et le TA < 0,9 doivent tenir avec un joueur et des PNJ ; à quatre vrais joueurs, la mesure est indicative et ne bloque pas une fusion. Le jeu libre et les boss hors quête gardent la règle actuelle.

- 2026-12-28 : phases 446 et 468 fusionnées (1 459 tests). Les neuf quêtes de la 446 (q087, q203, q211, q229, q230, q232, q235, q236, q488) demandent une nouvelle image côté joueurs avant d'être servies. Décisions de l'utilisateur (doc 612 §6) : q207, porter le modèle des pâtissières ; q127, porter le PNJ à modèle d'ennemi de la Forêt ; q202 (jeu GBA) n'est pas servie ; voiles de couleur F92D : chiffrer le portage d'abord. Phase 381 : F8C3 ne compte plus les PNJ recrutés (comportement du GC), pour toutes les quêtes.

- 2026-12-28 : phases 466, 469 et 381 fusionnées (1 479 tests). 381 : les boucles d'attente des quêtes, marquées à la traduction, ne comptent plus les PNJ ; ailleurs F8C3 compte comme avant, car les PNJ créés par script (q222, q230) ont le même type 3. Les fichiers servis de la 381 et de la 446 exigent la nouvelle image : ils seront refaits ensemble depuis master dans un serveur à part, mis en service avec cette image. 447 (Objets) : chargement du Morfos selon les placements, même règle que la 381, accordé.

- 2026-12-28 : décision de l'utilisateur sur le blocage de l'étage 11 (effacement du joueur pendant un changement d'étage) : défaut du jeu d'origine, laissé tel quel et documenté ; seul le banc a été corrigé. Lancées en parallèle, demandées par l'utilisateur : phase 382 (Lieux, doc 617), validation globale DC/GC de l'image.
