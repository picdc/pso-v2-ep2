# Phase 160 — Tâches

## Lot 0 — Socle (fait, 2026-12-19)
- [x] Interpréteur SH-4, contrôlé contre qemu-sh4 (`tests/moteur/sh4.c`, `tests/banc.py`, `tests/test_moteur.py`)
- [x] Comparaison avec manifeste, `run.py --image / --extension / --changements` (`tests/comparer.py`)
- [x] Manifestes de demo142, 155, 156, 157 : 0 faute ; un écart non déclaré est refusé (`tests/test_comparer.py`)
- [x] Registre de 16 invariants, chacun avec une mutation témoin (`tests/invariants.csv`, `tests/invariants.py`)
- [ ] Carte des symboles pour un jeu relié à d'autres adresses (refusé clairement pour l'instant)

## Lot 1 — Comparaison automatique (fait, 2026-12-19)
- [x] Générateur d'entrées (`tests/essais.py`)
- [x] Les 15 119 fonctions classées, avec couverture et mutations (`tests/recensement.csv`)
- [ ] 718 fonctions « à préparer », 7 054 « partielles » : reprises par domaine dans les lots 2 à 8
- [x] 8C09C93C perd r8 : seulement avec une clé de partie hors de 0..4, impossible en jeu (docs/dc/262)

## Lot 4 — Sauvegarde et progression (fait, 2026-12-19)
- [x] Fausse carte mémoire, cinq chemins de sauvegarde en jeu et sauvegarde hors ligne (`tests/invariants_sauvegarde.py`)
- [x] Fiche, version 1, Guild Cards, banque, drapeaux, zones, difficultés, quêtes : 16 règles (docs/dc/263)
- [x] Menus d'erreur de la sauvegarde (avec le lot 8)

## Lot 6 — Quêtes (fait, 2026-12-19)
- [x] 17 règles ; les 119 opcodes du disque ont un test (`tests/invariants_quetes.py`, docs/dc/273)
- [x] Les 21 quêtes du disque jouées à blanc jusqu'à leur réussite (`tests/test_quetes_jouees.py`)
- [ ] Événements d'étage (table 8C3255A0), quêtes de défi et de combat

## Lot 7 — Ennemis, objets de carte, tâches, tas (fait, 2026-12-19)
- [x] 21 règles (`tests/invariants_moteur.py`, docs/dc/274)
- [x] Les 264 classes créables naissent, vivent 60 images et meurent sans faute ni fuite (`tests/classes.csv`)
- [ ] Mort des boss hors du jeu (vue dans Flycast, lot 9)

## Lot 9 — Flycast piloté (fait, 2026-12-19)
- [x] Pilotage par le Lua de Flycast, écran virtuel, réseau coupé, identité inventée (`tests/jeu/`, docs/dc/265)
- [x] 15 zones × 4 difficultés, sans patch et avec 156 + 157 : 92 visites chacun, aucune panne, aucun écart
- [x] Ruines 3 en Ultimate ; contre-épreuve avec l'ancien GDI fautif
- [x] En ligne avec newserv local, sans Internet : connexion rapide (157), Dragon vaincu, Grottes ouvertes hors ligne
      (156 et sa version newserv), témoin sans patch
- [x] Les quatre boss jusqu'à la victoire, hors ligne et en ligne (PV mis à 0 par l'essai) ; les quatre zones ouvertes
      hors ligne (156), témoin sans patch
- [x] Annulation de la numérotation (157) : pas de rappel, reconnexion possible
- [x] Partie à deux : rejoindre n'écrit rien dans la fiche, un boss compte pour les présents (`tests/jeu/multi.py`)
- [x] À trois : le meneur s'éteint pendant le combat du Dragon, les deux autres finissent et gardent la victoire
- [x] Console sans fournisseur d'accès, ou avec la connexion 2 seule (`tests/jeu/fai.py`) ; extension 155

## Lot 2 — Combat et personnages (fait, 2026-12-19)
- [x] 34 règles : toucher, dégâts, éléments, états, techniques, niveaux, mort (`tests/invariants_combat.py`, docs/dc/270)
- [ ] Versions propres aux ennemis et aux boss ; 151 classes d'armes ; techniques en vol

## Lot 3 — Objets (fait, 2026-12-19)
- [x] 28 règles : sac, banque, équipement, boutiques, tekker, mags, butin, meuleuses (`tests/invariants_objets.py`, docs/dc/271)
- [ ] Butin des 39 autres fichiers ; fenêtres ; nourrir un mag porté

## Lot 5 — Réseau (fait, 2026-12-19)
- [x] 15 règles : commandes, sous-commandes, chiffrement, trois consoles simulées (`tests/invariants_reseau.py`, docs/dc/272)
- [ ] Paquets des boss (routage seulement), mort d'un joueur envoyée, délais de la pile

## Lot 8 — Menus (fait, 2026-12-20)
- [x] 14 règles : menus, saisie, textes, menu principal, 24 écrans du titre, erreurs de carte (`tests/invariants_menus.py`, docs/dc/275)
- [ ] Clavier USB, salon en ligne, plan et tableau de quête

## Lot 10 — Mutations (fait, 2026-12-20)
- [x] Campagne complète : 80,7 % des 17 362 mutations vues (`tests/campagne.py`, `tests/campagne.csv`, docs/dc/276)
- [x] Huit règles de sauvegarde de plus
- [ ] Objectif de 80 % : atteint en combat et objets ; réseau 77,6 % et sauvegarde 73,8 % en brut, écarts expliqués
