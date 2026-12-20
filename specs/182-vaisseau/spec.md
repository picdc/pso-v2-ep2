# Spec: Phase 182 — Le Vaisseau (Alpha et Beta)

Suite des intégrations de l'épisode II. Même recette que la phase 175 (`docs/dc/291-temple.md`). Doc prévue : `docs/dc/296-vaisseau.md`.

## Constat
- Parcours hors ligne : `map_space01_00`, `_01`, `map_space02_00`, `_01`. Boss : Gol Dragon (étage 4, phase 174).
- **Les sept types d'ennemis ont leur classe dans la Ver.2** (type : fabrique, rangs enfants de la table du DC) :
  0x43 `TObjEneBm5Wolf` 8C060C88 ; 0x65 `TObjEnePanarms` 8C11ADA0, 2 ; 0x80 `TObjEneDubchik` 8C0CE4C4 ;
  0x81 `TObjEneGyaranzo` 8C108FD4 ; 0x85 `TOCtrlDubchik` 8C1A0E64 ; 0xA0 `TObjEneSaver` 8C0BCFC0 ;
  0xA1 `TObjEneRe4Sorcerer` 8C0C8EE4, 2.
- **Objets nouveaux par rapport au Temple** : 0x0B, 0x18, 0x101, 0x153, 0x160, 0x191, 0x192, 0x193 ont une classe dans la Ver.2
  (0x160 a deux candidates : `TObjFogCollisionPoison`, `TObjWarpBoss03` ; à trancher sur le GC).
- **À écrire : 0x1C0 `TODoorFourLightSpace`** (2 à 4 par parcours), sœur de la porte 0x1AB. Mêmes paramètres, jusqu'à quatre
  lampes utiles. Modèle `bm_obj_door_space.bml`, texture `obj_door_space_green.gvm`.
- Téléporteurs : param4 vaut 3 (Alpha) et 4 (Beta). Celui du boss s'ouvre avec l'interrupteur 36 ou 43.
- Sons : les numéros sont écrits en dur comme au Temple. Les relever classe par classe : les bornes par nom en mélangent plusieurs.

## Critères
1. Les quatre parcours se jouent hors ligne, d'Alpha à Beta puis au Gol Dragon, départs d'aller compris (Alpha à un étage plus bas).
2. Ennemis, vagues et fiches de combat du GC ; sons et fiches d'origine remis en ville.
3. Les portes à quatre lampes s'ouvrent.
4. La mémoire suffit ; Temple, jungle et boss marchent toujours.

## Hors périmètre
Objets rares (`docs/17-objets-absents.md`), capsule 0x229, mode en ligne, console.
