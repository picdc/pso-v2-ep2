# Epsilon et ses gardes sur le DC (phase 184, lot C)

_Essayé depuis dans Flycast : voir `298-tour.md` §7. Les lignes « pas essayé dans le jeu » ont été retirées ; ce qui reste supposé
est listé en fin de page._

_2026-12-20. Classes GC `TObjEneEpsilonBody` et `TObjEneEpsilonGuard` (type 0xE0 de la zone 35). Ailleurs, 0xE0 est le
Sinow Zoa. Code : `ext/enemy184c/`. Outil : `tools/dc/enemy184c.py`. Test : `tests/test_enemy184c.py`._

## 1. En bref

- Réécriture C++ d'après le comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans le dépôt.
- **Mesuré** : 46/46 cas sous qemu-sh4, avec les replis DC (sans table GC). Liaison seule : OK.

## 2. Intégration

Inclure `ext/enemy184c/core.json` et le `gc_data184c.cpp` généré (il remplace `gc_none.cpp`).

| Table | Ligne à ajouter |
|---|---|
| création | `{ 0xE0, (unsigned long)ext184c_epsilon_create, 250000.0f, 4 }` |
| ressources | `{ (unsigned long)ext184c_epsilon_load_assets, (unsigned long)ext184c_epsilon_release_assets }` |

- **Quatre enfants** : identifiants du corps + 1 à + 4. La fiche dit 0 : le nombre doit venir de la table.
- Fichier disque : `/PSO/ZONE184C_EPSILON.BML`, 61 696 octets, fait de `bm_ene_epsilon.bml` (`gsl_jungle07.gsl`).
- Taille (mesurée) : code et données 21 824 octets avec les tables GC, 20 064 sans ; bss 1 024.
- Modèles (mesuré sur le BML) : tas 41 512 octets, VRAM 41 024. Objets : 0x498 (corps) et 0x444 + 0xE4 (garde).
- Sons : dix, à ajouter à la banque de zone dans l'ordre de `se_ids()`, jeu GC 20. `SE_BASE` (`enemy184c.h`) vaut
  0x3001F. RAM son mesurée : 77 276 octets à la hauteur 0x7000, 153 888 à 0x7800.
- Si le BML manque ou est incomplet, la création rend 0 (essayé, cas 1 et 2).

## 3. Comportement

| Phase du corps | Rôle |
|---:|---|
| 0 | caché, au point de départ ; attend un joueur à 400 |
| 1 | apparition en fondu |
| 2 | fermé, invulnérable ; suit sa cible et tire le rayon, 20 secondes |
| 3 | s'ouvre ; les quatre gardes s'écartent |
| 4 | ouvert, vulnérable, 20 secondes ; gardes en orbite, boucliers tirés au sort |
| 5 | rappelle les gardes et se ferme |
| 6 | anneau ; prend la couleur suivante |
| 7 | plus personne à 400 : s'efface et revient au départ |
| 8 | recul : rougeoie, puis phase 4 |
| 9 | mort : explose, attend la fin des gardes |

- **Couleur** : rouge, bleu, jaune, violet, dans cet ordre ; la première est tirée au sort. Ouvert, il ignore la
  technique (feu, glace, foudre, ténèbres) et un spécial d'arme de sa couleur. Les boucliers frappent avec cet élément.
- **Rayon** : un point rampe du corps vers le joueur (210 images en Normal), attend 50 images, puis explose sur 40 de rayon.
- **Gardes** : invulnérables, orbite de rayon 50. Un joueur qui en bloque un arrête toute l'orbite. Phases : 0 rangé,
  1 écartement, 2 orbite, 3 retour, 4 mort, 5 fin. Ils explosent avec le corps.
- **Placement** : `param1` + 0,5 vitesse ; `param2` + 512 rotation ; `param3` + 20 secondes de rayon ; `param4` + 20
  secondes d'ouverture (au moins 5). Tous nuls dans les quêtes de la Tour.

## 4. Écarts au GC

- Texture de particule 785981 (fumée de l'anneau) absente du DC : remplacée par la planche de fumée 700151.
- Rareté : indices GC 0x54 et 0x57 hors de la table DC. Le corps prend celui de la Canadine (0x1C).
- Phase 7 : si la cible revient avant l'effacement, retour à la phase 2. Le GC resterait bloqué.
- Pinces lues une fois au chargement (la motion ne fait que monter et descendre) ; gardes posés au sol du corps.
- Un garde absent ne bloque pas le corps. Le GC lit alors un pointeur nul.
- Un garde prend la couleur de son propre corps ; sur GC, celle du dernier corps dessiné.
- Un garde rangé ne bourdonne pas. Un seul fondu de caméra par objet, au lieu de quatre.
- Un coup porté sans attaquant affiche MISS.

## 5. Supposé, à voir en jeu

- Aspect : rayon, anneau, boucliers, fumée de remplacement, teinte des matières.
- Entretien des sons répétés à chaque image ; place en RAM son ; numéro de base.
- Nombre d'entités avec plusieurs Epsilons (5 chacun) ; poids des ombres et des quatre gardes.
- En ligne : rien n'est synchronisé de plus que par le parent ; non étudié.
