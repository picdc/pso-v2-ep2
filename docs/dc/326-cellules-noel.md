# 326 — Cellules de mag et Christmas Present (phase 208)

_2026-12-21. Spec : `specs/208-cellules-noel/`. Suite de [325](325-boucliers-modeles.md) ; mêmes mécanismes que les
combinaisons ([295](295-combinaisons.md)) et les cadeaux ([299](299-addslot-cadeaux.md))._

## 1. Objets

| Objet | Code GC | Code DC | Id | Mag donné |
|---|---|---|---|---|
| Heart of Chu Chu | 030E0B | 030E5C | 31F | CHU CHU |
| Heart of Angel | 030E0D | 030E5D | 320 | ANGEL'S WING |
| Heart of Devil | 030E0E | 030E5E | 321 | DEVIL'S WING ; sur DEVIL'S WING : DEVIL'S TAIL |
| Kit of Hamburger | 030E0F | 030E5F | 322 | HAMBURGER (sur un seul mag) |
| Panther's Spirit | 030E10 | 030E60 | 323 | PANZER'S TAIL (sur un seul mag) |
| Kit of MARK3, MASTER SYSTEM, GENESIS, SEGA SATURN, DREAMCAST | 030E11 à 030E15 | 030E61 à 030E65 | 324 à 328 | MARK3 puis chaque console à partir de la précédente |
| Heart of KAPU KAPU | 030E26 | 030E66 | 329 | KAPU KAPU |
| Christmas Present | 031500 | 030E67 | 32A | cadeau |

- Les mags d'arrivée existent tous en Ver.2 (0x2C à 0x38) ; aucun modèle à ajouter.
- Le GC ne passe pas par la fonction des cellules 0 à 5 (8011136C, comme `mag_evolve_by_section_id` du DC) : ces cellules
  sont des combinaisons de l'ItemPMT, avec un mag équipé comme pièce (newserv `player_use_item`, faits seulement).
- « DAVIL'S TAIL » sur GC : faute ; c'est DEVIL'S TAIL (023800). Exception notée dans l'outil (`COMBI_RENAMED`).

## 2. Combinaisons (`combi179.cpp`)
- 100 lignes de plus (150). Pièce `02 tt FF` : un mag de type tt, de tout niveau.
- Conditions du GC : niveau du mag (octet 9 de la ligne) et niveau du joueur (octet 11). Les Kit : MARK3 sur un Mag, joueur
  niveau 60 ; MASTER SYSTEM sur MARK3, mag 60, joueur 70 ; … ; DREAMCAST sur SEGA SATURN, mag 100, joueur 100. Les Heart :
  mag 50 (Chu Chu, KAPU KAPU) ou 100 (Angel, Devil).
- Le champ « grind » de notre table porte le niveau du mag quand la pièce est un mag (le GC n'a jamais les deux).
- Le mag change de type seulement : la nouvelle donnée est l'ancienne, octet de type changé (niveau, stats, synchro, blasts
  gardés), comme sur GC. Il est créé puis rééquipé, comme les autres combinaisons.
- Deuxième plage d'outils pour `is_tool` : 030E5C à 030E67 (après les objets de collection de la phase 206).

## 3. Cadeaux (`gift185.cpp`)
- Christmas Present : Heart of Angel, Heart of Devil, Kit of Hamburger, Panther's Spirit, Kit of MARK3 (15 chacun),
  MASTER SYSTEM 10, GENESIS 7, SEGA SATURN 5, DREAMCAST 3. Table du GC.
- Jack-O'-Lantern : Heart of Chu Chu et Heart of KAPU KAPU (13 chacun) reviennent ; seul AMORE ROSE reste retiré (remis en 412, doc 512).
- Christmas Present revient dans les rares de l'épisode 2 (retiré en phase 202 faute d'objet).
- Pas vendus.

## 4. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_combinaisons`) | Heart of Angel, Chu Chu, Kit of MARK3, MASTER SYSTEM, Heart of Devil | permis ou grisé selon le type, le niveau du mag et du joueur |
| qemu (`test_cadeaux`) | tous les tirages | poids du GC (Christmas Present : 100) |
| Flycast, Forêt 1, HUmar | mag 0205 niveau 100, Heart of Angel | ANGEL'S WING, même niveau et mêmes stats (relus dans la sauvegarde), ailes vues |
| Flycast | Mag niveau 5, Kit of MARK3 | MARK3, équipé, modèle vu |
| Flycast | deux Christmas Present | Heart of Devil, Kit of MARK3 |

Pas vu : les autres consoles, jeu en ligne.

## 5. Contrôles
Image `zone193.py` (master 3efa4fc) : « contrôle : OK », piste 3 sha1 `dbef99311f450afdaf29ef73f29941f49e57cbe6`.
Extension : 208 736 octets libres (1 184 de moins). ItemPMT : 30 304 octets sur 38 912.
