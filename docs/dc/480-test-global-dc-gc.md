# 480 — Test global de l'image commune : Dreamcast contre GameCube (phase 390)

_2026-12-23. Coordination, demande de l'utilisateur. Spec : `specs/390-test-global/`. Image : `zone249.py build` sur master 6828eee
(équilibrage gc), « contrôle : OK », piste 3 `0f77adae…`. Photos, vidéos, relevés : `../scratch/p390/` (hors dépôt)._

## En bref

- **Le jeu tourne partout.** 23 arrêts des deux côtés, aucune panne, aucun gel. Même étage, même variante, même endroit.
- Monstres : **mêmes listes, mêmes nombres, mêmes fiches** que le GC, en Normal et en Ultimate (Ul Gibbon : 225 PV en Normal,
  2 063 en Ultimate, des deux côtés).
- Sauvegarde (format 296) et rechargement : bons. En ligne, épisode 2 contre le newserv local : bon. Quête « Dream Messenger » : bonne.
- **Sept écarts visibles**, aucun bloquant (§4). Les deux plus nets : arène d'Olga Flow sans ses murs, arène de Barba Ray sans son ciel.

## 1. Où regarder

| Quoi | Chemin (dans `../scratch/p390/`) |
|---|---|
| Planche contact (toutes les paires, DC à gauche) | `planche-contact.png` |
| Film de toute la tournée, côte à côte, titré (7 min 50) | `tournee-dc-gc.mp4` |
| Une paire de photos par arrêt (départ et fin) | `tour/ep2/paires/*.png`, `tour/ep1/paires/*.png` |
| Une vidéo côte à côte par arrêt | `tour/ep2/paires/cote-a-cote-*.mp4`, `tour/ep1/paires/…` |
| Démarrage et menus, côte à côte | `tour/ep2/paires/cote-a-cote-menus.mp4` ; photos `tour/ep2/dc-m*.png`, `gc-m*.png` |
| Relevés | `tour/ep2/dc.json`, `gc.json`, `journal.jsonl` ; idem `tour/ep1/` |
| Quête q201 | `quete/q201/` (photos, `quete.mp4`, `quete.json`) ; liste du guichet : `quete/liste/m.png` |
| En ligne | `flycast/parties/p390-enligne/` (photos 1 à 5, `resultat.json`) |
| Sauvegarde | `sauve/resultat.json` ; parties `flycast/parties/p390-sauve-1`, `-2` |
| Gol Dragon, rendu Flycast « par pixel » | `tour/gol-rend3/` |

Les vidéos sont remises au **temps du jeu** : 16 s de jeu de chaque côté. Dolphin, en rendu logiciel, tourne à 0,2 fois la vitesse :
sa vidéo est donc saccadée (environ 5 images par seconde de jeu). Flycast va à peu près à vitesse normale.

## 2. Comment

- `tests/jeu/tour390.py gc|dc|planche`. Le GC passe d'abord : il note la variante tirée, la position et l'angle du joueur à
  l'arrivée. Le DC charge la même variante (zone 0x12 : première variante de l'étage + celle du GC) et pose le joueur au même endroit.
- Personnage : « Tali » (RAcaseal niveau 1) de la carte GC, recopiée côté DC (`fiche_gc_dc.py`). PV tenus à 999 pendant les vidéos.
- Chaque vidéo : 6 s immobile, 8 s de marche au stick, puis immobile. Arrêts « combat » : le joueur attaque (X) le monstre le plus proche.
- DC : sonde du TA de la phase 316 (Flycast en 32 Mo, RAM haute), tas libre (liste du tas principal, comme la phase 355).
- Écrans : Dolphin :141, Flycast :151 et :152. Réseau coupé. Console inventée (copie de `scratch/p220/flycast-base`).
- Sauvegarde : `sauve296.py` ; en ligne : `ep2_enligne.py` (newserv de `scratch/p181`, branche locale `feature/dc-v25`) ;
  quête : `tests/jeu/quete390.py`. Les trois par `tests/jeu/console390.py` (même console inventée).

## 3. Arrêt par arrêt

TA : volume rangé à l'écran, pic sur la vidéo, en fraction de 0x10F700. Tas : octets libres du tas principal à l'arrivée.

| Arrêt | Variante DC (GC) | Monstres DC = GC | Tas libre | TA | Verdict |
|---|---|---|---:|---:|---|
| Labo (ville Ep2) | 1 (0) | — | 1 428 608 | 0,75 | OK. Le GC joue l'accueil du Labo, le DC part de l'entrée (chemin différent) |
| Temple Alpha | 9 (0) | 14 : Dimedian, Rappy, Moja, Re2Flower | 788 544 | 0,33 | OK, vues presque identiques |
| Temple Beta | 11 (0) | 7 | 761 216 | 0,25 | OK |
| Vaisseau Alpha | 14 (1) | 2 : Bm5Wolf | 511 936 | 0,75 | OK |
| Vaisseau Beta | 16 (1) | 0 | 503 424 | 0,68 | OK |
| CCA | 3, 2 (0, 2) | 0 | 1 172 800 | 0,30 | **écart** : décor et éclairage (§4, n° 3 et 4) |
| Jungle Nord | 2 (0) | 2 : Merillia | 931 552 | 0,18 | joueur sombre (§4, n° 3) |
| Jungle Est | 4, 2 (0, 2) | 3 : Merillia | 480 608 | 0,67 | OK |
| Montagne (combat) | 1, 1 | 3 : Ul Gibbon, Merillia ; fiches identiques | 839 104 | 0,45 | OK ; joueur sombre |
| Montagne, Ultimate | 1, 1 | 3 ; Ul Gibbon 2 063 PV, ATP 1 576 des deux côtés | 839 072 | 0,33 | OK ; brouillard court (§4, n° 8) |
| Côte | 5 (0) | 2 : Gee | 644 128 | 0,17 | terminal gris (§4, n° 6) |
| Fonds marins haut | 20 (1) | 3 : Recobox | 396 416 | 0,53 | portes (§4, n° 5) |
| Fonds marins bas | 21 (0) | 6 : Morfos, Recobox | 261 088 | 0,71 | portes ; tas le plus bas de la tournée |
| Gal Gryphon | 6 | boss, intro et combat | 464 384 | 0,47 | OK |
| Olga Flow | 18 | boss, intro jouée | 979 104 | 0,39 | **écart** : murs absents (§4, n° 1) |
| Barba Ray | 7 | boss, il attaque | 1 293 088 | 0,43 | **écart** : ciel noir (§4, n° 2) |
| Gol Dragon | 8 | boss, intro et combat | 1 241 792 | 0,48 | OK ; pas de plaque noire vue, rendu par défaut ni « par pixel » |
| Pioneer 2 (Ep1) | 0 | — | 2 180 416 | 0,05 | OK (dialogue du Principal différent : progression de la fiche) |
| Forêt 1 (vague) | 0, 2 | 2 Booma, mêmes fiches | 1 584 320 | 0,11 | OK, vague et combat |
| Caves 1 | 1, 0 | 0 | 1 046 400 | 0,15 | OK |
| Mines 1 | 2, 1 | Gillchic (salle d'après) | 1 220 960 | 0,36 | OK |
| Ruines 1 | 1, 0 | 0 | 1 300 160 | 0,29 | OK |
| Dragon | 0 | boss, intro et combat | 2 044 992 | 0,21 | OK |

Autres essais :

| Essai | Résultat |
|---|---|
| Démarrage, titre, carte, mode, épisode, ville | OK des deux côtés. Écran « Episode 1 / Episode 2 » du DC à la place de celui du GC |
| Sauvegarde 296 et rechargement | OK : `PSO______SYS` intact, `PSO_V25__SYS` de 20 blocs, bloc scellé et « converti », même personnage rechargé |
| En ligne, épisode 2 (newserv local) | OK : partie marquée Ep2, zones 0x12, PNJ « ASH » créé par `$npc`, Temple Alpha, retour ville, aucune erreur serveur |
| Quête « Dream Messenger » (q201), hors ligne | OK : liste du guichet (une quinzaine de quêtes, Labo et Côte de nuit compris), offre, Labo de la quête, Côte de nuit (étage 16, variante 27), 30 s jouées, pas de plantage |

## 4. Écarts trouvés (DC contre GC)

Classés du plus visible au moins visible. Aucun ne bloque le jeu. Photos dans `../scratch/p390/tour/`.

1. **Arène d'Olga Flow : murs absents.** Sur DC, le puits autour de la plate-forme est noir, avec des points de lumière ; sur GC,
   des murs bleus éclairés. Pendant l'intro, un carré gris translucide entoure Olga sur DC. Photos : `ep2/paires/e2-0d-olga-flow.png`,
   `-fin.png` ; vidéo `ep2/paires/cote-a-cote-e2-0d-olga-flow.mp4` (4 s, 8 s, 12 s).
2. **Arène de Barba Ray : ciel noir.** Le ciel orangé du GC manque ; le reste de l'arène est là. `ep2/paires/e2-0e-barba-ray.png`.
3. **Joueur trop sombre en plein air de l'épisode 2.** Tali est presque noire sur DC au CCA, en Jungle Nord, en Montagne, sur la Côte ;
   normale au Temple, au Vaisseau et dans l'épisode 1. Éclairage des personnages de la zone 0x12 à revoir. `ep2/paires/e2-05-cca.png`,
   `e2-06-jungle-nord.png`, `e2-09-cote.png`.
4. **CCA : décor différent.** Le GC a, en haut à gauche, une structure éclairée en orange et un objet vert ; le DC a une boîte bleue à
   gauche et pas la structure. La porte du fond est aussi plus éclairée sur GC. `ep2/paires/e2-05-cca.png`.
5. **Fonds marins : portes d'aspect différent.** Même porte : quatre voyants verts sur DC, deux barres cyan sur GC (état de la porte
   ou texture). `ep2/paires/e2-0a-seabed-haut.png`, `e2-0b-seabed-bas.png`.
6. **Côte : écran du terminal gris** sur DC, vert sur GC. `ep2/paires/e2-09-cote.png`.
7. **Couleur du mag** : rouge sur DC, vert sur GC (octet de couleur recopié tel quel, doc 342 §3 « à vérifier »). Toutes les photos.

Différences attendues, pas des défauts :

8. Montagne vue de haut : brouillard court et rosé sur DC, vue lointaine sur GC. C'est le remède de la phase 354 (doc 464).
   La teinte reste à comparer. `ep2/paires/e2-08u-montagne-ultimate.png`.
9. Ombre ronde sous le joueur sur DC, aucune sur GC. Écran du DC en 4:3 plein, Dolphin avec bandes noires.
10. Dialogue d'arrivée (Labo, Principal) : il dépend de la progression de chaque fiche, pas de l'image.

Note de Lieux (2026-12-23) : Jungle Nord monte à 0,924 de la zone du TA, joueur posé au sol en (80, 0, −870). Correction prévue en
phase 358. Pas vu ici : la tournée ne passe pas à cet endroit (0,18 à l'arrivée).

## 5. Pas testé, et pourquoi

- **Sons** : ni Flycast ni Dolphin n'ont de sortie son ici. Les vidéos sont muettes.
- **Cadence** : Flycast ne compte ni les caches ni la puce graphique ; Dolphin en rendu logiciel tourne à 0,2 fois la vitesse.
  Aucun chiffre de cadence ne vaut pour une console. Le pas du jeu reste régulier dans Flycast (480 pas en 13 à 35 s de mur, selon la charge).
- **Rais de lumière** : présents des deux côtés dans les jungles, mais une photo fixe ne permet pas de les juger.
- **Techniques** : Tali est une androïde. Pas de technique lancée. Voir les phases 302 et 445.
- **Armes de Montague, objets portés, règles GC (doc 450)** : non rejoués ici ; couverts par leurs phases (327, 328, 370, 460 à 463).
- **PNJ équipiers hors ligne** : non vus ; en ligne, un PNJ créé (ASH) et suivi au Temple.
- **Côte de nuit et Tour côté GC** : ce sont des étages de quête sur GC. q201 jouée côté DC seulement.
- **Passer d'un épisode à l'autre en ville** : ni le GC ni le DC ne le font ; les deux passent par le menu (écran d'épisode), vu des deux côtés.
- **Classes GC (HUcaseal, FOmar, RAmarl)** : pas dans master 6828eee.
- **Banque à 200 places, matériaux (297, 298)** : non vus ; seul le socle 296 a été rejoué.
- **Position GC de l'arrêt Ultimate** : lue à (0, 0, 0) au moment du relevé (joueur pas encore placé). Les deux côtés y ont été posés :
  même vue, utile quand même. Le combat, lui, est au même endroit.

## 6. Outils ajoutés

- `tests/jeu/tour390.py` : la tournée (GC, DC, planche). Pièces de `banc_gc_dc.py`, sonde de la phase 316 (lue dans `scratch/p390/sonde`).
  Flycast : marche par `flycast.input.setAxis(1, 2, -32000)` (axe 2 = stick vertical ; la croix ne fait pas marcher).
  `--rendu 3` : tri des transparences par pixel (doc 467).
- `tests/jeu/quete390.py` : une quête Ep2 prise au guichet du Labo, photos et vidéo.
- `tests/jeu/console390.py` : lance un essai de `tests/jeu` avec une autre console inventée et un autre dossier de parties.

Aucun code de jeu changé. Aucun mot du jeu, aucun octet d'extension.
