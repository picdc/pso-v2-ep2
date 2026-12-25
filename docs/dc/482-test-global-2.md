# 482 — Deuxième test global de l'image commune : Dreamcast contre GameCube (phase 392)

_2026-12-24. Coordination, demande de l'utilisateur. Spec : `specs/392-test-global/`. Image : `zone249.py build --equilibrage gc` sur
master a100582 (phases 340 et 419), quatre cœurs, « contrôle : OK », classes GC présentes. Suite du doc [480](480-test-global-dc-gc.md)._

## En bref

- **Le jeu tourne partout.** 29 arrêts des deux côtés (les 23 de la 390 et six pires vues de la 340), plus six arrêts de classes GC.
  Aucune panne, aucun gel.
- **Les sept écarts de la 390 sont corrigés** : murs d'Olga Flow, ciel de Barba Ray, joueur éclairé, structure orange et terminal du CCA,
  portes des Fonds marins, terminal vert de la Côte, mag vert.
- HUcaseal, FOmar, RAmarl : mêmes corps et mêmes tenues que le GC. TSUMIKIRI J-SWORD en main, Heart Key et 99 Photon Drops recopiés.
- En ligne, newserv local 312b02db : q204, q223 et q224 vont au bout, aucune erreur du serveur.
- **Un défaut nouveau** : une salle du Vaisseau Beta (carte _01) est presque noire sur DC. Déjà présent sur l'image de la 390.
- **Quatre écarts nouveaux, mineurs** : eau des Fonds marins opaque, brume du CCA absente, balises d'un pont de la Jungle Nord éteintes,
  lointain de la Jungle Est vert menthe (attendu, doc 520).
- TA à quatre : une seule carte passe 0,9, la Jungle Est (0,942), sous son exception de 0,961. Tas : 207 Ko au plus bas. Fin de
  l'extension : 8CFFA4C0, marge 22 336 octets sous 8CFFFC00.

## 1. Où regarder

Pour l'utilisateur : `photos/test-global-392/`. Brouillon complet : `../scratch/p392/`.

| Quoi | Chemin (dossier partagé) |
|---|---|
| Film de toute la tournée, côte à côte, titré (13 min 16) | `tournee-dc-gc-392.mp4` |
| Planches contact (DC à gauche) | `planche-contact-ep2.png`, `-ep1.png`, `-classes.png` |
| Une paire de photos par arrêt, une vidéo côte à côte par arrêt | `ep2/`, `ep1/`, `classes/` |
| Écarts et défaut de ce doc | `ecarts/` |
| En ligne : Gallon's Shop, les deux Tours | `en-ligne/` |

Vidéos : 16 s de jeu par côté, remises au temps du jeu. Les deux émulateurs dessinent sur la carte graphique (`vglrun -d egl`,
phase 391) : Dolphin tourne près de la vitesse réelle (un pas de 16 s en 16 à 33 s), Flycast souvent plus vite (3 à 24 s ; sa vidéo
est alors étirée, environ 8 images par seconde). Pas de son.

## 2. Comment

- `tests/jeu/tour392.py gc|dc|planche` reprend `tour390.py` : GC d'abord, variante, position et angle recopiés côté DC.
  Arrêts « vue » : joueur posé au point et à l'angle de la pire vue de la 340, caméra remise derrière lui (L au GC).
  Arrêts « classe » : la classe, la tenue 0 et les objets sont écrits dans la fiche GC au menu (un Dolphin par classe) ;
  la fiche est recopiée côté DC (`fiche_gc_dc`, classes GC) puis la partie relancée.
- `tests/jeu/lancer392.py` lance les essais existants (`quete390`, `descelle419`, `heartkey412`, `pile415`, `boutique417`, `tour416`)
  avec la console inventée de la 390 copiée dans `scratch/p392`.
- TA à quatre : `ta340.py`, équipe lourde (deux Flowen, deux Elly), chaque jeu de placements ; équipe mixte (classes GC) aux trois pires.
- Réseau coupé partout. newserv local `feature/dc-v25` 312b02db (`scratch/p263/build-newserv`), quêtes du serveur de la p181,
  plus q9204, q9223 et q9224 (phases 416 à 418). Écrans Xvfb à nous, quatre cœurs (4-7).

## 3. Arrêt par arrêt

TA : volume rangé, un joueur, pic à l'arrivée et sur la vidéo. Tas : octets libres du tas principal, plus bas des deux relevés.
Monstres : mêmes listes et mêmes nombres que le GC sur tous les étages de zone ; les boss se comptent autrement des deux côtés.

| Arrêt | Variante DC | Tas libre | TA | Verdict |
|---|---|---:|---:|---|
| Labo | 1 | 1 427 808 | 0,75 | OK (le GC joue l'accueil, comme en 390) |
| Temple Alpha | 9 | 787 744 | 0,33 | OK, 18 monstres des deux côtés |
| Temple Beta | 11 | 759 808 | 0,25 | OK |
| Vaisseau Alpha | 14 | 510 400 | 0,63 | OK |
| Vaisseau Beta | 15 | 548 960 | 0,24 | OK |
| CCA | 3 | 1 147 488 | 0,35 | **corrigé** : téléporteur orange, terminal vert, joueur éclairé. **Écart** : brume du GC absente (§4, n° 3) |
| Jungle Nord | 2 | 776 992 | 0,47 | joueur éclairé. **Écart** : balises du pont éteintes (§4, n° 4) |
| Jungle Est | 4 | 451 936 | 0,59 | OK |
| Montagne (combat) | 0 | 813 120 | 0,44 | OK |
| Montagne, Ultimate | 0 | 812 928 | 0,36 | OK ; brouillard rosé attendu (doc 464) |
| Côte | 5 | 738 208 | 0,19 | **corrigé** : terminal vert |
| Fonds marins haut | 19 | 341 664 | 0,47 | **corrigé** : portes du GC. **Écart** : eau opaque (§4, n° 2) |
| Fonds marins bas | 21 | 225 664 | 0,45 | portes : corrigé. Eau opaque. Tas le plus bas de la tournée |
| Gal Gryphon | 6 | 463 584 | 0,47 | OK |
| Olga Flow | 18 | 666 656 | 0,67 | **corrigé** : murs bleus du puits, plus de carré gris |
| Barba Ray | 7 | 1 292 288 | 0,44 | **corrigé** : ciel orangé |
| Gol Dragon | 8 | 1 240 256 | 0,48 | OK |
| Pioneer 2, Forêt 1, Caves 1, Mines 1, Ruines 1, Dragon | | 1 023 488 au plus bas | 0,32 au plus | OK, comme en 390 |
| Jungle Nord, pire vue (460) | 2, jeu 2 | 778 720 | 0,62 | OK, même décor |
| Jungle Est, pire vue (520) | 4, jeu 0 | 324 256 | 0,79 | **Écart attendu** : lointain vert menthe (§4, n° 5) |
| Côte, pire vue (650) | 5, jeu 2 | 735 392 | 0,68 | OK |
| Vaisseau Alpha, pire vue (1200) | 13 | 539 392 | 0,62 | OK (porte fermée côté DC, ouverte côté GC : état de la porte) |
| Vaisseau Beta, pire vue (1300) | 16 | 501 856 | 0,69 | **Défaut** : salle presque noire (§4, n° 1) |
| Fonds marins bas, pire vue (480) | 22 | 309 280 | 0,55 | OK |

Classes GC (Temple Alpha et CCA, de dos et de face) :

| Classe | Tenue | Objets relus dans la fiche DC | Verdict |
|---|---|---|---|
| HUcaseal | corps, tête, couleurs comme au GC | TSUMIKIRI J-SWORD (003200) en main, Heart Key (030E07 → 030E6A), 99 Photon Drops (031000) | OK |
| FOmar | idem | Heart Key, 99 Photon Drops | OK |
| RAmarl | idem | Heart Key, 99 Photon Drops | OK |

Autres essais :

| Essai | Résultat |
|---|---|
| SEALED J-SWORD (`descelle419`) | 22 998 → 23 000 victimes, « Use », TSUMIKIRI J-SWORD : OK (4 contrôles) |
| Heart Key, AMORE ROSE (`heartkey412`) | trois combinaisons, la rose sur deux classes : OK (8 contrôles) |
| Pile de 99 (`pile415 pile`) | place, ramassage, lâcher, reprise : OK (8 contrôles) |
| q223 The East Tower (9223), en ligne | Paganini, étage 17, Epsilon, données, retour ; compteur 2 = 0x20 ; aucune erreur |
| q224 The West Tower (9224), en ligne | Hopkins, son père, données aux Fonds marins (10), étage 17, retour ; compteur 2 : 0x20 → 0x60 ; aucune erreur |
| q204 Gallon's Shop (9204), en ligne | Transport, boutique, menu du père (échange, ES, photon), échange fait : 99 → 18 Photon Drops ; aucune erreur. Lot reçu non relu dans le sac (§5) |
| Guichet du Labo | décor du comptoir bon (phase 337) |

## 4. Écarts et défaut trouvés

Photos : `ecarts/` du dossier partagé.

1. **Défaut — Vaisseau Beta, carte `map_space02_01` (4:16), salle autour de (18, 80, 458).** Sur DC, la salle est presque noire :
   ni sol éclairé, ni plates-formes, ni la planète par la baie. Sur GC, la salle est entière. Vu dans quatre directions par `ta340 --photos`
   (`5-vaisseau-beta-salle-noire-quatre-vues.png`). **Déjà là sur les images de la 339 et de la 390** : pas dû à la vue raccourcie de la 340.
   Le TA mesuré y est pourtant de 0,85 à quatre.
   **Expliqué en phase 344 (doc [543](543-ecarts-392.md)) : pas un défaut.** Le GC est noir aussi, jusqu'à l'interrupteur ; notre banc GC montrait
   les objets d'une autre carte.
2. **Eau des Fonds marins opaque.** Le GC laisse voir le sol à travers l'eau ; le DC montre une nappe sombre (bas) ou bleue (haut).
   Les stries blanches de la 390 ont disparu (phase 331). `1-eau-fonds-marins-*.png`.
3. **Brume du CCA absente sur DC.** Le GC, rendu sur la carte graphique, montre une brume grise épaisse au CCA ; le rendu logiciel de la 390
   la montrait à peine. `2-brume-cca.png`. Phase 344 : particules du GC, non portées.
4. **Jungle Nord, balises du pont** : cyan et lumineuses sur GC, grises sur DC. `3-lampes-pont-jungle-nord.png`.
   **Corrigé en phase 344** : c'était la porte à faisceau, invisible depuis la phase 163.
5. **Jungle Est, lointain vert menthe.** À la pire vue, le fond de la cascade est une silhouette vert menthe sur DC, une jungle dense sur GC.
   C'est le prix de la vue à 520 (doc 520 §4). `4-lointain-jungle-est.png`.

Différences attendues, comme en 390 : ombre ronde sous le joueur sur DC ; dialogue d'arrivée selon la fiche ; brouillard de la Montagne.

## 5. Relevés DC

**TA à quatre (`ta340.py`, pire vue, équipe lourde)** — limite 0,9 ; Jungle Est : 0,961.

| Étage | Pire | Tas au plus bas |
|---|---:|---:|
| Temple Alpha (1:9, 1:10) | 0,527 | 737 Ko |
| Temple Beta (2:11, 2:12) | 0,617 | 731 Ko |
| Vaisseau Alpha (3:13, 3:14) | 0,795 | 484 Ko |
| Vaisseau Beta (4:15, 4:16) | 0,852 | 476 Ko |
| CCA (5:3, trois jeux) | 0,595 | 1 111 Ko |
| Jungle Nord (6:2, trois jeux) | 0,886 | 750 Ko |
| **Jungle Est (7:4, trois jeux)** | **0,942** (7:4:0) ; 0,845 et 0,876 | 311 Ko |
| Montagne (8:0, 8:1, deux jeux) | 0,757 | 780 Ko |
| Côte (9:5, trois jeux) | 0,852 | 592 Ko |
| Fonds marins hauts (10:19, 10:20) | 0,879 | 319 Ko |
| Fonds marins bas (11:21, 11:22) | 0,811 | **207 Ko** |
| Olga Flow (13:18) | 0,897 (trois points seulement) | 648 Ko |

- **Seule valeur au-dessus de 0,9 : Jungle Est 7:4:0, 0,942** (8 vues sur 349), sous l'exception de 0,961. Équipe mixte (classes GC) :
  0,928 (4 vues). La 340 donnait 0,926 : écart du même ordre que la variation d'un passage à l'autre (environ 0,04).
- Olga Flow : 0,897, au bord. Point mesuré en (−9982, 0, 18), hors de l'arène jouée. Phase 344, en combat : 0,665 (doc 543).
- Gal Gryphon, Barba Ray, Gol Dragon : `ta340` refuse ces cartes (trop peu d'objets pour reconnaître les placements). À un joueur, en
  combat : 0,47, 0,44, 0,48.
- Équipe mixte : Jungle Nord 0,847, Jungle Est 0,928, Côte 0,832.

**Un joueur (tournée)** : TA 0,79 au plus (Jungle Est, pire vue) ; tas 225 664 au plus bas (Fonds marins bas). Ennemis et objets : relevés par
arrêt dans `tour/*/dc.json`.

**Fin de l'extension** : `__ext_end` = 8CFFA4C0. Limite 8CFFFC00 : marge 0x5740, 22 336 octets.

## 6. Pas fait, et pourquoi

- **Quête hors ligne q201** : `quete390.py` date d'avant le petit menu du guichet (« Quests / Recruit a partner », phase 405) et d'avant les
  nouvelles quêtes ; il a pris « Magnitude of Metal » au lieu de « Dream Messenger ». Liste du guichet photographiée, comptoir bon. Non rejouée.
  **Fait en phase 426** ([536](536-trous-test-global.md)) : jouée jusqu'à la récompense.
- **Lot de Gallon** : l'échange a pris 81 Photon Drops et le père a remercié, mais aucun objet nouveau n'est relu dans le sac. La 417 avait
  vu le lot (Monomate) avec un autre rang. À regarder si le lot de ce rang est censé tomber au sol ou arriver plus tard.
  **Réglé en phase 424** ([534](534-gallon-echange.md)) : l'essai lisait le sac trop tôt ; le lot arrive bien.
- **Boss à quatre** : voir §5.
- **Sons, cadence console** : comme en 390, aucun son, aucune cadence valable pour une console.
- **Sauvegarde 296, en ligne Ep2 (`ep2_enligne`)** : non rejoués ici (vus en 390). Le jeu en ligne Ep2 passe par les trois quêtes.
  **Fait en phase 426** ([536](536-trous-test-global.md)) : bons tous les deux.
- **q201 côté GC, Tours côté GC** : ce sont des quêtes ; pas de comparaison GC.
- Les essais en ligne ont été relancés deux fois : les menus du guichet ont changé (catégories du serveur complet, deux quêtes dans
  « Control Tower » et dans « Shops »), et q224 demande `--etages 10,17`. Les échecs du premier passage venaient de l'essai, pas du jeu.

## 7. Outils ajoutés

- `tests/jeu/tour392.py` : la tournée (GC, DC, planche, film). Pièces de `tour390.py`.
- `tests/jeu/lancer392.py` : lance un essai de `tests/jeu` dans le brouillon de la 392 (console inventée copiée, quatre cœurs).

Aucun code de jeu changé.

Suite (`tests/run.py --slow -j 3`, quatre cœurs) : 1256 tests, 1 échec, `test_jeu_pilote.test_progression_en_ligne`
(aucune zone ouverte hors ligne relue). Relancé seul : bon. La machine faisait tourner d'autres Flycast en même temps : instable sous charge.
