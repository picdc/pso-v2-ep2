# 642 — Session Flycast pour montrer « SELECT EPISODE » après ONLINE MODE (phase 496)

Suite de [641](641-connexion-image-commune.md) §2. L'utilisateur lance lui-même le jeu et refait les gestes de sa console.

## 1. Le dossier

`tools/flycast_test/preparer.sh` remplit un dossier hors du dépôt : disque i7, console d'essai à l'identité inventée (`tests/jeu/identite.py`), newserv de la
branche `release`, réglages, notice. 1,2 Go, lisible par le groupe seulement. Le script refuse toute console qui n'est pas une `base-essai*`.

`lancer.sh` :

- met newserv et Flycast dans un même espace réseau vide (`unshare`). Le port DNS 53 marche sans droits, rien n'écoute sur la machine, rien ne sort ;
- garde réglages, carte mémoire et comptes dans `~/pso-flycast-test` ; `--neuf` les remet à zéro ;
- écrit un journal (`journal.lua`) : écran, curseur, séquence de retour, état du réseau et boutons, avec l'heure. Il est copié dans `retours/` à la fin.

Flycast 2.7 installé, pas la version stricte : elle est environ 12 fois plus lente.

## 2. La manette

Pas de fichier de correspondance. Flycast tire la sienne de la base SDL, et elle est celle demandée : Croix A, Rond B, Carré X, Triangle Y, Options Start,
L2/R2 en gâchettes. Un fichier contient des numéros bruts : Carré et Triangle changent de numéro selon le pilote (evdev ou hidraw). Il pourrait donc
casser ce qui marche. `SDL_JOYSTICK_HIDAPI=0` impose evdev, le cas vérifié.

La manette doit être branchée avant : dans un espace réseau à part, son arrivée n'est sans doute pas signalée (supposé). Linux ne la donne qu'au compte
dont la session graphique est active.

## 3. Contrôles

- `lancer.sh` tel quel sur Xvfb, au clavier : titre, ONLINE MODE, YES, FAI, règles, numérotation, salon. Pas d'écran d'épisode.
- DualSense vue par Flycast sur le port A. **Aucun bouton essayé.**
- Pas essayé : le lancement depuis un autre compte, le son, une vraie fenêtre du bureau.

Piège vu pendant l'essai : à « Connect to the network now? », le curseur est sur NO. Valider trop tôt ramène au choix du mode.

## 4. Essai par l'utilisateur (2026-12-31, image i7)

Parcours bon : pas de SELECT EPISODE après ONLINE MODE. ONLINE MODE (écran 4, curseur 0) mène à l'avis des frais (écran 7), puis à la numérotation et au salon
(étage 15). L'écran 24 n'y est qu'avant le titre, valeur de départ.

La cause du problème vu sur la console (i6) reste inconnue. À revérifier sur la vraie console avec i8.
