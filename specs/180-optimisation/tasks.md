# Tasks: Phase 180

## Lot 1 — Trouver le coupable

- [x] T101 Boucle d'image, attente de la puce et durée du rendu (docs/dc/300 §2)
- [x] T102 Afficheur : `ext/chrono180/`, `tools/dc/chrono180.py`, `patches/newserv/FrameTimes.s`
- [x] T103 Tests : `tests/test_code_chrono.py`, `tests/changements/180-chrono.json`
- [x] T104 Scènes chargées : `tests/jeu/scenes.py`, 4 zones ; profils sur le banc
- [x] T105 Étude du compilateur sur 8C011960 (docs/dc/300 §4)
- [ ] T106 Essai sur console (utilisateur, docs/TODO-essais.md) : logique, dessin ou puce graphique ?

## Lot 2 — Profileur et scènes

- [x] T201 Copie de la mémoire d'un seul coup (`Partie.copier_memoire`) ; code d'origine remis
- [x] T202 21 scènes, rejouées sans erreur ; `tests/scenes.csv`
- [x] T203 `tests/profil.py`, compteur de coût dans `tests/moteur/sh4.c` (-DPROFIL)

## Lot 3 — Filet

- [x] T301 Jumeaux et budget : `tests/jumeaux.py`
- [x] T302 Ombre, entrées bousculées : `sh4_shadow`
- [x] T303 Mutations, `fipr` faussée : `tests/test_code_jumeaux.py`
- [ ] T304 Polygones inventés (types 8 et 16, sols verticaux), avant de réécrire la recherche du sol

## Lots 4 à 6 : pas commencés (plan.md §5)

Candidat du lot 4 : le test des murs 8C011960 (docs/dc/301 §2).
