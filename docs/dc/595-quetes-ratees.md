# 595 — Les trois quêtes ratées au banc 453 (phase 455)

_2026-12-27. Lot 4 du doc [590](590-quetes-gc-en-ligne-etude.md), suite du doc [593](593-banc-quetes-servies.md). Banc : `quete453.py`
étendu, `drapeau455.py`. Comparaison : vrai jeu GameCube dans Dolphin (doc 581 §6). **Aucun changement du jeu, des outils de traduction
ni du serveur** : les trois échecs venaient du banc._

## 1. Résultat

**Les trois passent maintenant le banc à un joueur.** Aucune faute de nos outils ni du serveur. Aucun défaut de la quête GC d'origine.

| Quête | Cause de l'échec | Vu au GC | Changement du banc | Résultat |
|---|---|---|---|---|
| q222 | fiche d'essai sans le drapeau 0x52 (Gal Gryphon vaincu) | le script GC fait le même contrôle (`gget 0x0052`) | drapeau posé par la fonction du jeu | 6 étages, +10 000 mésètas, drapeau 0x111 |
| q216 | pas de fin au guichet ; écran noir = caméra après téléportation | même écran noir, même guichet muet | fin « sans objet » au guichet | réussie |
| q239 | étages 5 à 8 = une scène ; le banc la quittait avant sa fin | même renvoi à l'étage 16, mêmes comptes à l'arrivée | étage de scène ; fin « sans objet » | réussie |

Mémoire (doc 542) : q222 creux 257 504, bloc 204 768 ; q216 438 272 ; q239 495 584. 0 refus. 0 erreur au journal du serveur.

## 2. q222 « Seat of the Heart »

- Le script lit le drapeau 0x52 de la difficulté courante au départ. À 0, la quête refuse et se ferme. Le GC a le même test (désassemblage
  de q222 GC). 0x52 = Gal Gryphon vaincu (doc 315), posé chez nous par `gryphon.cpp` (phase 168) avec `quest_flag_set_or_send` (8C177B24).
- Banc : `--avant drapeau52` appelle cette même fonction, dans la partie, avant le menu (talon d'`appel_local`, rien sur le disque). En
  ligne, elle envoie aussi le drapeau : le serveur note « Setting quest flag Hard:0052 ».
- Le combat lui-même n'a pas été retenu : seul, le banc de `gryphon367.py` ne touche pas le boss (PV toujours 9 500 en deux essais ; il
  vole le plus souvent hors de portée ; cause exacte non cherchée). Le drapeau suit donc le même chemin que la mort du boss, sans le combat.
- Résultat : six étages (2, 4, 5, 14, 16, 17), fin au guichet : +10 000 mésètas et drapeau 0x111.

## 3. q216 « Singing by the beach »

- **Écran noir** : il vient de la téléportation du banc devant le premier guichet (-13, 0, 209), qui met la caméra dans un mur. Au GC, la
  même téléportation donne le même écran noir (le dialogue du guichet s'affiche par-dessus : « Thank you for visiting the Hunter's Guild. »).
- **Pas de fin au guichet**, au GC comme chez nous : `set_qt_success` vise un bloc qui pose seulement r128 = 4 ; le PNJ du guichet de la
  quête saute à un `ret` quand le registre 255 vaut 1. Au GC, `$qsync r255 1` puis le guichet : rien. La vraie fin est un questionnaire
  après l'événement des couples (« We will finish the quest so that we can collect the questionnaires »), puis retour au salon.
- Banc : q216 est dans `SANS_FIN` : la fin y est « sans objet ». Le banc vérifie seulement que le guichet ne donne rien.

## 4. q239 « Beach Laughter »

- Les étages 5 à 8 désignent la même carte (Montagne) et ont le même gestionnaire : une scène de caméra (Rappys et PNJ par vagues), puis
  `go_floor` vers l'étage 16. Au GC (Dolphin, `$warpme 5`) : arrivée avec 14 objets et 1 ennemi, puis 2, 19, 30 ennemis aux délais du `.evt`
  (960, 1260, 1710 images), et départ d'office vers 16 à la fin de la scène. Chez nous, mêmes vagues (doc 433 §6.1) et même départ.
- **« Un objet, un ennemi »** : relevé à l'arrivée, avant les vagues. Le GC a aussi un seul ennemi à ce moment. Les `.evt` de l'étage 5
  sont identiques à l'octet entre GC et DC. (Les PNJ 0x33 restent invisibles chez nous : déjà noté au doc 433, phase 280.)
- **Retour au Labo** : le banc passait 5, 6, 7, 8 sans attendre ; chaque passage laisse une scène en attente, dont le `go_floor` renvoie à 16
  après le retour au Labo. Même chose au GC avec la même suite d'étages (renvois à 16 après `$warpme 0`). Avec une seule scène menée à son
  terme, le Labo reste stable, au GC comme chez nous.
- **Pas de fin au guichet** : `set_qt_success` vise un message de remerciement (PNJ 0xE2), sans mésètas ni drapeau ; le PNJ du guichet
  saute à un `ret` quand le registre 255 vaut 1. Même script au GC.
- Banc : `SCENES = {239: {5: 16}}` (étage 5 seul, A jusqu'à l'arrivée d'office à 16 : 81 appuis), étages 6 à 8 laissés ; fin « sans objet ».

## 5. Essais

- Flycast, newserv d'essai (phase 451, puis 454) : q222, q216, q239 réussies à un joueur.
- Dolphin (sous Xvfb, espace réseau vide, carte d'essai de la phase 376 au personnage inventé) contre le même newserv : q239 (scène, vagues,
  renvois), q216 (téléportation, guichet avec r255 = 1). Commandes du serveur : `$create`, `$quest`, `$warpme`, `$qsync`.
- Suite complète (`tests/run.py --slow -j 4`) : 1380 tests, 0 échec.
