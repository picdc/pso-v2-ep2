# 00 — Plan : porter du contenu Ep1&2 vers Ver.2 et lier un binaire complet

Ce plan s'appuie sur trois études : [02 formats](02-formats-gc-dc.md), [03 code](03-code-gc-dc.md),
[04 édition des liens](04-edition-des-liens.md). M1 est fait : [05 export Ghidra GC](05-export-ghidra-gc.md). M2 et M3 aussi : [06 appariement GC ↔ DC](06-appariement-gc-dc.md). Un **lot** est le travail d'un sous-agent Opus en une
séance. Les essais Flycast et console sont faits par l'utilisateur.

## 1. Ce que les études établissent

- **Même jeu, recompilé.** Sur 674 classes communes, 667 ont le même parent. 93 % des slots de vtable
  ont le même statut, surchargé ou hérité. Les constantes concordent. On peut donc lire le PowerPC
  avec nos noms DC.
- **Agencement différent.** `TObject` fait 0x1C octets sur GC et 0x20 sur DC. Les champs hérités sont
  décalés, et 541 classes sur 571 ont une taille différente. On ne copie pas une structure GC : on la
  traduit champ par champ.
- **Contenu GC propre.** 327 classes, au moins 430 Ko de PPC, soit environ 275 Ko de SH-4. Par groupe :
  ennemis Ep2 (56 Ko SH-4), boss 5 à 8 (70 Ko), objets de carte (52 Ko), interface (71 Ko, surtout des
  écrans propres à la GC). Presque toutes ces classes ont un parent qui existe sur DC.
- **Données.**
  - Les conteneurs (PRS, AFS, GSL, BML) sont les mêmes ; seul le boutisme change.
  - Les placements (`e.dat`, `o.dat`, `.evt`) sont **identiques à l'octet**.
  - Les modèles `.nj` se convertissent facilement.
  - Le format **GJ**, propre au GC, sert pour toute la géométrie des cartes et pour 296 des 303 modèles
    d'objets. C'est le plus gros convertisseur à écrire.
  - Les textures sont surtout en CMPR, à réencoder en PVR.
  - Les bruitages (MusyX) sont durs à convertir. Les musiques ADX se copient.
- **Édition des liens.** Un prototype a déjà relié 13 878 fonctions recompilées et 273 morceaux de
  l'image. Le binaire obtenu est **identique à l'octet** à `DP_ADDRESS.JPN` décodé : j'ai refait ce
  lien et retrouvé le sha1 `cf11fa9e…`. 98,45 % du code a une source exacte. Les données (966 Ko)
  n'en ont pas ; il reste environ 2 400 mots ambigus dont on ne sait pas encore s'ils sont des
  pointeurs.
- **Place.**
  - Tas `malloc9` : 1,6 à 2,8 Mo libres, réglable dans 8C03071C `system_init`.
  - Le chargeur lit `DP_ADDRESS.JPN` à sa taille réelle, dans un tampon de 8 Mo.
  - CD-R : environ 24 Mo libres, et environ 72 Mo de plus si l'on retire le film d'introduction.

## 2. Les chantiers

### L — Édition des liens (dans `decomp/`, phases de la décompilation)

C'est le socle : sans lui, chaque ajout passe par un détour dans 10 Ko de zone libre.

| # | Étape | Critère | Lots | État |
|---|---|---|---:|---|
| L1 | Relink A complet : objets mwshc, SHC et bibliothèques ; morceaux de l'image pour les fonctions `near`, l'assembleur et les données ; 27 conflits de noms réglés ; addend des `R_SH_DIR32` | sha1 identique ; outil versionné | 2 | **fait** (phase 141, `decomp/docs/246-relink-1.md` : `tools/relink.sh`, 77,17 % d'octets d'objets, `--keep-differ` pour patcher) |
| L2 | Chargeur et disque : lire le décodage de `1ST_READ.BIN` ; allonger `DP_ADDRESS.JPN` dans le CDI | Flycast démarre une image allongée | 1 | **fait sauf essai** (phase 142, `docs/dc/247-extension-1.md` : pas de somme, `tools/dc/cdi_iso.py`, 167 secteurs libres) |
| L3 | Extension B : code lié à une adresse fixe en haut de la RAM, réserve prise au tas, branchements par détour, vtable ou table | Flycast : une fonction d'extension active, tas sain | 2 | **fait sauf essai** (phase 142 : extension en 8CF80000, 512 Ko, `tools/extension.py`, démo `ext/demo142` ; essai Flycast par l'utilisateur) |
| L4 | Table des pointeurs complète (0 mot non classé) | contre-épreuve sur un vidage | 2–3 | **fait** (phase 147, `decomp/docs/252-pointeurs-1.md` : 136 185 mots classés, 0 non classé, 0 désaccord sur `pso-ram.bin` ; `tools/pointers.py refs` ; 1 678 pointeurs reposent sur une seule règle, vérifiée par échantillons) |
| L5 | Déplacement ciblé : déplacer une fonction ou une table, et réécrire toutes ses références | Flycast : une table allongée lue | 2 | **fait sauf essai** (phase 148 : `tools/relocate.py`, tables de données ; `.bss` essayé en brouillon) |

L6 (tout le code déplaçable) et L7 (les données aussi) ne servent que si L5 ne suffit plus.

### M — Correspondance GC ↔ DC (ici)

| # | Étape | Critère | Lots | État |
|---|---|---|---:|---|
| M1 | Export Ghidra 12.1.2 de `PsoV3.dol` (projet dans `../scratch/`), avec les noms pso-gc portés en EU (`analysis/pso-gc-us-vers-eu.tsv`) | export rejouable par script | 1 | **fait** (2026-12-12, [05](05-export-ghidra-gc.md) : 27 278 fonctions, 99,58 % du texte, 0 échec) |
| M2 | Apparieur complet (vtables, chaînes, appels, constantes) | 8 000 fonctions GC nommées ou plus ; contrôle par les noms pso-gc | 2 | **fait** (2026-12-12, [06](06-appariement-gc-dc.md) : 8 360 paires, 11 391 fonctions GC nommées, 99,6 % sur pso-gc, 30/30 au tirage) |
| M3 | Table des champs GC ↔ DC, tirée des accès dans les fonctions appariées | `TObject`, `TObjEnemy`, `TObjEneDD_ST`, `TWindowBase` complets | 1–2 | **fait** (2026-12-12, [06](06-appariement-gc-dc.md) : 4 078 lignes, 1 751 haute ou moyenne ; 4 classes couvertes à 10/10, 18/18, 12/12, 14/18) |

### I — Interface (code seulement, peu de données)

Méthode ([03](03-code-gc-dc.md) §6) : on part de la classe sœur DC prouvée et on lit le PPC pour la
logique. On écrit en C++ mwshc. Chaque amélioration est une option qu'on peut activer ou non.

| # | Amélioration | ≈ SH-4 | Dépend de | Lots | État |
|---|---|---:|---|---:|---|
| I1 | Statut d'équipe détaillé (`TWindowPartyStatus`) | 0,5 Ko | M1 ; détour possible sans L3 | 1 | **fait sauf essai** (phase 143, `docs/dc/248-interface-gc-1.md`) : ce n'est que la fenêtre de coéquipier DC avec une autre disposition ; portée |
| I2 | Messages défilants, oui/non, coût | 0,6 Ko | M1 | 1 | **fait sauf essai** (phase 143) : sans usage DC (contenu GC seulement) ; portés et montrés au titre et en boutique |
| I3 | Tableau d'informations (`TWindowSubInformationBoard`) | à mesurer | M1, M3, L3 | 1–2 | |
| I4 | Boutiques GC (suppression d'objet, fenêtres étendues) | ~9 Ko | M2, M3, L3 | 2–3 | |
| I5 | Échange entre joueurs | 2,4 Ko + réseau + newserv | M2, L3, protocole | 3 | |
| I6 | Progression partagée : ce qui est débloqué en multijoueur (quêtes, accès aux zones supérieures, drapeaux de quête) vaut aussi en solo | à mesurer | lecture des drapeaux DC (fiche du personnage, en ligne et hors ligne) | 1–2 | **fait sauf essai** (phase 155, `docs/dc/257-progression-1.md`) : rien n'était sauvé en ligne ; extension `ext/progress155` (boss, zones, Dark Falz recopiés dans la fiche, avec 0x17→0x18, 0x20→0x21, 0x2A→0x30) ; GDI `pso/scratch/p155/gdi/`. Phase 156 (`docs/dc/258-patch-progression.md`) : même code en patch SH-4 (8C296E00, mot 8C2F91F0), patch newserv `patches/newserv/ProgressionOnlineToOffline.s` (2OEF) et exécutable patché sans extension, GDI `pso/scratch/p156/gdi/` |
| I7 | Connexion rapide : après « en ligne », la connexion part tout de suite (écrans d'accord, FAI 1 ou 2 choisi d'office, règles du serveur) | 0,3 Ko | lecture des écrans `TAd*` | 1 | **fait sauf essai** (phase 157, `docs/dc/259-connexion-rapide.md` ; dans l'image commune depuis la phase 495, `docs/dc/641-connexion-image-commune.md` ; premier réglage FAI complet depuis la phase 497, `docs/dc/643-connexion-fai-auto.md`) : avis des frais, avis du serveur, choix du FAI et confirmation validés (règles du serveur en option) ; connexions = réglages FAI de la flash ; repli sur l'écran normal ; code en 8C297040, un mot de pool par écran ; `tools/dc/connect157.py`, GDI `pso/scratch/p157/gdi/` (avec la phase 156) |
| I8 | Cadres de fenêtres arrondis (interface GC, lot A) | 0 (un octet) | planche et palette | 1 | **fait**, vu dans Flycast, console à essayer (phase 159, `docs/dc/261-ui-arrondie.md`) ; lots B (barres, curseurs) et C (état du joueur, palette d'actions) : `docs/12` §2.4 |

Les écrans de titre et de création de personnage GC (`TAd*GC`, `TChCr*`) et l'écran partagé à
4 joueurs ne valent pas un portage.

### F — Convertisseurs de données (ici)

| # | Outil | Difficulté | Lots | État |
|---|---|---|---:|---|
| F1 | PRS, AFS, GSL, BML : lecture et écriture, boutisme | faible | 1 | **fait** (2026-12-12, [07](07-convertisseurs.md) : tous les conteneurs DC réécrits à l'octet) |
| F2 | `nj-swap`, `njm-swap` (modèles chunk, mouvements) | faible | 1 | **fait** ([07](07-convertisseurs.md) : 198 `.nj` GC, POF0 vérifié ; NCAM non pris en charge) |
| F3 | `gvm2pvm` (CMPR → VQ ou 16 bits, twiddle) | moyenne | 1–2 | **fait** ([07](07-convertisseurs.md) : VQ/SVQ/16 bits, mipmaps ; pas de PAL/PVP) |
| F4 | ItemPMT, ItemPT, ItemRT : V3 → V2 | moyenne | 1 | **fait pour l'épisode 2** : ItemPMT (phases 176+) ; ItemPT/ItemRT Ep2 du GC au format V2, entrées 40 à 79 (phase 202, `docs/dc/320-butin-ep2.md`). Tables Ep1 : celles du DC |
| F5 | Textes PR2/PR3 : ajouter des noms d'objets côté DC | faible | 1 | **fait** ([07](07-convertisseurs.md) : 5 textes réécrits à l'octet, ajout de noms) |
| F6 | `gj2nj` (listes d'affichage GX → bandes chunk, matériaux) | forte | 3–4 | **fait sauf essai** (2026-12-12, [08](08-gj.md) : tous les GJ du disque lus et convertis, cartes comprises ; 183 armes appariées au DC : mêmes sommets et triangles orientés ; double face et ambiante perdues sur GC) |
| F7 | Cartes : `n.rel` (avec F6), `c.rel`, `.tam` | forte | 3 | **fait sauf essai** (2026-12-12, [09](09-cartes.md) : 158 cartes GC converties ; forêt 1 : 16 sections sur 16, `c.rel` 1 455 triangles et même boîte que le DC, `d.rel` dans le tampon de zone ; Jungle Nord convertie, tampon `d.rel` à choisir en Z4) |
| F8 | Bruitages MusyX → banques MLT | forte | 2–3 | **fait sauf essai** (2026-12-12, [10](10-sons.md) : 18 MLT DC relues et réécrites à l'octet ; mêmes numéros de banque GC/DC ; sons communs corr. 0,993 à 1,000 ; 6 sons du Dolmolm ajoutés à `SE_DUEL01.MLT`, ids 0x30044..0x30049, RAM son au-delà de la plus haute MLT du disque : à essayer) |

### O — Objets

| # | Étape | Dépend de | Lots |
|---|---|---|---:|
| O1 | Une arme GC dont le modèle est en `.nj` (7 cas sur 303) : entrée ItemPMT, modèle, texture, nom — **fait, essayé dans Flycast, pas sur console** (phase 146, `docs/dc/251-arme-gc-1.md` : DARK BRIDGE en boutique d'armes) | F1–F5, patch de la taille ItemPMT (0x6800) et de la borne 0x88 | 1–2 |
| O2 | Armes dont le modèle est en GJ — **lots 1 à 3 du Temple faits, essayés dans Flycast, pas sur console** (phase 176, `docs/dc/292-objets-temple.md` : FLOWEN'S SWORD, DB's SWORD, YASHA, KAMUI, cinq BARRIER ; unités Cure/… phase 177, `293-unites-cure.md` ; YAMATO, ASUKA, RED SCORPIO, MAHU phase 178, `294-armes-genres-absents.md` ; combinaisons phase 179, `295-combinaisons.md` ; amplificateurs et MERGE phase 183, `297-merge.md` ; AddSlot et deux cadeaux phase 185, `299-addslot-cadeaux.md` ; objets du Vaisseau phase 186, `304-objets-vaisseau.md` ; derniers amplificateurs et trois CARD phase 187, `305-place-amplificateurs.md` ; neuf armes Ep2 phase 188, `306-armes-ep2.md` ; « Use » sur les armes, SANGE & YASHA et GULD MILLA phase 189, `307-use-armes.md` ; Forêt de l'épisode 1 et morceaux de monstres phase 200, `308-objets-foret.md` ; armes des autres zones de l'épisode 1 phase 201, `309-armes-ep1.md` ; anneaux de couleur phase 203, `321-anneaux.md` ; tampon de l'ItemPMT à 0x9800 phase 204, `322-place-itempmt.md` ; outils de combinaison hors zone phase 205, `323-outils-combinaison.md` ; objets de collection et Photon Drop au butin phase 206, `324-objets-collection.md` ; boucliers hors zone à modèle GC phase 207, `325-boucliers-modeles.md` ; cellules de mag et Christmas Present phase 208, `326-cellules-noel.md` ; mags du niveau 100 phase 209, `327-mags-niveau-100.md` ; FATSIA phase 210, `328-fatsia.md` ; Parasitic gene "Flow" phase 211, `329-flow.md` ; DARK FLOW et DARK METEOR phase 212, `330-dark-flow-meteor.md`) | F6 | 1 par famille |
| O3 | Objets dont l'effet est du code (spéciaux, effets d'arme) | M2, L3 | au cas par cas |
| O4 | Armes de rang S du GC (SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE) — **reportées** (décision de l'utilisateur, 2026-12-21 : pas même l'étude ; à reprendre plus tard, sans doute avec les stats Ultimate) | groupes d'armes au-delà de 138, plage de rang S, modèles | — |

### Z — Zones

| # | Étape | Dépend de | Lots |
|---|---|---|---:|
| Z1 | Temple et Vaisseau en aventure, avec des ennemis de l'Ep1 (cartes DC VERSUS1/2, placements d'une quête) — **fait sauf essai** (phase 144, `docs/dc/249-zones-vr-1.md` : quête hors ligne générée, aucun patch de code) | aucune donnée GC ; patch des boucles de placements limitées aux zones 0..15 | 1–2 |
| Z2 | Tables de zones et d'étages au-delà de 18 entrées — **fait sauf essai** (phase 148, `docs/dc/253-zones-19-1.md` : zone 0x12 par déplacement de 15 tables, 39 références ; étages gardés à 18 comme sur GC ; `tools/relocate.py`) | L4 ou L5 | 2 |
| Z3 | Premier ennemi Ep2 sur une carte DC (une classe fille de `TObjEneDD_ST`, son `.nj`, sa table de création) — **fait sauf essai** (phase 145, `docs/dc/250-ennemi-ep2-1.md` : Dolmolm/Dolmdarl au Vaisseau ; stats, sons et butin du Gobooma) | M2, M3, F2, F3, L3 | 2 |
| Z4 | Une zone Ep2 complète (Jungle Nord, par exemple) : carte, objets, ennemis, son — **lot 1 fait sauf essai** (phase 152, `docs/dc/255-zone-ep2-1.md` : Montagne GC `jungle04` en zone 0x12, placements hors ligne GC (ennemis Ep2 → Ep1 ou Dolmolm), lumière et musique GC, sons du Dolmolm ; GDI) ; **lot 2 fait sauf essai** (phase 154, `docs/dc/256-ennemis-ep2-2.md` : les 69 vrais ennemis Ep2 de la Montagne — Gibbon, Gibbles, Merillia, Gee, Sinow Berill — classes réécrites, une MLT commune sous les anneaux ADX, plus de Dolmolm ; GDI) ; **corrigée et vue dans Flycast** (phase 161, `docs/dc/264-montagne-corrigee.md`) ; **objets GC remis et vus dans Flycast** (phase 163, `docs/dc/266-montagne-objets.md`) ; **quatre parcours** (phase 164, `docs/dc/267-montagne-parcours.md`) ; **rochers et herbe** (phase 165, `docs/dc/268-montagne-rochers.md`) ; **Jungle Nord et Centre de contrôle** (phase 166, `docs/dc/269-jungle-nord-cca.md`) ; **Jungle Est et Côte, Mericarol et Gi Gue** (phase 167, `docs/dc/279-jungle-est-cote.md`), console à essayer | Z2, Z3, F6, F7, F8 | 6–10 |
| Z5 | Un boss Ep2 — **Gal Gryphon fait sauf essai console** (phase 168, `docs/dc/281-arene-gryphon.md` ; décor de l'arène phase 172, `285-decor-arene-gryphon.md`) ; **Barba Ray fait sauf essai console** (phase 173, `286-barba-ray.md`, `287-arene-barba-ray.md`) ; **Gol Dragon fait sauf essai console** (phase 174, `288-gol-dragon.md`, `289-arene-gol-dragon.md`) | Z4 | 4–6 par boss |
| Z6 | Objets GC absents des zones faites — **grande porte, brouillard, repères faits sauf essai console** (phase 169, `docs/dc/282-objets-169.md`). Capsule écartée : elle attend un script de zone que le DC n'a pas | Z4 | fait |
| Z6b | Radar vide dans toutes les zones Ep2 — **corrigé** (phase 169, `docs/dc/282-objets-169.md` §9), vu dans les six zones sous Flycast | Z4 | fait |
| Z7 | Interface de combat GC, demandée par l'utilisateur le 2026-12-20 : plaques, palette d'actions, radar, menus — **fait sauf essai console** (phase 171, `docs/dc/284-interface-combat-gc.md`). Reste au style DC : curseur de visée, carte en grand | Z6 | fait |
| Z8 | Choisir l'épisode 1 ou 2 hors ligne, zones Ep2 en jeu libre — **étape 1 faite, sauf essai console** (phase 190, `docs/dc/310-choix-episode.md`) : neuf zones et trois boss en jeu libre. Code des boss chargé à la demande (phase 192, `docs/dc/312-modules.md`). Olga Flow à l'étage 0xD, par la Côte (phase 193, `docs/dc/313-olga-flow.md`). Butin Ep2 du GC (phase 202, `docs/dc/320-butin-ep2.md`). Labo à l'étage 0 (phase 194, `docs/dc/314-labo.md`). Progression selon les boss (phase 195, `docs/dc/315-progression.md`). En ligne seul avec PNJ, lots 1 et 2 (phase 196, `docs/dc/316-ep2-en-ligne.md`). Ennemis de l'épisode 1 chargés seulement s'ils servent, pas de tampon de démo hors ligne (phase 197, `docs/dc/317-ressources-par-etage.md` ; mesure des Fonds marins : `317a`). Modèles partagés dans les cartes, les Fonds marins haut tiennent (phase 198, `docs/dc/318-modeles-partages.md`). Fonds marins haut et bas en jeu libre, avec Delbiter et Recobox (phase 199, `docs/dc/319-fonds-marins.md`) ; Dolmolm et Dolmdarl dans les Fonds marins (phase 230, `docs/dc/350-dolmolm-fonds-marins.md`) ; Morfos au bas (phase 231, `docs/dc/351-morfos.md`), Sinow Zoa et Deldepth (Objets). Points d'appel pour les quêtes du Labo (phase 232, `docs/dc/352-crochets-de-quete.md`). Cartes `_02` du Temple et du Vaisseau, pour les quêtes 5-3 et 6-3 (phase 233, `docs/dc/353-temple-vaisseau-02.md`). Côte de nuit et Montagne `_02` **reportées** : aucune quête du Labo ne s'en sert, pas de placements en jeu libre (2026-12-21). Code du Dolmolm et du Morfos dans le module des Fonds marins (phase 234, `docs/dc/354-module-fonds-marins.md`). Reste en ligne à plusieurs ([18](18-choix-episode.md) §4) | Z4, Z5 | 5 |
| Z9 | Temple Alpha et Beta, jusqu'au Barba Ray — **fait sauf essai console** (phase 175, `docs/dc/291-temple.md`) : monstres et objets du DC, porte à quatre lampes portée | Z5 | fait |
| Z10 | Vaisseau Alpha et Beta, jusqu'au Gol Dragon — **fait sauf essai console** (phase 182, `docs/dc/296-vaisseau.md`) : monstres et objets du DC, porte à quatre lampes ; identifiants des enfants d'ennemis corrigés dans toutes les quêtes Ep2 | Z9 | fait |
| Z11 | La Tour, jusqu'à l'Epsilon — **fait sauf essai console** (phase 184, `docs/dc/298-tour.md`) : Delbiter, Recobox, Epsilon, Ill Gill et Del Lily portés ; placements des quêtes officielles 223 et 224. Reste environ 30 Ko d'extension | Z10 | fait |

## 3. Ordre conseillé

1. **L1, M1 en parallèle.** Le banc d'essai à sha1 identique et l'export GC. Pas de donnée nouvelle
   dans le jeu.
2. **L2, L3.** On peut alors ajouter du code sans limite de 10 Ko. Premier essai Flycast.
3. **I1, I2.** Premières améliorations d'interface, petites et visibles.
4. **M2, M3, F1–F5.** L'outillage commun aux objets et aux ennemis.
5. **O1 puis Z1.** Une arme GC, puis Temple et Vaisseau en aventure.
6. **Z3.** Un ennemi Ep2 sur une carte existante : il valide toute la chaîne (code, modèle, texture,
   création).
7. **F6, F7, F8, Z2, Z4.** Une vraie zone Ep2. C'est le gros du chantier : environ 20 à 30 lots avec
   ses prérequis.
8. I3–I5, O2–O3 et Z5 selon l'envie.

Total jusqu'à Z3 : environ 20 lots. Une zone Ep2 complète ajoute 20 à 30 lots, et chaque boss 4 à 6.

## 4. Risques

- **RAM** (étude `docs/11-etude-ram.md`, phase 151) : budget d'une zone DC 4,25 Mo de tas (3,73 Mo avec la réserve
  de l'extension) ; zones Ep2 converties de 1,34 Mo (Barba Ray) à 3,98 Mo (jungle03) ; **Seabed ne tient pas** (5,0 à
  5,2 Mo) sans leviers. VRAM sans problème ; RAM son : 11 kHz et tri des sons. Mise à jour phase 153 : Seabed 4,2 à 4,4 Mo,
  seule famille encore au-dessus. Ordre recommandé : Barba Ray et Gol
  Dragon, jungle01/04/07/06, Temple, Vaisseau, Labo, Gal Gryphon, puis jungle02/03/05 et Olga Flow, Seabed en dernier.
- **Place sur le CD-R** (mesuré, phases 142–149) : la piste du jeu n'a que 167 secteurs libres (65 après
  la phase 145). La phase 147 libère **56 289 secteurs (115 Mo) en piste 1**, que le jeu lit déjà (film,
  musiques) : film réduit à 1 s (`--sfd-keep`), `DUMMY.TXT` réduit (`--free-dummy`), fichiers placés là par
  `--low`/`--move` de `tools/dc/cdi_iso.py`. Essai Flycast à faire (`PSOV2_EP_space147.cdi`).
  **Image GDI (phase 149, `docs/dc/254-gdi-1.md`)** : la Dreamcast accepte un GD-ROM (Flycast, émulateur de
  lecteur). Zone haute densité utilisable : **504 000 secteurs** (LBA 45000..548999, ~1 Go ; mesuré sur 8 GD-ROM).
  Tout le CDI (deux sessions, film complet) y tient en 347 273 secteurs : **156 727 secteurs libres (321 Mo)** sans
  rien retirer, 212 866 (436 Mo) avec `--free-dummy --sfd-keep 256`. Sortie de référence : `tools/gdi_build.py` et
  `--gdi DIR` des outils de construction (le GDI corrige l'IP.BIN et `gdg_fs_pvd` du CD-R). Le risque de place
  n'en est plus un pour un GDI. Essai Flycast et GDEMU à faire.

- **Mémoire** : 16 Mo de RAM et 8 Mo de VRAM. Une zone Ep2 tiendrait en VRAM (environ 1,4 à 2 Mo
  estimés). La RAM disponible pour le code et les modèles d'une zone n'est pas encore mesurée.
- **Données des fonctions `near` et ambiguës** : un pointeur oublié ne se voit qu'à l'exécution
  (L4).
- **Réseau** : tout contenu nouveau désynchronise le jeu en ligne. Cibler le hors-ligne, ou adapter
  newserv.
- **Chargeur de l'EP** : non désassemblé ; à lire en L2 avant toute image allongée.
- **GJ** : le format n'est documenté ni chez nous ni dans newserv. Il faut le lire dans le code GC
  (M1, M2).

## 5. Où vont les choses

- Outils qui touchent l'exécutable DC (relink, extension, patchs) : `decomp/tools/`, dans des phases de
  pso-v2-decomp, avec ses règles et ses preuves.
- Outils GC et convertisseurs : `tools/` de ce dépôt.
- Sources portées (C++ mwshc) : un dossier `port/` de ce dépôt. On le liera au binaire par L3.
- Données converties et images : hors dépôt (`disc/`, `../scratch/`).
