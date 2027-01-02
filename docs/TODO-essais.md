# À tester par l'utilisateur (Flycast ou console)

Coche, et note ce que tu vois sous la ligne. Un plantage : note la zone, la difficulté et le dernier écran.
Déjà vu par l'agent dans Flycast (docs/dc/265), à confirmer sur console : démarrage, entrée de chaque zone, Ruines 3.

## 0. Avant tout

- [ ] **Réparer Flycast sur cette machine** (pour jouer toi-même ; l'agent contourne). `/usr/bin/flycast` (2.7-1)
      cherche `libcdio.so.19`, le système a la version 21 : `yay -S --rebuild flycast`.
- [ ] Garder une copie des VMU avant les essais.

Image pour la suite : `../scratch/p157/gdi/disc.gdi`
(connexion rapide + progression partagée). Si elle ne démarre pas, essayer
`../scratch/p149/base/disc.gdi`, qui n'a aucun patch : cela dira si le problème vient
du GDI ou des patchs.

## 1. Démarrage

- [ ] L'image démarre, l'écran titre s'affiche, la musique joue.
- [ ] Hors ligne : charger un personnage, aller en Forêt 1, revenir en ville, sauvegarder, recharger.

## 2. Ruines 3 en Ultimate  ← le rappel demandé

Pourquoi : mes anciens GDI effaçaient la liste des cartes de cette zone. C'est la seule où toutes les variantes
étaient touchées, donc une seule visite suffit.

- [ ] **Entrer dans Ruines 3 en Ultimate** : la carte se charge, avec décor et ennemis.
      _Agent, Flycast, 2026-12-19 : les 3 variantes se chargent avec le bon décor. Combats non essayés._
- [ ] En passant, si possible : Grottes 1, Grottes 3, Mines 1, Mines 2 en Ultimate. Seule la variante 5 était
      touchée : une visite réussie ne prouve pas tout.

## 3. Connexion rapide (phase 157)

- [ ] Choisir le multijoueur : la connexion part tout de suite, sans les quatre écrans.
      _Agent, Flycast + newserv local, 2026-12-19 : oui._
- [ ] Annuler pendant la connexion : le jeu revient au menu et on peut recommencer.
      _Agent, Flycast, 2026-12-19 : oui, avec B ; retour à l'écran titre, puis reconnexion normale._
- [ ] Sans fournisseur d'accès réglé (VMU ou flash vierge) : l'écran normal s'affiche.
      _Agent, Flycast, 2026-12-19 : oui, et OFFLINE MODE marche ensuite. Avec la connexion 2 seule aussi._

## 4. Progression partagée (phases 155 et 156)

- [ ] En ligne, vaincre le Dragon, revenir sur Pioneer 2, quitter proprement.
- [ ] Hors ligne, même personnage et même difficulté : les **Grottes** sont ouvertes sans parler au Principal.
      _Agent, Flycast + newserv local, 2026-12-19 : oui, en Hard ; sans patch, elles restent fermées._
- [ ] Idem De Rol Le → Mines, Vol Opt → Ruines.
      _Agent, Flycast + newserv local, 2026-12-19 : oui, en Hard (boss mis à 0 PV par l'essai)._
- [ ] Dark Falz en Normal, en ligne → la difficulté Hard apparaît hors ligne.
- [ ] Atteindre les Mines en ligne, puis parler au Principal hors ligne : son texte correspond (défaut corrigé, 0x28).
- [ ] Rejoindre la partie d'un joueur plus avancé : rien ne s'ajoute à ta fiche hors ligne.
      _Agent, deux Flycast + newserv local, 2026-12-19 : oui. Un boss ne compte que si tu es présent à sa mort._
- [ ] Hors ligne pur : Dragon → Principal → Grottes, comme avant.

## 5. Patch newserv

- [ ] Recopier `patches/newserv/ProgressionOnlineToOffline.s` sur le serveur (il a changé le 2026-12-19).
- [ ] Avec un disque **sans** patch : `$patch ProgressionOnlineToOffline` affiche 1, puis refaire un essai du §4.
      _Agent, 2026-12-19 : Dragon → Grottes fonctionne, patch envoyé d'office (`AutoPatches`)._

## PNJ équipiers (phase 170)

Image : `../scratch/p170/gdi/disc.gdi` (connexion rapide et progression comprises).
Partie seul, puis `$npc 10`. Pour un disque sans patch : `patches/newserv/NpcCompanions.s` sur le serveur.

- [ ] Mourir près d'un PNJ : il vient et te relève, sans retour en ville.
      _Agent, Flycast + newserv local, 2026-12-20 : oui, sans monstre autour._
- [ ] Idem **en plein combat**, et dans une salle de boss.
- [ ] PNJ empoisonné et blessé : il prend un mate. _Agent, 2026-12-20 : oui._
- [ ] Retour en ville : son sac est plein de nouveau. _Agent, 2026-12-20 : oui._
- [ ] Laisser un PNJ tuer seul un ennemi : tu reçois l'expérience.
- [ ] Ranimer un PNJ avec un atomiseur ou Reverser : le curseur le vise, la lueur est là.
- [ ] Dans une quête hors ligne avec PNJ : mourir. Le PNJ a-t-il le temps ? _Sans doute non._
      _Agent, Flycast, phase 317 : non, retour en ville après 160 images._

### Dans l'image commune (phase 317, doc 437)

Image : celle de `zone249.py`, par défaut. Les patchs y sont ; `--pnj off` les retire.
- [x] Agent, Flycast : Reverser et Moon Atomizer relèvent un PNJ mort (lueur, curseur, PV pleins).
- [x] Agent, Flycast : le PNJ relève le joueur, moitié des PV (règle 29), en Normal et en Ultimate.
- [x] Agent, Flycast : réserve refaite au retour à Pioneer 2 ; arme gardée à la mort.
- [ ] Laisser un PNJ achever seul un ennemi : tu reçois l'expérience.
- [ ] Mourir loin d'un PNJ qui te suit : il court jusqu'à toi.
- [ ] Moitié des PV au relevé par le PNJ : dire si c'est trop dur (sinon `--regle-off 29`).
- [ ] Console : les quatre points ci-dessus.

## 6. Saisie en japonais (facultatif)

Nos patchs occupent une partie de l'index du dictionnaire japonais (docs/dc/262 §5). Aucun effet trouvé hors du jeu.

- [ ] Jeu en japonais : écrire quelques mots au clavier logiciel et convertir en kanji, sans plantage.

## 7. Mécanisme d'extension

- [ ] `../scratch/p149/demo/disc.gdi` : texte ajouté au titre, expérience ×10.

## Zones de l'Épisode II (phases 163 à 184)

Image : `../scratch/p184/gdi/disc.gdi` (elle remplace celles des phases 152 à 182 ;
celles d'avant la 168 ont perdu des cartes du mode versus : `docs/dc/281-arene-gryphon.md` §3).
Guilde, quêtes « Ep.II foes of zone 0x12 », « Ep.II eastern jungle », « Ep.II VR Temple », « Ep.II VR
Spaceship » et « Ep.II Control Tower », puis le téléporteur près de la porte du télépipe.

- [ ] Interface GC (phase 171) : plaques, palette et radar lisibles sur un vrai téléviseur, coins d'écran compris.
- [ ] Arène du Gal Gryphon (phase 172) : fluidité avec l'herbe, les dalles et les piliers ; sons du vent et de la chute.
- [ ] Barba Ray (phase 173, garde, « Barba Ray ») : sons, musique, fluidité pendant le rayon et avec neuf écrevisses,
  difficulté des dégâts, Ultimate (confusion, paralysie), objet lâché. Dans Flycast : démo, combat, bris de la coque et
  des articulations, mort par de vrais coups, quai et téléporteur sont bons.
- [ ] Gol Dragon (phase 174, garde, « Gol Dragon ») : sons, musiques, fluidité avec les copies et les colonnes, difficulté
  des dégâts, Ultimate, objet lâché. Dans Flycast : démo, combat, palier, copies, mort et téléporteur sont bons.
- [ ] Temple (phase 175, quête « Ep.II VR Temple ») : un parcours complet à pied, Alpha puis Beta puis Barba Ray ; sons des
  monstres et de la porte, musique, fluidité. Dans Flycast : cartes, monstres, porte, téléporteurs et Ultimate sont bons.
- [ ] Vaisseau (phase 182, quête « Ep.II VR Spaceship ») : un parcours complet à pied jusqu'au Gol Dragon ; sons des monstres
  (quatorze ont été allégés, dire s'ils sont sourds), porte, musique, brouillard empoisonné, fluidité. Dans Flycast : cartes,
  monstres, portes, téléporteurs, boss et Ultimate sont bons.
- [ ] Tour (phase 184, quête « Ep.II Control Tower ») : East puis West à pied, jusqu'à la sortie ; sons des cinq nouveaux monstres,
  musique, fluidité (huit espèces à la fois), obscurité des niveaux 3 et 5 de la West. Dans Flycast : East entière et Ultimate
  sont bons ; la fin de la West n'a pas été jouée.
- [ ] Épisode 2 en jeu libre (phase 190, doc 310) : hors ligne, « Episode 2 », téléporteur principal, une zone à pied jusqu'à son
  boss, retour en ville ; puis une quête Ep1 et une quête Ep2 depuis l'épisode 2 ; puis Episode 1 : tout comme avant.
  Image : `../scratch/p191/gdi/disc.gdi`. Garder une copie de la VMU. Musique : jamais écoutée.
- [ ] Boss chargés à la demande (phase 192, doc 312) : en Episode 2, chaque boss (Gryphon, Barba Ray, Gol Dragon) apparaît, se bat,
  meurt ; sortie, ville ; une arène puis une autre. Pas d'attente anormale à l'entrée de l'arène.
  Image : `../scratch/p192/gdi/disc.gdi`. _Agent, Flycast : tout bon (base 191 sans les objets 186–187)._
- [ ] Olga Flow (phase 193, doc 313) : Episode 2, Côte, téléporteur de fin -> arène ; les deux formes, les cinq démos, le passage
  dans la salle 2, la sortie vers la ville. Écouter les sons et les trois musiques. Regarder le tas en Ultimate et à plusieurs.
  Image : `../scratch/p193/gdi/disc.gdi`. _Agent, Flycast : combat complet sans plantage (PV
  des formes mis à 0 à la main) ; carré noir autour du joueur pendant la forme 2._
- [ ] La Montagne tourne sur console : pas de ralentissement gênant, pas de polygones manquants.
- [ ] Les sons : bris de caisse, piège qui se ferme, alarme et ronronnement des barrières, bouton, nid.
      _Jamais écoutés par l'agent._
- [ ] Casser une caisse ordinaire (orange) : débris et objet.
- [ ] La porte s'ouvre après la première vague de sa salle.
- [ ] Le guide en ville, près du téléporteur : choisir un parcours, « Any route », « Stay here ».
- [ ] Finir un parcours : sortie, retour en ville, 1000 Meseta.
- [ ] Les rochers barrent le passage, puis éclatent après la vague. Son du bris : _jamais écouté par l'agent._
- [ ] Pas de ralentissement là où il y a beaucoup d'herbe.
- [ ] Jungle Nord et Centre de contrôle : fluides, sans polygones manquants. Finir un parcours de chaque.
- [ ] Centre de contrôle : les personnages sont très sombres. Dire si c'est gênant.
- [ ] Jungle Est et Côte : fluides, sans polygones manquants. Finir un parcours de chaque.
- [ ] Combattre un Mericarol et un Gi Gue. Sons : _jamais écoutés par l'agent._
- [ ] Gal Gryphon : combat complet, démos, fluidité, sortie. Sons et musique : _jamais écoutés par l'agent._
- [ ] Radar : le plan se dévoile en avançant, dans chaque zone.
- [ ] Centre de contrôle : la grande porte s'ouvre à l'approche (environ 8 s). Son : _jamais écouté par l'agent._
- [ ] Jungle Est et Côte : la plaque, la palette et le sabre ne disparaissent jamais. Aucun décor ne saute au bord de l'écran.
- [ ] Mode versus : les cartes Temple et Vaisseau se lancent.

## Temps par image, sur la vraie console (phase 180)

Image : `../scratch/p180/gdi/disc.gdi` (connexion rapide, progression et PNJ compris).
Quatre lignes de chiffres sous les barres de vie. Explications : `docs/dc/300-chrono.md` §1.

- [ ] En ville, avec 3 PNJ : noter les lignes `CPU` et `GPU`.
- [ ] **Là où le jeu ralentit** : prendre une photo de l'écran pendant le ralentissement (ligne du haut rouge).
- [ ] Sinon, juste après, sans changer de zone : noter la ligne `WORST`. Noter aussi la zone et la difficulté.
- [ ] Si possible, la même salle sans PNJ.

## Test des murs plus rapide, sur la vraie console (phase 180, lot 4)

Image : `../scratch/p180/gdi-murs/disc.gdi` (comme la précédente, plus l'optimisation).

- [ ] Même salle qu'avec l'image précédente, avec 3 PNJ et beaucoup de monstres : photo des temps (CPU, GPU, WORST).
- [ ] Les PNJ contournent les murs, les tirs s'arrêtent aux murs, la caméra ne passe pas au travers.
- [ ] Hors ligne, dans le vaisseau : la porte du salon reste infranchissable.

## Disque « V2.5 », en ligne (phase 181)

Image : `../scratch/p181/gdi-v25/disc.gdi`. Serveur : newserv compilé depuis la branche
`feature/dc-v25`. **Un autre serveur peut refuser ce disque.**

- [ ] Connexion, création d'une équipe, retour au salon.
- [ ] Avec un ami au disque d'origine : chacun ne voit pas l'équipe de l'autre.

## DARK BRIDGE sur console (phase 146)

Image : `../scratch/p146/PSOV2_EP_weapon146_mst0.cdi` (sans exigence de MST). Garder une copie de la VMU.

- [ ] Hors ligne, avec une force : l'acheter à la boutique d'armes (96 000 mésètes), l'équiper, frapper en Forêt 1.
      _Agent, Flycast, 2026-12-20 : tout marche (image normale, MST 900)._
- [ ] Regarder sa couleur : orange vif dans Flycast. Pareil sur console ? Et sur GameCube ?

## Jeu libre après une quête Ep2 (défaut probable, lu dans le code)

Image : une image avec les zones Ep2 (phase 166 ou plus récente). Détail : `docs/18-choix-episode.md`, lot 5.

- [ ] Hors ligne : lancer une quête Ep2, la quitter à la Guilde, puis prendre le téléporteur vers **Grottes 1**, sans éteindre.
      Arrive-t-on bien dans les Grottes ? Le code laisse penser que non.

## Objets du Temple sur console (phase 176)

Image : `../scratch/p212/gdi197/disc.gdi/disc.gdi` (choix de l'épisode compris, plus les objets). Garder une copie de la VMU.

- [ ] Acheter et équiper une FLOWEN'S SWORD, une DB's SWORD, YASHA ou KAMUI ; frapper en Forêt 1. Trois armes neuves par arrivage.
- [ ] Acheter un BARRIER à la boutique d'armures ; bloquer un coup : son et étincelle.
      _Agent, Flycast, 2026-12-20 : achat, équipement, coups, sauvegarde et rechargement bons ; blocage non vu._
- [ ] Unités Cure/… (phase 177) : en porter une, se faire infliger son état. Les cinq autres que Cure/Poison n'ont pas été vues en jeu.
      _Agent, Flycast, 2026-12-20 : Cure/Poison empêche l'empoisonnement ; Cure/Paralysis non, comme voulu._
- [ ] YAMATO, ASUKA (chasseur), RED SCORPIO (ranger), MAHU (force, MST 480) (phase 178) : regarder l'arme, frapper en Forêt 1.
- [ ] Combinaisons (phase 179) : acheter Moola ou Parts of EGG BLASTER à la boutique d'outils, équiper une pièce compatible
      (doc 295 §1), « Use ».
      _Agent, Flycast, 2026-12-20 : les trois résultats obtenus, gardés après redémarrage._
- [ ] Amplificateurs (phase 183) : RECOVERY, BLUE ou YELLOW BARRIER équipé, « Use » de l'amplificateur qui va avec (doc 297 §1).
      À deux joueurs : Resta doit soigner un allié deux fois plus loin avec RESTA MERGE.
      _Agent, Flycast, 2026-12-20 : les trois boucliers obtenus, portée × 2 et dégâts × 1,3 mesurés ; pas essayé à deux._
- [ ] AddSlot, Easter Egg, Jack-O'-Lantern (phase 185, doc 299) : « Use » depuis Items ; grisé à quatre emplacements ou sac plein.
      À deux joueurs : l'autre doit voir les mêmes objets (échange après ouverture d'un cadeau).
      _Agent, Flycast, 2026-12-20 : tout obtenu, gardé après redémarrage ; pas essayé à deux._
- [ ] Objets du Vaisseau (phase 186, doc 304) : GUILTY LIGHT, DB's SWORD, GREENILL et REDRIA CARD ; amplificateurs d'Anti, Shifta, Foie,
      Gibarta. À deux joueurs : Shifta et Anti doivent atteindre un allié deux fois plus loin avec leur MERGE.
      _Agent, Flycast, 2026-12-20 : tout obtenu et mesuré, gardé après redémarrage ; pas essayé à deux._
- [ ] Derniers amplificateurs et CARD (phase 187, doc 305) : BLUEFULL, PINKAL, YELLOWBOZE CARD, en main puis posées et reprises ; un des
      neuf MERGE. À deux joueurs : Deband deux fois plus loin avec DEBAND MERGE.
      _Agent, Flycast, 2026-12-20 : tout obtenu et mesuré, gardé après redémarrage ; pas essayé à deux._
- [ ] Armes Ep2 (phase 188, doc 306) : MUSASHI, SANGE, ZANBA, HITOGATA, PARTISAN of LIGHTNING, RIKA'S et NEI'S CLAW, ANGEL HARP ;
      Book of HITOGATA sur HITOGATA +9.
      _Agent, Flycast, 2026-12-20 : toutes en main et frappent ; DANCING HITOGATA obtenue, gardée après redémarrage._
- [ ] « Use » sur une arme (phase 189, doc 307) : SANGE sur YASHA équipée, niveau 100 ; HANDGUN:MILLA sur GULD +9 équipée.
      Aussi par la « Short list ».
      _Agent, Flycast, 2026-12-21 : SANGE & YASHA et GULD MILLA obtenues dans les deux sens, frappent, gardées après redémarrage._
- [ ] Forêt de l'épisode 1 (phase 200, doc 308) : trois FLOWEN'S SWORD, Iritista sur Slicer +20 (RAINBOW BATON), Syncesta sur
      LAVIS BLADE, Star Amplifier sur Wand +15 ; les huit morceaux de monstres dans l'inventaire.
      _Agent, Flycast, 2026-12-21 : tout obtenu, frappe, gardé après redémarrage ; vente à la boutique non vue._
- [ ] Armes de l'épisode 1 (phase 201, doc 309) : FLOWEN'S SWORD, cinq DB's SWORD, TALIS, GUARDIANNA, cinq CARD, PHOTON LAUNCHER,
      NUG2000-BAZOOKA, MORNING GLORY, DEMOLITION COMET, RUBY BULLET.
      _Agent, Flycast, 2026-12-21 : toutes en main et frappent ; gardées après redémarrage._
- [ ] Butin de l'épisode 2 (phase 202, doc 320) : en épisode 2, tuer des ennemis Ep2 (Gibbon, Merillia, Gee…) : ils lâchent.
      En épisode 1, la Forêt lâche comme avant.
      _Agent, Flycast, 2026-12-21 : Ep2 Montagne, 5 objets sur 30 ennemis, tables Ep2 chargées ; Ep1 Forêt, objets lâchés. Rares non vus._
- [ ] Anneaux de couleur (phase 203, doc 321) : BLUE, GREEN, YELLOW, PURPLE, WHITE, BLACK RING (01024F à 01027E) ; chacun montre
      au bras le modèle de l'anneau DC de même couleur.
      _Agent, Flycast, 2026-12-21 : sept anneaux équipés (TItemProShieldModel), modèles vus ; gardés après redémarrage._

## Pièges et boss en épisode 2 (phase 369, doc 567)

- [x] Agent, Flycast : dégâts du piège en ligne, refus chez un boss, vol d'expérience refusé sur un boss.
- [ ] Androïde, épisode 2 : entend-on le piège s'armer et exploser ?
- [ ] Chez un boss de l'épisode 2, à plusieurs : la caméra refuse-t-elle de suivre un autre joueur ?

## Olga Flow à deux en ligne (phase 368, doc 566)

- [x] Agent, Flycast et serveur local : entrée ensemble, arrivée dans chaque forme, chef qui sort, revient ou s'éteint, joueur tué puis revenu.
- [ ] **Pas d'image d'avant la phase 367b** pour Olga Flow : sa seconde forme n'y prend aucun dégât, même hors ligne.
- [ ] **Console**, à deux : le vaincre ; les deux écrans montrent-ils les mêmes attaques, l'âme de la salle 2 au même endroit, les mêmes rochers ?
- [ ] Arène d'Olga Flow : Telepipe et pièges refusés, comme dans les autres arènes (le mag peut y réagir au boss).

## Gal Gryphon à deux en ligne (phase 367, doc 565)

- [x] Agent, Flycast et serveur local : entrée ensemble, arrivée en plein combat, chef qui sort, revient ou s'éteint, joueur tué puis revenu.
- [ ] **Console**, à deux : le vaincre ; les deux écrans montrent-ils les mêmes attaques, et le vol est-il régulier ?

## Barba Ray à deux en ligne (phase 366, doc 564)

- [x] Agent, Flycast et serveur local : entrée ensemble, arrivée en plein combat, départ et extinction du chef, joueur tué, ranimé, revenu.
- [x] Agent, phase 366b : le chef sort et revient, les deux sortent et reviennent ; le boss n'est pas soigné.
- [ ] **Pas d'image des phases 365 ou 366** pour les boss à plusieurs : prendre celle de la phase 366b ou une plus récente.
- [ ] **Serveur** : refaire ses cartes de l'épisode 2 depuis la nouvelle image (`newserv_export.py --maps`), puis `--verifier`.
- [ ] **Console**, à deux : le vaincre ; les deux écrans montrent-ils les mêmes attaques et les mêmes écrevisses ?

## Gol Dragon à deux en ligne (phase 365, doc 563)

- [x] Agent, Flycast et serveur local : entrée ensemble, arrivée en plein combat, départ et extinction du chef, combat seul.
- [x] Agent, phase 366b : le chef sort et revient, les deux sortent et reviennent ; le boss n'est pas soigné.
- [ ] **Console**, à deux : le vaincre ; les deux écrans montrent-ils les mêmes attaques et la même copie ?
- [ ] **Console**, à deux en Ultimate, où il a deux copies.

## Telepipe en épisode 2 (phase 364, doc 562)

- [x] Agent, Flycast : retour par Telepipe, hors ligne et à deux en ligne.
- [ ] **Console**, épisode 2 : ouvrir un Telepipe avec l'objet, aller en ville, revenir. Puis avec la technique Ryuker.
  L'appareil de la ville doit nommer la zone de l'épisode 2.
- [ ] **Console**, à deux en ligne : revenir par le Telepipe de l'autre joueur.
- [x] Agent, Flycast : le Telepipe pris dans le sac, et Ryuker lancée par un personnage, hors ligne et à deux (phase 439, doc 571).
- [x] Agent, Flycast : quête de l'épisode 2, ouvrir un Telepipe et revenir au bon étage, hors ligne et à deux (phase 439).

## Labo, étage 0 de l'épisode 2 (phase 194)

- [ ] Episode 2 hors ligne : départ à l'entrée du Labo ; guilde, banque, boutiques, infirmerie, tekker ; téléporteur vers le bureau
  du Chef et retour ; téléporteur principal vers une zone ; retour par télépipe (devant les Luker) et après la mort.
- [ ] Episode 1 : la ville reste Pioneer 2 (entretien du Principal compris pour un nouveau personnage).
- [ ] Olga Flow lâche un objet à sa mort (correction de la phase 194).

- [ ] Outils de combinaison (phase 205, doc 323) : Photon Booster, Blue-black stone, Magic Water, Parasitic cell Type D ;
      BURNING VISIT, BLACK KING BAR, SNOW QUEEN, IRON FAUST, POWER MASER.
      _Agent, Flycast, 2026-12-21 : les dix combinaisons faites (HUmar, RAmar, RAcast, FOnewearl) ; gardées après redémarrage._

## Progression de l'épisode 2 (phase 195)

- [ ] Nouveau personnage, Episode 2 : seul Temple Alpha ; après Barba Ray, Vaisseau Alpha ; après Gol Dragon, Centre et zones à pied.
- [ ] Drapeaux conservés après sauvegarde et nouvelle partie.
- [ ] Fin de la Côte : Centre de contrôle avant Gal Gryphon, arène d'Olga après.


- [ ] Objets de collection (phase 206, doc 324) : Photon Drop/Sphere/Crystal, badges, DISK, Hunters Report (030E42 à 030E5B) ;
      Photon Drop lâché en épisode 2.
      _Agent, Flycast, 2026-12-21 : noms et menus vus ; un Photon Drop lâché avec une table d'outils forcée. Piles non vues._
- [ ] Boucliers à modèle GC (phase 207, doc 325) : WEAPONS GOLD/SILVER/COPPER SHIELD, BLACK GEAR, WORKS GUARD, RAGOL RING
      (01027F à 010284) ; modèle au bras.
      _Agent, Flycast, 2026-12-21 : les six équipés, modèles vus, pose du GC ; gardés après redémarrage._

## Épisode 2 en ligne, seul avec des PNJ (phase 196)

Avec une image V2.5 (phase 181) et le newserv de la branche `feature/dc-v25`.

- [ ] Comptoir, « Create a TEAM », ligne « Ver.2 Episode 2 » : la partie s'ouvre au Labo ; `$npc` ; Temple Alpha.
- [ ] Combat avec les PNJ, un boss, mort et retour ; butin ramassé.
- [ ] Retour au salon, puis partie Ver.2 normale : épisode 1.


- [ ] Cellules de mag et Christmas Present (phase 208, doc 326) : « Use » avec un mag équipé ; ouvrir un Christmas Present.
      _Agent, Flycast, 2026-12-21 : ANGEL'S WING et MARK3 obtenus, stats gardées ; deux cadeaux ouverts. Autres consoles non vues._
- [ ] Mags du niveau 100 (phase 209, doc 327) : porter Deva … Nidra ; nourrir un mag de niveau 99 aux stats égales.
      _Agent, Flycast, 2026-12-21 : les neuf vus ; Varaha → Rati au niveau 100 (HUmar PURPLENUM). Autres classes non vues._
      Comportement d'origine : une stat de mag impaire perd 1 au chargement (8C1C924C `mag_stats_from_item_data` : le bit faible
      porte des drapeaux). Les fiches de personnage de test doivent donner des stats paires.
- [ ] FATSIA (phase 210, doc 328) : équiper (MST +20) ; Magic Water → PLANTAIN HUGE FAN ; la voir tomber (Gee U, Meriltas U).
      _Agent, Flycast, 2026-12-21 : MST 670 pour 650, TP max +30, combinaison faite. Butin non vu._

## Ressources d'ennemis par étage (phase 197)

- [ ] Jeu libre de l'épisode 2 : Jungle Est, Centre de contrôle, Montagne ; combattre un Sinow Berill.


- [ ] Parasitic gene "Flow" (phase 211, doc 329) : sur Rod +75 et plus, niveau 100, MST 900 → DARK BRIDGE.
      _Agent, Flycast, 2026-12-21 : grisé à MST 650, DARK BRIDGE à MST 900. Butin non vu._
- [ ] DARK FLOW et DARK METEOR (phase 212, doc 330) : Flow sur Sword … Calibur et Shot … Arms ; les voir tomber d'Olga Flow.
      _Agent, Flycast, 2026-12-21 : DARK FLOW (HUmar ATP 1000) et DARK METEOR (RAmar, ATA haute) obtenues. Butin non vu._

## Modèles partagés (phase 198)

- [ ] Centre de contrôle, arènes de Gal Gryphon et Gol Dragon : décor identique, combat normal.

## Fonds marins (phase 199)

- [ ] Jeu libre de l'épisode 2 après Gal Gryphon : téléporteur principal → Seabed Upper → Lower → Olga Flow ; combats contre
      Delbiter et Recobox ; portes à quatre lampes ouvertes par leurs interrupteurs.

## Dolmolm dans les Fonds marins (phase 230)

- [ ] Danse du Dolmolm (le joueur retenu sur place), recul, sons ; Dolmdarl plus fort.
- [ ] Delbiter dans l'eau : éclaboussures au lieu du galop. Gibbles : onde au sol sans plantage.

## Ennemis des Fonds marins (phases 213 à 215)

- [ ] Sinow Zoa / Zele et Deldepth au combat dans les Fonds marins (doc 333) : techniques, mines, furtivité, sons.
      _Agent, Flycast, 2026-12-21 : Zoa (haut, salle 60) et Deldepth (haut, salle 70) créés, ils bougent et blessent. Attaques à distance non vues._
- [x] L'Epsilon de la Tour apparaît toujours (0xE0 aiguillé par la variante, phase 215).
      _Agent, Flycast, 2026-12-21 : Epsilon et quatre gardes créés, Epsilon tué._
- [ ] ATA exigée par DARK METEOR (phase 212) : la Flow reste grisée à ATA de base 166 (193 avec le Shot) ; le jeu semble comparer sans l'arme remplacée. À vérifier.

## Morfos (phase 231)

- [ ] Tir dans le dos, mur dressé (coups de face arrêtés), toupie sous la moitié des PV, mort ; sons.

## Banc GC ↔ DC (phase 220)

- [ ] Écran d'état de Tali (RAcaseal niv. 1, Handgun) sur GC et sur DC : ATP et ATA affichés (le banc lit ATP 20 / 41,
      ATA 103 / 98 dans les champs de combat ; doc 342 §4).
- [ ] Un combat contre un Ul Gibbon en Montagne des deux côtés : mêmes dégâts reçus à peu près.
      _Agent, banc, 2026-12-22 (phase 261, doc 380) : en Ultimate, mêmes dégâts reçus et donnés des deux côtés._

## Banc d'équilibrage (phase 261, doc 380)

Image `--equilibrage gc` : `../scratch/p261/gdi-gc/disc.gdi/disc.gdi` ;
image `ep` : `../scratch/p261/gdi-ep/disc.gdi/disc.gdi`.
- [ ] Ultimate, Forêt 1, image gc, avec un personnage à toi : un Booma frappe à environ (1050 − DFP) / 5 ; image ep :
      (2750 − DFP) / 5. Le Booma tombe en bien moins de coups en gc.
- [ ] Ultimate, Forêt 1, hors ligne : compter les Booma de la première vague. Image actuelle (placements de l'Enhancement
      Pack) : deux fois plus de monstres que sur GC ou sur la Ver.2 d'origine. Dis si tu préfères les placements d'origine
      avec l'équilibrage GC (doc 380 §5).
- [ ] Ultimate, Montagne : un Ul Gibbon te lance Foie. Sur DC le banc lit 104 avec Tali (RAcaseal, Frame), sur GC 96.
      Si tu as les deux consoles, compare le chiffre affiché avec le même personnage (doc 380 §5).

## Quêtes du Labo (phase 216)

- [ ] 5-1 jouée jusqu'au bout : Temple Alpha, salle 0x29, terminal, « Test 1 Cleared! », drapeau 0x213 posé, progression revenue.
      _Agent, Flycast, 2026-12-21 : menu, départ, présentation du chef (0x4A), aide, garde des drapeaux au « quitter » et au
      rechargement vus. Fin non jouée : il faut marcher du Labo au Temple (le banc ne sait pas). « Skip conversation? » sans choix visibles._
- [ ] Quêtes 5-2 à 6-5 (phase 217, doc 335) : cartes _02 du Temple et du Vaisseau (5-3, 6-3), Barba Ray (5-5 ?), Gol Dragon (6-5).
      _Agent, Flycast, 2026-12-21 : menu en chaîne et question Yes / No de la 5-1 vus. Quêtes non jouées._
- [ ] Quêtes 7-1 à 8-3 (phases 218 et 219, docs 336 et 337) : clés de la jungle (7-x), Gal Gryphon (7-5), récompenses converties
      (MUSASHI, YAMATO, PHOTON LAUNCHER, GUILTY LIGHT, MAHU), fin de la 8-3 (elle reste ouverte au Labo après `p_return_guild`).
      _Agent, Flycast, 2026-12-21 : 8-2 prise ; tas des étages 11 et 12 relevé (185 et 273 Ko au plus bas), vagues en partie._
- [ ] 7-1 « From the Past » : elle plantait au départ dans les images d'avant le 2026-12-22 (section vide, corrigé). À jouer en entier.
      _Agent, Flycast, 2026-12-22 : prise au comptoir, Labo, étages 5, 6 et 7 chargés (sans y marcher). Fin non jouée._
      _Agent, Flycast, 2026-12-22, jouée jusqu'à la fin avec des raccourcis : conversation passée (« Yes »), étages forcés,
      drapeau 70 du terminal de l'étage 7 posé en mémoire. Vus ensuite : « Security Lock Disabled! », le chef (« You're back
      safely. »), le guichet (« completed the job », 500 Meseta), drapeau 0x227 posé, retour au Labo. Restent : le trajet à
      pied, le terminal lui-même, la conversation complète, l'argent versé (compte déjà au plafond, 999 999)._

## Règles GC (phases 250 et suite, doc 370)

Chaque règle a un octet en `8C2B7D40 + N` : 1 = règle GC (défaut), 0 = Ver.2. Pour comparer sans reconstruire :
Flycast, triches, écrire 0 à cette adresse (8 bits), puis refaire l'essai. Ou reconstruire avec `--regle-off N`.

- [x] Phase 250 (bloc seul, aucune règle) : l'image démarre et se joue comme celle de la 219.
      _Vu dans Flycast, phase 310 (doc 430) : l'image commune (zone249, avec le bloc) a servi à toute la campagne :
      menus, Forêt 1, Labo, Temple, Vaisseau, quêtes, morts, sans plantage._
- [x] Bloc des règles GC (phase 250, 8C2B7D40..5F) : les 32 octets valent 01 après une quête (mort et retour en ville : vus).
      _Agent, Flycast, 2026-12-21 : 01 partout au Labo, après un changement d'étage et après un combat (6 ennemis tués)._
      _Vu dans Flycast, phase 310 (doc 430) : 01 sur les 32 octets après la quête 5-4 finie au guichet (drapeau 0x219
      posé)._

- [x] Règle 0 (phase 236, doc 356) : Shifta 30 lancé, puis Shifta 1 : l'effet et sa durée restent ceux du 30 (octet 0 à 0 : le 1 remplace).
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de TTecSifta_create_cast et TTecDeband_create_cast : le 30
      reste (mult 0,477, durée qui continue) ; octet 0 : le 1 remplace (0,1, 1124 images)._
- [x] Règle 1 (phase 237, doc 356) : Newman debout sans bouger, +1 PT par période ; androïde, +1 PV ; rien au salon.
      _Vu dans Flycast, phase 310 (doc 430), debout en Forêt 1 : FOnewm +15 PT en 166 trames (période 11), HUcast +28 PV
      (période 6), période selon le niveau ; octet 0 : rien. Pas vu : le salon (en ligne)._
      _Vu dans Flycast, phase 312 (doc 432), au salon du newserv local : HUcast à 10 PV, 200 images, rien (octet 1 et 0) ;
      témoin en partie : 10 → 27._
- [x] Règle 2 (phase 238, doc 356) : RAcast en Normal, pièges rechargés au Labo selon le niveau (100/7+2, 100/9+2, 100/11+2 au niveau 100).
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de player_refill_traps : RAcast niv. 100, Normal : 16, 13,
      11 ; octet 0 : 0. Ultimate, octet 0 : 15. Pas vu : la recharge par l'infirmerie._
      _Vu dans Flycast, phase 312 (doc 432), par le vrai retour après la mort (« Are you OK? ») : Normal 16, 13, 11 ;
      octet 0 : 0 ; Ultimate, octet 0 : 15. Le soin de l'infirmière ne recharge pas les pièges : c'est la réanimation._
- [x] Règle 3 (phase 239, doc 356) : Anti niveau 2 soigne l'équipier empoisonné à portée (octet 3 à 0 : le lanceur seul).
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de TTecAnti_create, un monstre empoisonné servant
      d'équipier : Anti 2 soigne les deux ; octet 0 : lanceur seul (les deux à partir de 3). Pas vu : un vrai équipier._
      _Phase 312 (doc 432), Flycast, vrai équipier PNJ en ligne : ÉCART. Anti 2 lancé par la palette ne soigne que le
      lanceur : la liste de cibles du lancer est vide au niveau 2 (player_collect_technique_targets 8C0AF604). Domaine Lieux._
      _Corrigé et vu en phase 304 (doc 424) : Anti 2 lancé par la palette soigne le PNJ à 12 et à 40 ; octet 0 : lanceur seul._
- [ ] Règle 4 (phase 240, doc 356) : Rabarta niveau 16 et plus hors bataille, dégâts de la formule haute ; niveau 15 inchangé.
      _Phase 310 (doc 430), Flycast, appel direct de TTecRaBarta_create : formule haute prise dès 16 ; niveau 15
      inchangé (960). Mais 16 → 695 et 30 → 905, moins que le 15 : données du DC (8C310708, 470 + 15 × niveau). Valeurs
      du GC (804CC914) à relire avant de conclure._
- [x] Règle 16 (phase 251, doc 371) : rares en quête hors ligne. Hors ligne, lancer une quête de Forêt, casser des
      caisses et tuer des Rappy jusqu'à un objet rare (nom en jaune). Le même essai en ligne : aucun rare en quête.
      En défi : aucun rare. Pour comparer : octet 8C2B7D50 à 0 → plus aucun rare en quête hors ligne.
      _Phase 310 (doc 430), Flycast : règle vue par appel direct (drapeau de quête écrit) : 8C21A284 rend 1 et la rare
      reste ; octet 0 : rare effacée. Pas vu : un vrai rare tombé en quête, le défi, le même essai en ligne._
      _Vu dans Flycast, phase 312 (doc 432) : « Magnitude of Metal », caisses cassées (table des rares forcée) : DB's SABER
      au sol ; octet 0 : aucune rare. Pas vu : par un monstre, le défi, en ligne._
- [ ] Règle 17 (phase 252, doc 372) : mesetas à la mort. Hors ligne, avec quelques mesetas, mourir en Forêt 1 : pas de
      tas de mesetas au sol, le compte ne baisse pas. En bataille (en ligne) : le tas tombe. Octet 8C2B7D51 à 0 → le
      tas retombe à chaque mort.
      _Agent, Flycast, 2026-12-21 : hors ligne, règle à 1 → arme seule ; octet à 0 → arme et `TItemMoney`. Bataille non vue._
      _Phase 310 (doc 430), Flycast : ÉCART. Pas de tas, mais le compte tombe à 0 (999 999 → 0) : player_mark_dead
      8C1EF6B8 remet les mésètes à 0 sans condition. Mésètes perdus au lieu d'être gardés._
- [x] Règles 18 et 19 (phase 253, doc 373) : tekker. Faire juger plusieurs armes non identifiées (« SPECIAL WEAPON ») chez le tekker :
      un % peut dépasser 60 (jusqu'à 100). Une arme rare non identifiée garde son grind au jugement. Octets 8C2B7D52
      (plafond) et 8C2B7D53 (grind) à 0 → plafond 60, grind tiré au sort.
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de tekker_judge_weapon 8C19CFE4 : % jusqu'à 100 (octet 0 :
      60) ; rare au grind 5 gardée 60 fois sur 60 (octet 0 : 3 à 7). Reste : le geste au comptoir._
      _Vu dans Flycast, phase 312 (doc 432), au vrai comptoir : jusqu'à 63/100/100 (octet 0 : 60) ; « DB'S SABER +5 » 4
      fois sur 4. Une rare non identifiée s'appelle « SPECIAL WEAPON », pas « ???? »._
      _Agent, Flycast, 2026-12-22 : pages 2/3 (%) et 3/3 (texte) vues au comptoir. Saber 58/95/99 : écran 48/85/89, 53/90/94,
      58/95/99, égal à la mémoire ; octet 18 à 0 : 58/60/60 et 53/60/60. Au banc, gâchettes : touches `v` (R) et `f` (L)._
- [x] Règle 20 (phase 254, doc 374) : antidote. Sans être empoisonné, ouvrir l'inventaire : Antidote et Antiparalysis
      grisés, refusés. Empoisonné (Poison Lily, Forêt 2), l'Antidote marche ; paralysé, l'Antiparalysis marche.
      Octet 8C2B7D54 à 0 → ils s'emploient toujours (gaspillés).
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de 8C1C93B8 : Antidote permis seulement empoisonné,
      Antiparalysis seulement paralysé ; octet 0 : toujours permis. Reste : le grisé à l'écran (« Use »)._
      _Vu dans Flycast, phase 312 (doc 432), au vrai menu « Use » : grisés selon l'état ; octet 0 : permis partout._
- [ ] Règle 21 (phase 255, doc 375) : Scape Doll. En Ultimate hors quête, avec une Scape Doll, mourir sur le terrain :
      retour avec PV et PT pleins (au lieu de 1 PV). Octet 8C2B7D55 à 0 → 1 PV.
      _Phase 310 (doc 430), Flycast : ÉCART. Appel direct de 8C02AD64 : PV et PT pleins. Mais sur une vraie mort en
      Ultimate, retour avec 1 PV (PT pleins) : la réanimation qui suit (6x31 local, Player_revive → 8C02C998) remet 1
      PV._
Phases 288 à 291 : images `../scratch/p288/defaut/gdi/disc.gdi` (gc) et
`../scratch/p288/ep/gdi/disc.gdi`.
- [x] Règle 22 (phase 288, doc 400) : soins selon la difficulté. Difficulté en 8C480EC0 (mot, 0 à 3). En Ultimate, un
      Monomate rend 200 PV, un Dimate 500 (Ver.2 : 400), un Monofluid 150 PT, un Difluid 350. En Hard : 120, 300, 100,
      250 (Ver.2 : 80, 200, 75, 200 avec les fiches GC). Lire les PV avant et après l'usage. Octet 8C2B7D56 à 0 → Ver.2.
      _Vu dans Flycast, phase 310 (doc 430), par le vrai usage (8C029104) : Ultimate 200, 500, 150, 350 (octet 0 :
      Dimate 400) ; Hard 120, 300, 100, 250 (octet 0 : 80, 200, 75, 200)._
- [x] Règles 23 et 24 (phase 289, doc 401) : arme rare trouvée. Faire tomber une arme rare d'un groupe de 1 à 12 (DB's
      SWORD 01xx, FLOWEN'S SWORD 02xx, DARK BRIDGE 0B07…) : nom « SPECIAL WEAPON » (non identifiée, comme au GC, texte 382) ; chez le tekker, grind +0
      (règle 19). En RAM, l'objet tombé : data1[3] (grind) = 0, bit 0x80 de data1[4] mis. Octet 8C2B7D58 à 0 → une rare de groupe 1 à 12 tombe identifiée ; 8C2B7D57 à 0 → grind
      tiré au sort (+1 à +3 possibles), à voir après identification.
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de 8C219200 (50 armes, groupes 1 et 11) : grind 0 et bit
      0x80 posés ; octet 23 à 0 : grind 0 à 8 ; octet 24 à 0 : identifiées. Reste : un vrai drop._
- [x] Règle 25 (phase 290, doc 402) : vente des rares. Boutique d'armes, « vendre » : une arme ou un bouclier rare
      (étoiles >= 9) affiché à 10 mésètes, une arme non identifiée à 1. Les prix d'achat des armes rares de la boutique
      (DARK BRIDGE…, phase 176) inchangés. Octet 8C2B7D59 à 0 → formule complète (et 0 pour une non identifiée).
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de 8C164128 : rare 80 (vente 10), non identifiée 8 (vente
      1) ; octet 0 : 18 750 et 1. DARK BRIDGE garde 96 000 à l'achat. Reste : l'écran de la boutique._
      _Vu dans Flycast, phase 312 (doc 432), Arms Shop « Sell » : rares 10, non identifiées 1 (aussi SUMMIT MOON et AGNI
      portées) ; octet 0 : 2343, 0, 12000… Achat : prix plein._
- [x] Règle 26 (phase 291, doc 403) : invincibilité du mag. Mag dont un déclencheur donne l'invincibilité (voir sa
      fiche) : elle dure toujours 900 images (30 s : la formule compte 30 images par seconde). Au déclenchement, lire
      le mot +0x21C du mag et le minuteur du joueur (+0x5C8) : 900. Octet 8C2B7D5A à 0 → 1 200 à 4 380.
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de 8C07DD04 : 900 au mag et au joueur ; octet 0 : 1 200 et
      4 380._
- [x] Règle 27 (phase 291, doc 403) : « PV bas » du mag. Un mag à effet sur PV bas : il ne part que sur un coup qui
      fait perdre au moins 20 % des PV max et laisse moins de 10 % ; descendre lentement sous 9 % ne le déclenche plus.
      Table des PV suivis : 8 × (mag, PV), mots, en 8CFD43AC (image defaut ; ep : 8CFD338C), compteur juste après.
      Octet 8C2B7D5B à 0 → Ver.2 (PV max / PV > 10).
      _Vu dans Flycast, phase 310 (doc 430) : PV écrits en mémoire, contrôle du jeu à chaque image : descente lente
      jamais, coup de 1420 à 71 oui ; octet 0 : levé à 118 PV._
- Photons en pile de 99 (phase 292, doc 404) : non faits, rien à essayer.

## Équilibrage GC (phases 257 à 259, docs 377 à 379)

Image `--equilibrage gc` : `../scratch/p257/gc/gdi/disc.gdi`.
- [ ] Ultimate, Forêt 1 : mesetas des caisses plus faibles (60 à 150) ; rares moins fréquents qu'avec l'image `ep`.
      _Agent, Flycast, 2026-12-21 (image gc) : caisses de la Forêt 1 en Ultimate, mesetas 71 à 134 (plage GC) ; ATP de
      SILENCE CLAW 335–345 et ATA 50 dans l'ItemPMT en RAM. Pas vus : drop de monstre, rare, fiche d'arme à l'écran._
- [ ] Inventaire, une arme commune (ex. DRAGON SLAYER) : ATP 345–352, grind max 34 (disque : 270–300, 9).
- [ ] Une boutique : prix des disques de technique ×5 (1000 → 5000).
- [ ] Équilibrage GC, monstres et joueurs (phases 242 à 244, doc 358) : en Ultimate, un combat contre les monstres GC avec
      des armes GC ; un personnage existant de niveau 110 à 199 gagne une fois des niveaux (vu dans Flycast : 150 → 161).
      _Agent, Flycast, 2026-12-21 : fiches chargées et montée de niveau relevées en mémoire ; pas de combat._

Phases 271 à 273 (docs 391 à 393), image `--equilibrage gc` : `../scratch/p271/gc/gdi/disc.gdi`.
- [x] 271 : FOmar, équiper SUMMIT MOON (code 004F00, via la Lieux de test ou un drop) : MST +55 et EVP +45 à l'écran
      d'état. Image `ep` : MST +55 seulement (EVP absent).
      _Vu dans Flycast, phase 310 (doc 430), en mémoire (FOnewm, pas de FOmar au Ver.2) : gc MST +55 et EVP +45 ; ep MST
      +55 seulement. Écran d'état non photographié._
- [x] 272 : HUmar, disque Anti niveau 6 : grisé, refusé (GC : max 5). HUnewearl, disque Foie niveau 16 : accepté
      (Ver.2 : refusé au-delà de 15). RAmar, disque Jellen : refusé. Image `ep` : Anti 6 accepté pour le HUmar.
      _Vu dans Flycast, phase 310 (doc 430), par appel direct de 8C1C93B8 : gc HUnewearl Foie 16 et 20 oui, 21 non ;
      HUmar Anti 6 non ; RAmar Jellen non. ep : Foie 16 non, Anti 6 oui, Jellen oui. Pas vu : l'usage par le menu._
      _Vu dans Flycast, phase 312 (doc 432), par le menu « Use » : gc Anti 6 grisé, Foie 16 appris ; ep Foie 16 grisé, Anti 6
      appris. 8C16380C concorde._
- [x] 273 : FOmarl, Foie niveau connu, frapper un monstre avec et sans FIRE SCEPTER:AGNI équipé : dégâts ×1,2 environ
      sur (puissance + MST/2 ; MST entière depuis la phase 326). MADAM'S PARASOL : Resta portée doublée au curseur. Image `ep` : pas de changement.
      _Phase 310 (doc 430), Flycast : AGNI vu (gc : Foie 15, puissance 460 → 654,5, sur un monstre 134 → 163 PV, × 1,22
      ; ep : 460). Pas vu : MADAM'S PARASOL, portée de Resta._
      _Vu dans Flycast, phase 312 (doc 432), portée au curseur : gc PARASOL Resta 195 → 390, Anti 45 → 90 (STRIKER : Shifta
      221 → 442) ; ep : inchangé. Pas vu : le soin d'un équipier à cette distance._

## Armes de rang S (phase 275, doc 395)

Image `ep` ou `gc` : `../scratch/p275/ep/gdi/disc.gdi`. Groupes vides : fiche « ???? ».
- [ ] Arme 0x89 (SWORDS) écrite en RAM, sauvée, rechargée. Hors ligne, en ville, une arme commune équipée (SABER : 00 01 00).
      Visionneuse mémoire de Flycast : P = mot 32 bits en 8C42D92C (joueur 0) ; W = mot en P + 0xBE4 (arme équipée,
      place 6). Écrire l'octet W + 0x136 = 89. Écrire les 6 octets en W + 0x1E8 = 86 13 BC E3 80 00 (nom « PSOGC »).
      Écrire le mot W + 0x130 = 0x008900 XOR (W + 0x130) (code de contrôle ; variante W + 0x138 = 0 ; pour un spécial k,
      le mot est (groupe << 8 | k) XOR (W + 0x130) : data1[2] est sauvé depuis ce mot, docs/dc/399). Sauver
      (menu, quitter), recharger le personnage. Attendu : l'arme est là, nom « PSOGC » en rouge (rang S), fiche « ???? »
      (ATP 0, 276 la remplira), pas de plantage. Même essai avec 8D (AXE) : idem. Avec 8E : « ???? » sans nom rouge.
      _Agent, Flycast, 2026-12-22 : 0x89 écrit, sauvé, rechargé ; « PSOGC ???? » en liste d'équipement, « Cannot Equip », pas de plantage. 8D et 8E non vus._

## q201 « Dream Messenger » (phase 248, doc 363)

- [ ] Opcodes GC laissés sans effet au DC : F8C7, F8C8, F8DA, F8DD, F8F1 (1 chacun), F91B et F91C
      (6 et 5, autour des scènes), F94C (particule sur une entité). Vérifier en jeu qu'aucun ne bloque la quête.
- [ ] Flottants (F8BF à F8C2) : le compteur par pas de 0,1 et 0,2 (étiquettes vers 0x6C9E du GC) mène aux bonnes branches.
- [ ] `sync_register2` du Labo : le GC empile une valeur (0 ou 1), le DC lit son 2e argument comme un numéro de registre.
      Hors ligne, voir si l'envoi revient en local ; sinon, effet nul des deux côtés (relevé en phase 248, non changé).
      _Phase 310 (doc 430) : l'envoi revient en local hors ligne. send_subcommand 8C036BEC traite toujours la commande
      chez soi (dispatch_subcommand) : vu avec D9 dans 5-4, 6-2, 6-4 (registres posés). Pour l'EF de q201 : non essayé._
## `sync_register2` (phase 285, doc 396)

Image `ep` : `../scratch/p285/ep/gdi/disc.gdi`.
- [x] 5-4, 6-2 et 6-4 jusqu'au bout. Les étapes gardées par les registres posés à 1 (portes, salles) se font ; avant, elles
      restaient fermées ou se répétaient.
      _Vu dans Flycast, phase 310 (doc 430), avec raccourcis (étage, capsule, terminal et chef par appel direct) : 5-4
      et 6-4 finies au guichet (0x219, 0x223) ; capsule +60 s (r144, r140), terminal (r43, r254) arrête le minuteur.
      Image d'avant 285 : pas de minuteur, registres à 0. 6-2 : la mort pose r130 ; hors ligne le jeu ramène au Labo
      avant que r253 (échec) soit posé._
      _Vu dans Flycast, phase 312 (doc 432) : 6-2, après la mort, retour au Vaisseau puis un pas : r253 = 1, chef
      « unsatisfactory », guichet « Was it more difficult… », quête fermée._

## Armes de rang S : fiches (phase 276, doc 397)

Image `ep` : `../scratch/p276/ep/gdi/disc.gdi` (`gc` : `…/p276/gc/…`).
- [ ] Même écriture que l'essai 275 (octet W + 0x136 = 89, nom, code de contrôle). Attendu : nom « SWORDS » (rouge),
      fiche du GC (ATP 180, ATA 45, ATP requis 800), 12 étoiles. Avec 8D : « AXE ». Modèle : celui du genre (le vrai : 277).
- [ ] Même essai avec une variante W + 0x138 = 5 (spécial du GC) : même fiche, pas « ???? ».
- [ ] Équiper (HUmar ATP 800+) et frapper : portée du GC, pas de plantage.

## Armes de rang S : modèles (phase 277, doc 398)

Image `ep` : `../scratch/p277/ep/gdi/disc.gdi` (`gc` : `…/p277/gc/…`).
- [ ] Écriture de l'essai 275 avec 89, 8A, 8B, 8D (W + 0x136), puis équiper (HUmar, LAUNCHER : RAmar) : modèle du GC
      (SWORDS comme YAMATO, LAUNCHER comme PHOTON LAUNCHER, CARDS comme TALIS, AXE : hache du GC), photon et traînée.
- [ ] LAUNCHER : tir depuis le canon. Avec 8C (KNUCKLE) : mains nues depuis la phase 476, pas de plantage.
- [ ] Même chose avec W + 0x138 = 7 (spécial) : même modèle.

## Armes de rang S : spéciaux (phase 278, doc 399)

Image `ep` : `../scratch/p278/ep/gdi/disc.gdi` (`gc` : `…/p278/gc/…`).
- [ ] **Le spécial k est dans le mot de contrôle**, pas seulement en +0x138 : data1[0..2] sont sauvés depuis
      W + 0x130 (8C0751FC). Écrire W + 0x136 = groupe, W + 0x138 = k et le mot W + 0x130 = (groupe << 8 | k) XOR
      (W + 0x130) ; puis sauver et recharger (le constructeur lit k à la création de l'objet).
- [ ] Ainsi sur une arme de rang S du Ver.2 (groupe 70, SABER), avec k = 6 (Tempest) : après rechargement, W + 0x138 = 6,
      W + 0x1E6 = 1E, bit 0x20 de W + 0x1FC à 0.
      _Coordination, Flycast, 2026-12-22 : 0x89, k = 6 : après rechargement, mot 0x8906, +0x138 = 6, +0x1E6 = 0x1E,
      +0x1FC = 0x20F, vtable 8C34C79C, nom gardé. Effet sur un ennemi pas vu (aucun ennemi)._
      Attaque spéciale : effet de foudre (spécial ordinaire 0x1E), plus de tirage au sort entre 9 effets.
- [x] W + 0x138 = 1 (Jellen) : l'attaque spéciale baisse l'ATP de la cible. 2 (Zalure) : sa DFP.
      _Vu dans Flycast, phase 312 (doc 432), palette 02 02 : Jellen ATP 1000 → 740 ; Zalure DFP 476 → 277._
- [x] W + 0x138 = 3 (HP-Revival) : regain de HP seul ; 4 : de TP seul. 0 : comme le Ver.2 (HP et TP, effet au hasard).
      _Vu dans Flycast, phase 312 (doc 432) : k = 3 PV seuls, k = 4 PT seuls (+1 toutes les ~182 images) ; k = 0 les deux,
      état au hasard sur la cible._
- [ ] Même chose sur 89 (SWORDS). Sauver, recharger : le spécial reste. Pas de plantage.
      _Phase 312 (doc 432) : Jellen sur 0x89 vu (ATP 1000 → 740). Pas vu : sauver et recharger par le menu._

## Côte de nuit et q201 dans l'image (phase 249, doc 364)

- q201 jouée à pied du Labo à la Côte de nuit (téléporteur de la quête), clés 0xC0, ennemis.
- Les deux PNJ `TObjNpcEnemy` 0x33 : créés depuis la phase 280 (doc 365), invisibles comme au GC. À voir en jouant : leur
  dialogue (étiquettes 204, puis R157), et la fin de la quête.

## Armes de rang S : guide complet (phases 275 à 279, docs 395 à 399)

Images : `../scratch/p279/ep/gdi/disc.gdi` et `…/p279/gc/…`. Écriture de l'essai 275
(groupe en W + 0x136, spécial k en W + 0x138, nom, et mot W + 0x130 = (groupe << 8 | k) XOR (W + 0x130) ; puis sauver et
recharger).
- [x] ep, 89 (SWORDS) : ATP 676 à 838, besoin ATP 520 (niveau du Ver.2). gc : ATP 180, besoin ATP 800 (GC).
      _Vu dans Flycast, phase 312 (doc 432), menu Equip : ep +838, ATP 520 ; gc +180, ATP 800._
- [x] ep et gc, 70 (SABER du Ver.2) : ep comme à l'origine ; gc, stats du GC (phase 259).
      _Vu dans Flycast, phase 312 (doc 432) : ep +904, ATP 520 ; gc +150, ATP 800._
- [ ] Les cinq types : nom, modèle (KNUCKLE : aucun, mains nues depuis la phase 476), photon, équipement selon la classe du GC.
      _Phase 312 (doc 432) : HUmar équipe SWORDS, KNUCKLE, AXE ; LAUNCHER et CARDS « Cannot Equip » ; noms en rouge. Pas vu :
      modèle et photon._
- [ ] Spéciaux : Tempest (6), Jellen (1), HP-Revival (3), et 0 (Ver.2), comme au guide de la 278.
- [ ] Sauver, quitter, recharger ; passer de salle en salle avec l'arme équipée. Pas de plantage.

### Essais de la phase 286 (image commune zone249, 2026-12-22)

- [x] LAUNCHER, CARDS et KNUCKLE en main, après sauvegarde et rechargement (doc 398).
- [ ] Tempest sur un ennemi : l'attaque spéciale (X) montre l'effet de foudre, mais le dégât n'est pas relevé (doc 399).
      _Phase 310 (doc 430), Flycast : 16 attaques spéciales sur un El Rappy d'Ultimate, k = 6 : 184 PV, comme k = 0 ;
      aucun effet de foudre, même avec un sabre commun au spécial 0x1E. Pas conclu : refaire sur une autre cible._
- [x] Drop de monstre en Ultimate, image gc : mesetas et arme (doc 378).
- [ ] Un rare en Ultimate, image gc : pas observable en un essai court.

### Essais des phases 282 et 283 (Lieux, 2026-12-22)

- [ ] 282, banc GC, Montagne en Ultimate : après l'arrivée, relire la ligne de l'étage 8 de la table GC 80514940
  (`80514940 + 12 × 8`) et la carte chargée (805D2208). Attendu : carte `_00`, arrivée au joueur 0 (1180, 44, 1505).
  Écart du banc GC, pas du jeu DC (doc 367). Comparer DC et GC en variante 0,x.
- [x] 283, banc DC, Forêt 1 en Ultimate, image gc : 2 Booma dans la vague, comme sur GC (doc 368).
- [ ] 283 : Forêt 2 et Grottes 1 et 2 hors ligne, image gc : vagues complètes, aucune porte bloquée.

## Butin tiré par le serveur et objets portés en ligne (phases 263 à 268, docs 382 à 387)

newserv local `../scratch/p181/newserv`, branche `feature/dc-v25` (non poussée), tables de l'image copiées par
`tools/dc/newserv_export.py` (doc 383 §2). Image gc.
- [x] Agent, Flycast : Grinder, Easter Egg, mag porté, disque 20, achat d'arme ajoutée : pas de déconnexion (doc 387 §2).
- [x] Agent, Flycast : Ep2 en ligne, `$dropmode shared` : demandes fabriquées pour un ennemi, une caisse, Barba Ray (doc 387 §3).
- [ ] Ep2 en ligne, `$dropmode shared` : tuer de vrais monstres du Temple Alpha et un boss ; les objets apparaissent-ils ?
- [x] Agent, Flycast : caisse à contenu fixe de l'Ep2 en mode serveur (phase 269, doc 388) : arme ou armure, comme le jeu ;
  demandes reprises de la mémoire du jeu (Temple Alpha, variantes 9 et 10). Caisses ordinaires : au hasard.
- [ ] Ep2 en ligne, `$dropmode shared`, avec les cartes Ep2 (`newserv_export.py --maps`) : casser à l'arme des caisses
  de la Jungle et du Temple. Une caisse fixe donne une arme ou une armure ; aucun « is not in the Episode 2 maps ».
- [ ] Partie V2.5 Ep1 en mode serveur : un rare en quête (permis, comme le GC, doc 386).
- [ ] Mag porté nourri en ligne : le mag évolue chez le client (le serveur ne suit pas, sans effet).

## Sauvegarde PSO_V25__SYS (phase 296, doc 411)

Image commune (zone249, gc ou ep). Faire une copie de la VMU avant l'essai : l'ancien fichier ne doit pas changer.
- [ ] Console : VMU avec un ancien `PSO______SYS`. « CONTINUE » : un fichier `PSO_V25__SYS` de 20 blocs apparaît, le
      personnage se charge, l'ancien fichier reste (gestionnaire de la console : deux fichiers PSO).
- [ ] Sauver en ville, quitter, recharger : même personnage. Le disque d'origine charge toujours l'ancien fichier.
- [ ] VMU avec moins de 20 blocs libres et l'ancien fichier seul : « CONTINUE » mène à l'écran de place (TAdVmuSpace).
- [ ] « NEW GAME » sur une VMU qui a l'ancien fichier : le nouveau fichier est créé à la première sauvegarde ; l'ancien reste.
      _Agent, Flycast, image gc, 2026-12-22 : conversion, ancien identique à l'octet, rechargement, VMU pleine (A1 et A2) :
      bons (doc 411 §8). Pas vus : console réelle, disque d'origine sur la carte convertie, « NEW GAME »._

## Côte de nuit : q216, q239, q494 (phases 320 à 322, docs 440 à 442)

Phase 313 (doc 433) : q216 et q239 dans l'image ; q494 pas encore.
- [x] Agent, Flycast, 2026-12-22 : q216 et q239 au menu, offre, Labo et ses scènes ; q216 : 18 puis 15 Rappys PNJ (Côte,
      Côte de nuit), visibles ; q239 : Montagne, 29 PNJ 0x33 et le Rappy par vagues. Pas de plantage.
- [ ] q216 et q239 jouées à pied jusqu'au bout ; récompense.
- [ ] Rappys PNJ : chant et sons (banque de la jungle, non remappée) ; animation.
- [ ] PNJ 0x33 de q239 : invisibles (phase 280) ; parole si la quête les fait parler.
- [ ] q216 : interrupteurs 0x24 (`TOSwitchAttack`, 1 et 110) à frapper ; décor retiré (rayons, poisson, particules).
- [ ] q494 au menu, étages, tas (après la phase qui l'entre dans l'image, doc 433 §4).
  Phase 314 (doc 434), image d'essai : menu, Labo, neuf étages chargés, tas mesuré ; Jungle Est 15 Ko libres -> hors image.
- [x] Agent, Flycast, 2026-12-22 (phase 315, doc 435) : q494 au menu, neuf étages chargés, Jungle Est 297 Ko libres ;
      une vague de l'étage 7 (15 ennemis). Pas de plantage.
- [ ] q494 jouée (minuterie, toutes les vagues, Mericarol / Gibbles / Gi Gue de l'étage 6, scies 0x20F et leur son à la CCA,
      sortie de la Tour, récompense).
- [ ] Labo 434 (7-4), étage 5 : les 17 Sinow Berill au fil des vagues (7 vus par l'agent) ; combat contre eux (doc 435).
- [ ] Offsets supposés : section ID (+0x814), niveau (+0xC18) ; invincibilité de F8D1 (minuteur +0x5C8).
- [ ] Sans effet : boutons (pas de saut de scène), mot-clé « famitsu » (q216), statistiques ; caméra fixe en flottants (F8D4).
- [ ] q201 : 4 caméras fixes lisent des bits de flottant comme des entiers (doc 440 §4) : vue de la scène à vérifier.

## q222 « Seat of the Heart » (phase 323, doc 443)

_Agent, Flycast, 2026-12-22 : points 2 et 3 vus ; étages du point 4 chargés ; tas mesuré (doc 443 §7 et §9)._
_Agent, Flycast, 2026-12-22 (phase 324) : menée à sa récompense avec des raccourcis (téléportations, vagues tuées par l'outil, Tour
sautée) : 5 000 mésètes annoncés, drapeau 0x111. Caméra NaN après le Temple : corrigée. Détail : doc 443 §10._
- [ ] q222 **à pied**, combats compris, surtout les cinq étages de terminaux de la Tour ; branche Kireek (r102 = 1).
- [ ] q222 en Hard, Very Hard et Ultimate : récompense, décharges du Vaisseau.
Guide, hors ligne, difficulté Normale, épisode 2 :

**Mots utiles.** `quest_registers` = mot en 8C4EBF08 ; registre r = `[8C4EBF08] + 4*r`. Étage = 8C45C904. En quête = 8C4ED300.
Drapeaux de quête : 8C4EC1E0 + 0x80 × difficulté (Normal 0, Ultimate 3).

1. [ ] **Condition.** La quête veut le drapeau 0x52 (Gal Gryphon vaincu dans cette difficulté). Écrire : octet **8C4EC1EA**,
   OU 0x20, avant de parler au guichet. Sans lui, attendu : « But you are not permitted to play this quest », puis retour.
2. [x] **Menu.** Guichet de la guilde du Labo : « Seat of the Heart », après q494.
3. [x] **Labo (étage 0).** Attendu : fondu, scène avec Elly à côté du joueur, 26 PNJ. Lire r99 = 0, r104 à r107 = 1, 1, 2, 3 ;
   r91 = 1 ; r97 = 0 (progression par drapeaux ; 1 = erreur de `get_game_version`).
4. [ ] **Étages forcés**, comme `go_floor` :

   | Étage | Lieu | Attendu |
   |---|---|---|
   | 2 | Temple bêta | débris dans les salles 10, 11, 61, 93 ; téléporteurs vers 0 et 4 |
   | 4 | Vaisseau bêta | téléporteur de boss vers **0xE** ; relever le tas libre avec les PNJ |
   | 5 | CCA | scies 0x210 et 0x20F ; téléporteur vers 0x11 |
   | 0xE | arène | Gol Dragon ; à sa mort, r254 = 1 et la suite de la quête |
   | 0x10 | Côte de nuit | aucun ennemi ; scène ; radar et palette toujours là (tampon de sommets, doc 443 §9) |
   | 0x11 | Tour | 39 ennemis ; répliques d'Elly et du second PNJ |

5. [ ] **Tas** : au moins 150 Ko libres, trois PNJ présents, au Vaisseau (392 Ko avec un) et à la Côte de nuit (427 Ko avec un).
6. [ ] **Répliques** (étage 0x11) : lire `npc_texts` 8C318298 (25 × 64 octets), non vide. Elly et l'autre PNJ disent chacun
   leur texte. Revenir à un autre étage : la table est vidée.
7. [ ] **Bulles** : les PNJ parlent sans que le jeu attende un bouton ; la fenêtre se ferme seule.
8. [ ] **Gel** : pendant une scène gelée, drapeau 0x08 à +4 des couches pointées par 8C45C990 à 8C45C9A4 ; 0 après. La caméra et
   les fenêtres continuent.
9. [ ] **PNJ** : Elly et Karen ont leur modèle ; MARVEL est une RAcaseal, CALUS un FOnewm. Équipement en main.
10. [ ] **Scènes** : le joueur peut marcher pendant une scène (écart connu) ; voir si une scène s'en trouve bloquée.
11. [ ] **Progression** : après la première partie, lire 8C4EC201 (0x02 = drapeau 270, 0x01 = 271) et 8C4EC202 (0x80 = 272,
    0x10 = 275). Sauver, relancer la quête : elle reprend à la partie suivante.
12. [ ] **Fin** : récompense de 5 000 à 40 000 mésètes selon la difficulté, retour au Labo, drapeaux 0x42 à 0x63 gardés.

## Carte en grand et curseur au style GC (phase 299, doc 414)

- [x] Agent, Flycast : carte en grand en jungle Ep2 : « Mountain Area », aide sur quatre lignes, boussole GC (doc 414 §6).
- [x] Agent, Flycast : triangles du verrou bordés de noir.
- [ ] Marque des cibles secondaires (plusieurs cibles ou cible d'action) : liseré noir aussi.
- [ ] Console en français, allemand, espagnol, japonais : titre et aide de la carte dans la langue, accents lisibles.
- [ ] Carte en grand en Forêt (« FOREST 1 »), à la Côte de nuit, en Ultimate (Dragon : « ???? »).
- [ ] Zoom L / R dans la carte : aide et boussole restent en place.

## Recul du joueur touché (phase 301, doc 421)

- [x] Agent, Flycast, Forêt 1 Ultimate : recul de 9,9 par coup (Booma, Savage Wolf) ; obstacle non traversé ; règle coupée : 0.
- [x] Agent, newserv local, deux clients (phase 304, doc 424) : même recul et même position chez l'autre client.
- [x] Agent, Flycast et Dolphin (doc 424) : coup fort, recul de 10,0 et chute de 88 pas, comme le GC.
- [ ] Coup fort dos à un mur.
- [ ] Ressenti en jeu : recul dans les couloirs (Grottes, Mines) et contre les boss.

## Invincibilité après un coup léger (phase 303, doc 423)

- [x] Agent, Flycast, Forêt 1 Ultimate : 98 pas en moyenne entre deux coups (GC 104, règle coupée 59).
- [x] Agent, Flycast (doc 424) : PNJ allié touché 5 fois en 1 500 pas ; règle coupée : 14.
- [x] Agent (doc 424) : en ligne et règles de bataille actives, durée du DC.
- [ ] Vraie partie de bataille (l'essai active les règles en mémoire).

## Banque à 200 places (phase 297, doc 412)

Images `../scratch/p297/defaut/gdi/disc.gdi` (gc) et
`../scratch/p297/ep/gdi/disc.gdi`. VMU de test : copie.

| Adresse | gc | ep |
|---|---|---|
| tableau, 200 × 0x18 (`_ext297_banque`) | 8CFDF754 | 8CFDC418 |
| bloc vivant (`_ext296_vif`) : `banque_n` à +0x10, places 61 à 200 à +0x14 | 8CFDE8C4 | 8CFDB584 |
| nombre / mésètas | 8C4EBC20 / 8C4EBC24 | idem |
| partie 2 : [8C4EC4E4] +0x244 nombre, +0x24C places 1 à 60 | | |

Autre construction : relire les deux symboles dans `work/…/ext.map`.
Une place : data1 (12 octets), identifiant (mot), data2 (mot), quantité (u16), présence (u16 = 1).

- [x] Remplir. **Comptoir fermé** (son ouverture relit la fiche, sa fermeture l'écrit). Écrire k objets : les 60 premiers en
      partie 2 +0x24C, la suite en bloc +0x14. Exemple d'objet : `00 01 00 00`, 8 zéros, identifiant différent pour chacun
      (0x00F00000 + k), data2 0, quantité 1, présence 1. Mettre `[8C4EC4E4]+0x244` = min(k, 60) et bloc +0x10 = k.
      Attendu à l'ouverture du comptoir : 8C4EBC20 = k ; tableau = les k objets dans l'ordre.
- [ ] k = 61, retirer la **dernière** ligne : l'objet arrive dans le sac, 8C4EBC20 = 60. Fermer : partie 2 +0x244 = 60,
      bloc +0x10 = 60, bloc +0x14 vide (présence 0).
- [x] k = 200 : la liste de retrait défile jusqu'à la 200e ligne, sans ralentir. Déposer une arme : refusé (banque pleine).
      Retirer la ligne 100, puis déposer une arme : accepté, 8C4EBC20 = 200.
- [x] k = 200, sauver, relancer, « CONTINUE », ouvrir le comptoir : 200, mêmes objets. Fichier : `PSO_V25__SYS`, bloc en
      0x197C, `banque_n` = 200.
- [ ] Ancien `PSO______SYS` avec des objets en banque, « CONTINUE » : mêmes objets, bloc +0x10 et +0x14 à zéro avant le
      premier passage au comptoir. À la fermeture, +0x10 = le nombre.
- [ ] En ligne (newserv) : déposer, retirer, sauver, se reconnecter : même banque.

## Limite des matériaux, règle 28 (phase 298, doc 413)

Images `../scratch/p297/298-defaut/gdi/disc.gdi` (gc) et
`../scratch/p297/298-ep/gdi/disc.gdi`. Elles ont aussi la banque : un seul lancement suffit.

| Adresse | gc | ep |
|---|---|---|
| compteurs, 6 octets (`_ext296_vif` + 0xD34) | 8CFDFB38 | 8CFDC7F8 |
| bloc vivant (`_ext296_vif`) | 8CFDEE04 | 8CFDBAC4 |
| tableau de banque (`_ext297_banque`) | 8CFDFC94 | 8CFDC958 |
| `ext298_plein`, valeur attendue du mot 8C2B7D60 | 8CFBCCF4 | 8CFBCA54 |
| règle 28 (octet, 1 par défaut) | 8C2B7D5C | idem |

Ordre des compteurs : puissance, esprit, esquive, défense, chance, précision. Classe : [8C4EC4E0] +0x3A1 (0, 3, 6 : 250).
Prendre un personnage dont les stats ne sont pas au maximum (sinon l'objet est déjà grisé) et un sac avec des matériaux.

- [x] Prendre un matériau de puissance (030B00) : 1er octet + 1, ATP + 2, un objet de moins. Précision (030B06) : 6e
      octet + 1. Chance (030B07) : 5e. PV et PT (030B03, 04) : rien ne bouge dans les six octets.
- [x] Humain, écrire `F9 00 00 00 00 00` (249) : le matériau s'emploie, le compteur passe à FA. Le suivant est grisé dans
      le menu, « utiliser » est refusé, et le nombre dans le sac ne baisse pas. PV et PT : toujours permis.
- [x] Autre classe : même essai avec `95` (149), refus à 96.
- [x] À la limite, écrire 0 en 8C2B7D5C : le matériau s'emploie, le compteur ne monte plus. Remettre 1 : grisé.
- [x] Sauver, relancer, « CONTINUE » : mêmes compteurs.
- [ ] En ligne à deux : l'autre joueur prend un matériau ; nos six octets ne bougent pas.

      _Phase 312 (doc 432), Flycast : Forêt 1 « FOREST 1 » et Dragon Ultimate « ???? » vus. Labo : « Area Map cannot be
      used here. » (à vérifier au GC). Côte de nuit : pas vu._
- [x] Zoom L / R dans la carte : aide et boussole restent en place.
      _Vu dans Flycast, phase 312 (doc 432), Forêt 1 : L agrandit, R réduit ; titre, aide et boussole en place._

## Caméras de q201 (phase 305, doc 425)

- [x] Agent, Flycast : les quatre caméras aux bonnes coordonnées ; la scène du trajet finit et rend la caméra.
- [x] Agent, Dolphin (phase 306, doc 426) : les quatre caméras ont les mêmes valeurs sur GC.
- [ ] q201 jouée en entier : scènes à leur moment, comparées au GC.

## Essais contre le GC (phase 306, doc 426)

- [x] Agent, Dolphin : Anti 2 à 5, portée 60, allié guéri ; Anti 1, lanceur seul.
- [x] Agent, Flycast : ciel propre à chaque carte de l'épisode 2 (16 étages).
- [ ] Cadence du Savage Wolf ou du Rag Rappy sur GC (aucun coup obtenu).
- [ ] Coup fort sur GC en 60 Hz.
- [ ] Ciel d'une quête de l'épisode 1 qui désigne ses étages.

## Tampon de sommets (phase 308, doc 428)

- [x] Agent, Flycast : point exact de la Côte de nuit, tas sain et interface visible ; balayage du jeu libre, q216, q201 et q494.
- [ ] **Console** : Jungle Est, Côte et Côte de nuit. Le total envoyé (0x20DA20 à la Jungle Est) dépasse la zone de VRAM de la puce (0x10F700) ; Flycast l'accepte.
- [x] Agent, Flycast (phase 309, doc 429) : nappe de reflets de la Jungle Est visible, salles proches dessinées d'abord.
- [ ] Plus grande bande translucide des personnages, ennemis et effets (réserve de 2 559 points).
- [x] Agent, Flycast : balayage de q239 et de q421 à q438, 54 étages, 4 328 vues : tas sain partout (doc 443 §11).
- [ ] q239 et q433, q435 : bandes translucides sautées à la CCA et à la Côte de nuit, pire en (-2040, 0, -100). Voir ce qui manque.
- [ ] Côte, entrée (-2040, 0, -100) : salles lointaines sautées caméra posée ; juger à l'œil (phase 309).
- [x] q239, étages 10 (115 648 octets libres) et 11 (29 984) : la quête n'y va pas (étages 0, 5 à 8, 16 ; doc 443 §11).

## Règles 7 à 9 (phase 350, doc 460)

- [x] Agent, Flycast : dégâts des pièges (étage 8) et d'un plafond (étage 3), règle active et coupée.
- [ ] Règle 7 : combat contre la 3e forme de Falz en Normal, Megid évitable.
- [ ] Règle 8 : monstre rare vu en jeu (1 sur 500).
- [ ] Règle 9 : plafonds « KeyQuick » des Cavernes.

## Plafonds de stats du GC (phase 351, doc 461)

- [ ] Sauvegarder une RAcaseal ou un RAmar au-dessus d'un plafond du GC : stat gardée, fiche non marquée.
- [ ] Matériau et passage de niveau au plafond du GC.

## Réanimation hors quête (phase 325, règle 29, doc 444)

- [x] Agent, Flycast : vraie mort en Forêt 1, 4 difficultés : 710 PV sur 1 420, PT gardés. Poupée (règle 21) : PV et PT pleins.
- [ ] À deux, hors quête : Reverser, puis Moon Atomizer. Le joueur relevé a la moitié de ses PV, sur les deux écrans.
- [x] Agent, Flycast (phase 370, doc 470) : un PNJ relevé retrouve tout. Mais Reverser ne le vise pas sans `NpcRevive` (phase 170,
      absent de l'image). Dire s'il faut l'y mettre.
- [ ] Avec un Ver.2 d'origine : les PV vus diffèrent (doc 444 §3). Dire si c'est gênant.

## Combat, règles 10 à 14 (phase 352, doc 462)

- [x] Agent, Flycast : poison, base de Shifta, dégâts du piège (Temple, Jungle Est).
- [ ] Règle 10 : dégâts d'une arme à bonus %, avec et sans Shifta.
- [ ] Règle 11 : Jellen et Zalure lancés sur un monstre.
- [ ] Règle 13 : tirs de loin d'un Hunter et d'un Ranger.
- [ ] Règle 14 : piège posé par un androïde, vraie explosion sur un monstre de l'épisode 2.
- [ ] La même chose dans les quêtes 5-3 (Temple) et 6-3 (Vaisseau) : les pièges n'y faisaient aucun dégât avant le 2026-12-24.

## Zone de paramètres du TA (phase 316, doc 436)

- [x] Agent, Flycast : volume rangé estimé, jeu d'origine et nos cartes. Jungle Est, Jungle Nord, Côte, Côte de nuit et arène v8
      dépassent 0x10F700 ; Jungle Est et Jungle Nord dépassent même 0x14F700, la taille la plus grande que Kamui accepte.
- [ ] **Console, avec le témoin** (image construite avec `--temoin-ta` ; ligne `TA n o TAILLE` en haut à droite) :
      1. en ville, noter la ligne (attendu : `TA 0 0 10F700`, vert) ;
      2. Jungle Est (jeu libre, étage 7), tourner la caméra dans la salle d'arrivée et vers l'eau ; noter `n`, `TAILLE`, et ce qui
         manque à l'écran (sol, arbres, eau) ;
      3. si possible, Jungle Nord (étage 6) et Côte (étage 9) ; puis une carte d'origine (Mines 2) pour comparer.
      Rouge = débordement. Si `TAILLE` atteint 14F700 et que `n` monte encore, des polygones manquent à chaque image.

## Fin du bloc techniques (phase 326, doc 445, image `gc`)

- [x] Agent, Flycast contre Dolphin : Foie et Grants, niveaux 1 et 30, mêmes dégâts et mêmes PT (classe et MST écrites en mémoire).
- [x] Agent, Flycast (phase 370, doc 470), FOnewearl, FOmarl et HUmar : le menu des techniques affiche les coûts du GC (Foie 30 : 42, Grants 30 : 76).
- [ ] Un monstre qui lance une technique fait les mêmes dégâts qu'avant.
- [ ] Jouer une force au niveau 30 : dire si les PT manquent.

## Gel et choc, règles 15 et 30 (phase 353, doc 463)

- [x] Agent, Flycast : choc d'un humain par appel direct (éclairs, icône, attaque bloquée, guérison).
- [ ] Coups de glace et de foudre reçus d'un monstre, sans résistance puis avec 75 ou plus. Dire si c'est trop dur.
- [ ] Marcher pendant le choc.

## Les huit armes de Montague (phase 327, doc 446)

- [x] Agent, Flycast : les huit en main ; six frappent un Booma ; tables d'ATP comparées à Dolphin.
- [x] Agent, Flycast (phase 370, doc 470) : noms, descriptions, étoiles, vente ; plume lancée par RAPPY'S FAN.
- [ ] Console : jouer chaque arme ; objet lancé de RAPPY'S FAN et de GAL WIND.
- [x] Portées différentes du GC : toutes reprises à la phase 420 (doc 530).
- [ ] RIKA'S CLAW : pas de traînée à la main gauche (corrigé dans cette phase).

## Recettes de Montague, quêtes 20 et 21 (phase 328, doc 447)

Vu dans Flycast : les huit matériaux neufs, quête 20 en anglais. Une seule arme par partie de quête, comme à l'origine.
- [ ] Parler à Montague avec un des matériaux 030D09 à 030D10 (Gi Gue's body … Rappy's Wing) : il donne l'arme de la phase 327 (console).
      _Phase 370 (doc 470), Flycast : quête 21 vue en anglais et en allemand._
- [ ] En français, allemand, japonais ou espagnol : un matériau 030E00 à 030E05 aussi.

## Budget du TA (phase 354, doc 464)

- [ ] **Console, image avec `--temoin-ta`** : Jungle Nord, Jungle Est, Côte, Côte de nuit et Gol Dragon. La ligne `TA` reste verte ; dire si des
      polygones manquent.
- [ ] Le brouillard des jungles, de la Côte et de la Montagne : dire si l'on voit assez loin, et si des salles apparaissent d'un coup.
- [ ] **Console**, arène du Gol Dragon : le sol reste entier sous le joueur et près de la caméra (il est recoupé moins fin qu'avant).
      Dans Flycast, régler le tri des transparences sur « Per Pixel » ; sinon des plaques noires apparaissent, sans rapport avec la console.

## Décors des cartes de l'épisode 2 (phase 307, doc 427)

- [ ] Radar : vide à l'arrivée au centre de contrôle, puis chaque salle apparaît quand on y entre. Aucune salle ne reste cachée.
- [ ] Temple et Vaisseau : sons d'ambiance entendus, sans coupure ni son étranger.
- [ ] Une quête du Labo jouée en entier (q201 ou q216) : portes et vagues de monstres normales.
- [ ] Forêt et Cavernes de l'épisode 1 : décors comme avant.
- [ ] Console : cadence aux Fonds marins et au Temple.

## Rais de lumière des jungles (phase 355, doc 465)

- [ ] **Console** : Jungle Est et Jungle Nord. Les rais sont doux, sans bloc sombre dans le feuillage ; la cadence reste bonne.
- [ ] Forêt de l'épisode 1, après une jungle : ses rais de lumière sont comme avant.

## Image témoin pour la console (phase 356, doc 466)

- [ ] **Console** : suivre la fiche du doc 466 (ville, Jungle Nord, Jungle Est, Gol Dragon, Vaisseau, Côte de nuit). Noter la ligne `TA`,
      les trous et les ralentissements.
      Image : `../scratch/p356/gdi/disc.gdi/disc.gdi`.
- [ ] **Console**, Gol Dragon : aucune plaque noire au sol (doc 467).

## Test global DC contre GC (phase 390, doc 480)

- [ ] **Console**, arène d'Olga Flow : voit-on les murs du puits, ou du noir avec des points (Flycast) ? Un carré gris autour d'Olga pendant l'intro ?
- [ ] **Console**, arène de Barba Ray : le ciel orangé est-il là (noir dans Flycast) ?
- [ ] **Console**, CCA, Jungle Nord, Montagne, Côte : le personnage est-il éclairé normalement, ou presque noir (Flycast) ?
- [ ] CCA, salle d'arrivée : structure orange en haut à gauche, comme sur GC ?
- [ ] Fonds marins : voyants des portes (quatre verts sur DC, deux barres cyan sur GC) ; la porte s'ouvre-t-elle normalement ?
- [ ] Côte : écran du terminal (gris sur DC, vert sur GC).
- [ ] Couleur d'un mag recopié du GC (rouge au lieu de vert).
- [ ] Sons : Temple, Vaisseau, jungles, Fonds marins, arènes ; rien n'a pu être écouté dans les émulateurs.
- [ ] Cadence sur console : Fonds marins bas (tas le plus bas, 261 Ko), Labo et Vaisseau Alpha (TA 0,75).

## Classes GC (phases 372 à 378, docs 472 à 478)

- [ ] **Console**, q216 à quatre avec HUcaseal, FOmar et RAmarl : les quatre personnages apparaissent à chaque étage (phase 376).
- [ ] Vestiaire, 100 000 mésetas : changer HUcaseal et FOmar, sauver, relire.
- [ ] Bruit de pas métallique de HUcaseal.
- [ ] **En ligne, serveur local** : l'image annonce 0x2A (phase 378). Connexion, salon et équipe avec une seconde V2.5. Un serveur qui ne
      connaît pas 0x2A peut refuser le disque.
- [ ] **Console, serveur local** : `$edit npc flowen` puis `$edit npc elly` au salon, « Quit Game », retour, équipe : l'apparence reste
      (doc 500). `$edit npc none` rend la classe.

## Règle 31, monuments (phase 403, doc 503)

- [x] Agent, Flycast : les trois monuments touchés avant Vol Opt, puis sceaux de la porte levés après la victoire.
- [ ] Console, hors ligne, sauvegarde sans Vol Opt vaincu : toucher les monuments de Forêt 2, Grottes 2 et Mines 2, battre Vol Opt,
      passer la porte des Ruines à pied sans revenir.

## Distance de vue à quatre (phase 358, doc 468)

- [ ] Fonds marins : longues enfilades de salles, porte ouverte. Un bout de décor manque-t-il au loin ?
- [ ] Jungles Nord et Est : le brouillard, plein à 590 et 600, gêne-t-il en jeu ?
- [ ] **Console**, image avec le témoin (`--temoin-ta`), Jungle Est (7:4), quatre personnages devant la caméra, en (700, 16, −500), vers la
      cascade (angle 6/8) : noter la ligne `TA`. Morceaux d'image manquants ? Estimé à 0,96.

## Recruter un PNJ au guichet (phases 405 à 407, doc 505)

- [x] Agent, Flycast, en ligne : trois PNJ, équipe pleine, étage 1 et retour, liste des quêtes, recrutement en quête ; Pioneer 2 et Labo.
- [ ] **Console, serveur local** (newserv `cba4b098`), seul : guichet, « Recruit a partner », trois PNJ, un vrai combat. Force au niveau du
      joueur, cadence dans les jungles.
- [ ] À deux humains : le guichet refuse. Un humain qui rejoint une équipe avec PNJ : que voit-il ?

## Recruter un PNJ au guichet, hors ligne (phase 408, doc 508)

- [x] Agent, Flycast : trois PNJ, équipe pleine, étage 1 et retour, prise d'une quête ; Pioneer 2 et Labo.
- [ ] **Console, hors ligne** : trois PNJ, un vrai combat, puis sauvegarder et quitter. Le personnage est-il intact au retour ?

## S-BERILL'S HANDS #1 (phases 409 et 410, doc 509)

- [x] Agent, Flycast : « Use » au menu, #1 en main, attributs gardés, camouflage, tirages de la boutique d'outils.
- [ ] **Console** : acheter un Berill Photon (un arrivage sur 30), le combiner avec #0 ; #1 presque invisible au repos, visible en attaque.
- [ ] En ligne, serveur local : la combinaison, puis changer d'étage et se reconnecter. L'arme est-elle toujours #1 ?

## Butin de l'épisode 1 (phase 411, doc 511)

- [x] Agent, Flycast : les trois rares et Photon Drop tirés par les fonctions du jeu, chance forcée.
- [ ] **Console**, épisode 1 : un Photon Drop finit par tomber (0,8 % des outils en Ultimate) ; Delsaber lâche Delsabre's Left Arm (Hard et plus).
- [ ] En ligne, serveur local corrigé, `$dropmode shared` : même chose.

## Heart Key et AMORE ROSE (phase 412, doc 512)

- [x] Agent, Flycast : trois combinaisons par le menu, la rose tenue et lancée.
- [ ] **Console** : acheter une Heart Key (un arrivage sur 31), la combiner ; attaquer à la rose.
- [ ] En ligne, serveur local, tables de l'image18 : la combinaison, puis se reconnecter. Un Easter Egg donne-t-il la rose ?

## Photons en piles de 99 (phase 415, doc 515)

- [ ] **AVANT TOUT : copie de la carte mémoire.** La conversion est sans retour ; une image plus ancienne ne connaîtra plus ces objets.
- [x] Agent, Flycast : conversion d'une carte d'essai, lâcher, reprise, dépôt, retrait ; retrait d'unités en ligne, serveur local.
- [ ] **Console** : tes Photon Drops sont réunis en une pile, au sac et en banque ; rien ne manque. Sauvegarder, éteindre, relire.
- [ ] En ligne, nouveau serveur local et `ItemStackLimits` à jour : ramasser, lâcher, échanger une pile entre deux consoles.

## The East Tower en ligne et compteurs de quête (phase 416, doc 516)

- [x] Agent, Flycast, serveur local : guichet, étages, Epsilon, récompense, retour au salon ; compteur relu sur la carte mémoire (sauvegarde demandée par l'essai).
- [ ] **Console**, serveur local avec la quête 9223, partie « Ver.2 Episode 2 » seul : guichet du Labo, « Control Tower ». Accepter la
  demande de Hopkins (à droite en entrant), monter la Tour, prendre les données après l'Epsilon, les porter à Hopkins.
- [ ] Sauvegarder, refaire la quête : Hopkins dit que son père travaille sur un grand projet (le compteur a tenu).

## Gallon's Shop en ligne (phase 417, doc 517)

- [ ] **AVANT TOUT : copie de la carte mémoire.** Les échanges sont sans retour.
- [x] Agent, Flycast, serveur local : entrée, sortie, disques, points, mini-jeux, +5 %, +30 %, armes ES, échange de 99 Photon Drops, annulation (B).
- [ ] **Console**, image 23 et quête 9204 ensemble, partie « Ver.2 Episode 2 » seul : guichet du Labo, « Shops », « Gallon's Shop ».
  Entrer par le guichet Transport, acheter un disque, jouer aux deux bornes, voir Hopkins avec des Photon Drops au sac.
- [ ] Sauvegarder, revenir : points Gallon et record toujours là.
- [x] Agent, Flycast (phase 424, doc 534) : échange de 99 Photon Drops, lot reçu dans le sac, trois fois.
- [ ] Échange chez le père de Hopkins : attendre la fin (environ trois secondes), le lot est dans le sac.

## Fonds marins hauts, carte _02 (phase 339, doc 499)

- [x] Agent, Flycast : carte, portes et monstres avec les placements de la quête 224 (image d'essai).
- [ ] La carte dans la vraie quête 224, quand elle sera servie : finir l'étage, prendre le téléporteur de la Tour.

## The West Tower en ligne (phase 418, doc 518)

- [x] Agent, Flycast, serveur local : guichet, téléporteurs, données, Epsilon, récompense, compteur relu sur la carte mémoire.
- [ ] **Console**, image 24 et quête 9224, partie « Ver.2 Episode 2 » seul, **après The East Tower** : accepter la demande de Hopkins,
  prendre les données sur un ordinateur des Fonds marins, monter la Tour, rapporter les données à Hopkins.
- [ ] À pied, du début à la fin : portes à clé des Fonds marins, toutes les salles de la Tour.
- [ ] Ensuite, Gallon's Shop : le père de Hopkins propose ses trois services.

## SEALED J-SWORD (phase 419, doc 519)

- [x] Agent, Flycast, hors ligne et serveur local : compteur, « Use » à 23 000, TSUMIKIRI J-SWORD.
- [ ] **Console** : équiper SEALED J-SWORD, tuer quelques monstres, sauvegarder, éteindre, relire : l'arme garde ses attributs.
- [ ] En ligne : `$killcount` donne le nombre de victimes après avoir rejoint une partie.

## Vue raccourcie de six cartes (phase 340, doc 520)

- [x] Agent, Flycast : volume à quatre, photos avant et après.
- [ ] **Console**, à quatre si possible : Côte, Jungle Nord, Jungle Est, Vaisseau, Fonds marins bas. Rien ne doit clignoter ni manquer au loin.
- [ ] Jungle Est, vers la cascade : dire si les falaises vert menthe au large gênent (déjà là avant).

## Quatre quêtes hors ligne de l'épisode 1 (phase 341, doc 540)

- [x] Agent, Flycast : menu, déblocage, lancement, chaque étage chargé, récompense et drapeau.
- [x] Agent, Flycast (phase 342) : Letter from Lionel jusqu'à la récompense, déplacements et Hildebear faits par l'outil.
- [ ] Jouer chaque quête du début à la fin : Soul of a Blacksmith, Letter from Lionel, The Retired Hunter, Soul of Steel.
- [ ] Soul of Steel : la Mag Cell d'Elenor est bien reçue, puis reconnue et reprise par la quête.
- [ ] Sauver après une quête finie, relancer : elle reste marquée finie dans la liste.

## Gestes des armes du GC (phase 420, doc 530)

- [x] Agent, Flycast : chaque arme, dégâts, formes et couleurs contre des films du GC.
- [ ] **Console** : DARK FLOW, spécial sous un huitième des PV. L'écran blanchit, comme au GC. La cadence tient-elle ?
- [ ] MAHU ou une carte de section : trois cartes au spécial. RED SCORPIO : le tir part quand la cible est visée, et la touche.
- [ ] DANCING HITOGATA : attendre les poupées, attaquer au milieu d'un groupe.
- [ ] En ligne à deux : l'autre joueur voit les projectiles et les pièces mobiles.

## Cadre des menus au style GC (phase 421, doc 531)

- [x] Agent, Flycast : neuf menus avant et après, flèche du salon en quatre couleurs, TA.
- [ ] **Console** : menu Start, inventaire, carte. Le fond rayé et les mots de la plaque sont-ils lisibles sur le téléviseur ?
- [ ] Laisser un menu ouvert quelques secondes : une lueur très pâle traverse les cadres. Aller aussi à la boutique et à la banque.
- [ ] Au salon en ligne : flèche un peu plus grande, mêmes couleurs.

## Code froid (phase 423, doc 533)

- [x] Agent, Flycast : cadence de trois combats chargés, inchangée.
- [ ] **Console** : guichet, banque, sauvegarde, choix de l'épisode, combinaison d'objets. Tout doit marcher comme avant.

## Côte de nuit raccourcie, tas de trois quêtes du Labo (phase 342, doc 541)

- [x] Agent, Flycast : volume à quatre, photos avant et après.
- [ ] **Console** : Côte de nuit (q201 ou q216), rien ne doit clignoter ni manquer au loin.
- [ ] **Console** : Labo 431, 432 et 435, traverser toute la Jungle Est, à quatre si possible (tas remonté d'environ 121 Ko en phase 343, doc 542). Tuer le Sinow Berill.

## Deuxième test global DC/GC (phase 392, doc 482)

- [x] Agent, Flycast et Dolphin : 29 arrêts, classes GC, objets, trois quêtes en ligne. Photos : `test-global-392/` du dossier partagé.
- [x] Vaisseau Beta, carte _01 : la salle noire est normale, un interrupteur près de la porte la rallume (phase 344, doc 543).
- [ ] **Console**, Fonds marins : l'eau au sol laisse-t-elle voir le sol, comme au GC ?
- [ ] **Console**, Jungle Nord (phase 344) : la porte près de l'arrivée a quatre lampes allumées et un faisceau, rouges quand elle est fermée, bleus quand elle est ouverte.

## Écrans de titre, de menus et de création du GC (phase 422, doc 532)

- [x] Agent, Flycast : titre, options, carte mémoire, mode, épisode, création ; VRAM et TA.
- [ ] **Console** : écran de titre. Les cercles tournent, un éclair passe toutes les dix secondes, « DREAMCAST EDITION » est lisible.
- [ ] Menus d'avant-partie, puis création d'un personnage : tout s'affiche, les touches marchent comme avant.
- [ ] Écran de la difficulté : le titre « SELECT GAME LEVEL » est bien placé (non vu par l'agent).

## Les trous du deuxième test global (phase 426, doc 536)

- [x] Agent, Flycast : q201 hors ligne jusqu'à la récompense ; conversion de sauvegarde et banque de 200 ; partie en ligne Ep2.
- [ ] **Console** : « Dream Messenger » hors ligne. Les 15 minutes suffisent-elles en jouant vraiment ?
- [ ] **Console**, carte copiée d'abord : déposer et retirer un objet à la banque, éteindre, rallumer, tout est là.

## Échanges à deux en ligne (phase 427, doc 537)

- [x] Agent, deux Flycast : Photon Drops, Heart Key, BLUE BARRIER, DARK FLOW passent d'un joueur à l'autre.
- [x] Décision : SEALED J-SWORD perdait à l'échange les victimes de la partie en cours. Corrigé en phase 429.

## Coupure pendant l'échange de Gallon (phase 428, doc 538)

- [x] Agent, Flycast : serveur arrêté au milieu de l'échange, avec et sans START.
- [x] Décision : pause ôtée de la boucle (phase 428b). Agent : trois échanges, treize coupures avec START, jamais d'entre-deux.
- [ ] **Console**, quête 9204 refaite (phase 428c) : un Monomate ou un Monofluid reçu sans pile dans le sac affiche x1, et encore après
  sauvegarde.
- [ ] **Console** : reposer la quête 9204 sur le serveur, puis un échange de 99 Photon Drops.

## SEALED J-SWORD posée au sol (phase 429, doc 539)

- [x] Agent, Flycast et serveur local : pose par le menu, reprise, repose, mort du porteur ; autres objets inchangés.
- [ ] **Console**, à deux : tuer quelques monstres avec l'épée, la poser, l'autre la ramasse et la garde après une sauvegarde.

## Table des fichiers réduite et liste de textures (phase 436, doc 556)

- [x] Agent, Flycast : titre, ville, banc de charge 343.
- [ ] **Console** : démarrer plusieurs fois, à froid et à chaud, et entrer en ville. Le jeu ne doit jamais rester dans le téléporteur.

## Ancienne sauvegarde, gains lus sur le disque (phase 437, doc 557)

- [x] Agent, Flycast : conversion d'une vraie fiche, matériaux exacts, rechargement.
- [ ] **Console** : CONTINUE avec une copie d'un ancien `PSO______SYS` (jamais la seule carte), puis comparer les matériaux.

## Règles GC mineures (phases 431 à 435, docs 551 à 555)

- [x] Agent, Flycast : Resta, Anti contre une paralysie, Shifta d'un HUmar, dix-sept techniques de suite.
- [ ] **Console**, hors ligne : critiques plus rares en Normal ; Resta plus faible ; Anti niveau 1 soigne le poison, pas la paralysie.
- [ ] **Console**, hors ligne avec des PNJ : Resta et Shifta ne touchent que les alliés proches (rayon 60).
- [ ] **Console**, hors ligne : Megid s'arrête au premier monstre ; elle traverse avec DARK BRIDGE ou une FOnewearl.
- [ ] **Console**, HUmar : Shifta et Deband grisées dans la palette ; elles reviennent sur une image faite avec `--regle-off 43`.
- [ ] **Console**, en ligne en Ultimate : presque plus d'invincibilité après un coup léger (règle 37).

## Objets au sol et mag en épisode 2 (phase 440, doc 572)

- [x] Agent, Flycast : objets posés, aller en ville et retour, joueur qui rejoint, ramassage ; hors ligne et à deux, deux épisodes.
- [ ] **Console**, épisode 2 : poser un objet, aller en ville par un Telepipe, revenir, le reprendre.
- [ ] **Console**, épisode 2, avec un mag qui réagit aux boss : son effet part parfois en entrant dans l'arène.

## Planchers hauts du Vaisseau (phase 441, doc 573)

- [x] Agent, Flycast : caisses et monstres du Vaisseau et de la Jungle, hors ligne et à deux ; contrôle en épisode 1.
- [ ] **Console**, Vaisseau, étage 4 : casser des caisses sur une passerelle haute ; les objets restent dessus et se ramassent.

## Butin et magasins de l'épisode 2 à deux (phase 438, doc 570)

- [x] Agent, Flycast : étages 1 à 11, monstres, caisses, rares, objets jetés, magasins ; B rejoint en cours de partie.
- [ ] **Console**, à deux en ligne, épisode 2 : l'un pose un objet, l'autre le ramasse ; rejoindre une partie où des objets sont déjà au sol.

## Épisode 2 en Ultimate à deux (phases 442 et 443, docs 574 et 575)

- [x] Agent, Flycast : quatre boss, ensemble et avec B qui arrive ; étages 4, 7, 10 et 11 ; butin et mémoire ; écrevisses de Barba Ray.
- [ ] **Console**, à deux, Ultimate, Barba Ray : les deux joueurs voient les mêmes écrevisses.
- [ ] **Console**, à deux, Ultimate, Olga Flow, forme 1 : l'onde de sabre tue-t-elle trop vite ? (doc 574 §4)

## Épisode 2 à trois et quatre (phase 370, doc 568)

- [x] Agent, Flycast : onze étages à quatre, étages 2, 7 et 10 à trois.
- [ ] **Consoles**, à trois ou quatre, Fonds marins (dernier étage) : un joueur rejoint pendant un combat ; son personnage s'affiche-t-il bien partout ?
- [ ] **Modem ou réseau lent**, à quatre : rejoindre une partie avancée ; monstres et objets sont-ils les mêmes pour tous ?

## Boss de l'épisode 2 à quatre (phase 371, doc 569)

- [x] Agent, Flycast : les quatre boss, arrivées en plein combat, chef éteint.
- [ ] **Consoles**, à trois ou quatre : vaincre chaque boss ; l'image ralentit-elle quand tous frappent ?

## Tampon des paquets à 40 Ko (phase 372, doc 577)

- [x] Agent, Flycast : carte 21 à quatre et à deux, arrivées en plein combat.
- [ ] **Consoles, avec un vrai modem** : rejoindre une partie en plein combat ; l'arrivant voit-il les mêmes monstres et les mêmes objets que les autres ?

## q494 en ligne (phase 373, doc 578)

- [x] Agent, Flycast : Jungle Est vidée à deux et à quatre, mémoire dans la règle.
- [ ] La quête jouée en entier à plusieurs : minuterie, points, récompense, fin ; un joueur qui quitte en route.

## Boss à quatre, restes (phase 374, doc 580)

- [x] Agent, Flycast : joueur ou chef tué puis revenu, arrivées en forme 2 d'Olga Flow, volume du TA.
- [ ] **Consoles** : mourir chez un boss à plusieurs, rentrer en ville, revenir ; le combat reprend-il au bon point ?

## Merikle et Mericus (phase 376, doc 581)

- [x] Agent : trois espèces d'accord entre le jeu et le serveur, client GameCube et V2.5.

## Quêtes GC servies en ligne (phases 451 à 453, docs 591 à 593)

- [x] Agent, Flycast : 24 quêtes servies (q9000 + n), 21 passent le banc à un joueur, q201, q421 et q436 à deux (doc 593).
- [ ] **Console** : une quête du Labo servie en ligne (ex. q431) jouée jusqu'au bout : drapeau de fin et mésètas au guichet.
- [ ] **Console** : q222 avec une sauvegarde qui a avancé dans l'épisode 2 (drapeau 0x52) ; la quête démarre-t-elle ?
- [ ] **Console** : q216 et q239 finies à la loyale ; la fin se passe-t-elle sans écran noir ?

## Rares par classe, plusieurs par monstre (phases 460 et 462, docs 600 et 602)

- [ ] **Serveur** : nouveau binaire de newserv **et** tables de la nouvelle image (`newserv_export.py`, puis `--verifier-tables`) avant de jouer en ligne.
- [ ] **Console**, Ultimate : jouer un HUmar Skyly, un RAmar Purplenum ou un FOmarl Pinkal ; les armes trouvées servent-elles à la classe ?
- [ ] **Console** : le butin rare tombe-t-il trop, assez, ou pas assez ? Réglage : `ext/rares462/taux.json`.

## Rares répartis sur plusieurs monstres (phase 481, doc 627)

- [ ] **Serveur** : réexporter les tables avec l'image (`newserv_export.py`, puis `--verifier-tables`). Binaire inchangé.
- [ ] **Console** : les rares sont-ils encore trop rares ? Un seul nombre à changer, « multiplicateur des rares » dans `ext/rares462/taux.json` ; exemples à x2 et x5 au
      doc 627, § 4.

## Butin tiré par le serveur, épisode 2 (phase 445, doc 579)

- [x] Agent, Flycast, à deux : étages 3, 4, 7, 8, 10, 11 et Olga Flow en `shared` ; 7, 10, 11 et Olga Flow en `duplicate`.
- [ ] **Console**, serveur corrigé, `$dropmode shared`, Fonds marins et Olga Flow : du butin tombe et se ramasse.

## Terminaux de q424 et q429, Gi Gue (phase 377, doc 583)

- [x] Agent, Flycast : terminaux muets essayés après correction, les deux quêtes finies.
- [ ] Console réelle : q429, étage 4, les terminaux ne font rien.
- [x] Agent, Flycast : menu des quêtes servies selon l'épisode de la partie (phase 454, doc 594).
- [ ] **Console** : partie épisode 1 puis épisode 2 au guichet ; les quêtes du Labo seulement dans la seconde ?
- [x] Agent, Flycast et Dolphin : q222, q216, q239 réussies au banc ; causes au banc, pas au jeu (phase 455, doc 595).
- [ ] **Console** : q239 jouée : la scène de la Montagne mène-t-elle d'elle-même à la Côte de nuit ?
- [x] Agent, Flycast : 7 quêtes D servies réussies à un joueur (phase 456, doc 596).
- [ ] **Console** : partie de l'épisode 1 en ligne à deux ; B rejoint-il sans couper A (doc 596 §6) ?
- [ ] **Console** : q219 « Gallon's Shop » servie, à deux ; le drapeau 0x213 (fin de 5-1) est-il posé ?
- [x] Agent, Flycast : q000 et q502 servies réussies à un joueur, PNJ du Labo remplacés (phase 457, doc 604).
- [ ] **Console** : q210 servie ; le PNJ de la salle 70 donne-t-il son cadeau ?

## Quêtes joignables (phase 378, doc 584)

- [x] Agent, Flycast : 15 quêtes rejointes en cours à deux ; q201, q421, q061, q435 et q432 à quatre.
- [ ] **Console**, serveur à jour : rejoindre q421 en cours, puis la finir à deux.

## Quêtes à deux (phase 458, doc 606)

- [x] Agent, Flycast : q125, q147, q237, q000, q502 et q219 réussies à deux ; q082 et q295 absentes du menu à deux.
- [ ] **Console**, serveur à jour : q141 à deux, parler au guichetier après le rapport du Principal (atteint-on la guichetière ?).

## Terminaux des quêtes du Labo (phase 379, doc 585)

- [x] Agent, Flycast : 57 terminaux ouverts dans 15 quêtes ; « Disconnect VR link » dans 8.
- [ ] **Console** : q421 (5-1), lire le terminal du départ deux fois, puis « Disconnect VR link » après quelques monstres vaincus, et finir la quête.
- [ ] **Console** : q425 (5-5), battre Barba Ray, puis lire le terminal de l'arène.

## Épisode 2 à quatre en Ultimate (phase 444, doc 576)

- [ ] **Console** : changer d'étage **juste après** être apparu (moins d'un tiers de seconde ; en ligne et hors ligne). Le joueur reste-t-il
      invisible et sans action à l'arrivée ? Dans Flycast, oui, 3 fois sur 3 quand l'essai force ce départ. C'est un défaut du jeu
      d'origine, laissé tel quel. Changer encore d'étage devrait le réparer (déduit du code, pas essayé).

## Sortie de quête F8EA (phase 465, doc 609)

- [x] Agent, Flycast : q141 à deux (fin du script), q222, q220, q295, q438, q219 ; quête du Labo hors ligne inchangée.
- [ ] **Console**, à deux : q141, parler à la guichetière à la fin (« Great job »). Celui qui parle revient en ville hors quête, sans
      écran noir ; l'autre reste dans la quête.

## Gouvernement de l'épisode 1 en ligne (phase 467, doc 611)

- [x] Agent, Flycast : q181 à q186 et q188 finies à un joueur ; q183 et q186 à deux.
- [ ] **Console** : q186 « 4-2 Buried Relics », à un joueur, jusqu'au guichet ; mésètas reçus.

## Quêtes aux opcodes du GC (phase 446, doc 612)

- [x] Agent, Flycast : bouton X de q235, affiches de q211, feux d'artifice de q229 (à une et deux consoles), arènes de q230.
- [ ] **Console**, serveur à jour : q229, sur la plage, taper « pop » au clavier ; le feu d'artifice part et l'autre joueur le voit.
- [ ] **Console** : q235, prendre le champ de protection, X le lance, puis X redevient l'attaque.
- [ ] **Console** : q230 seul, jusqu'au bout (histoire avec compagnons, Barba Ray et Gol Dragon) : jamais jouée en entier par l'agent.

## Gouvernement 2-1 (phase 468, doc 613)

- [x] Agent, Flycast : q180 « 2-1 Infernal Cavern » finie à un joueur.
- [ ] **Console** : q180 à un joueur jusqu'au guichet ; mésètas reçus.
- [x] Agent, Flycast : q504 « To the Deepest Blue -MA4 Venue- » et q501 « Maximum Attack E: VR » finies à un joueur (phase 469).
- [ ] **Console** : q501 à un joueur, combats de Barba Ray et du Gol Dragon ; q504, PNJ des Fonds marins visibles et qui parlent.

## Fonds marins bas _02 et q497 à q500 (phase 381, doc 608)

- [ ] **Console, q497 à q500** (phase 381) : départ au terminal, chrono, Fonds marins bas `_02`, terminal de la fin, tickets.
- [ ] **Console, q502 et q494** : Gibbles, Mericarol et Gi Gue à la CCA (étage 5) et à la Jungle Nord (étage 6) : allure, sons, fluidité.

## Défauts des quêtes GC déjà servies (phase 447, doc 614)

- [x] Agent, Flycast : à deux, B part de sa propre place et bouge (32 quêtes) ; Morfos de q235 à l'étage 10, 158 monstres sur 158.
- [ ] **Console, q235, q087, q494 ou q502, étage 10** (image avec la 447) : Morfos présents aux Fonds marins hauts ; allure, sons, fluidité.
- [ ] **Console, à deux** : q220 ou une quête du Labo ; chacun part à sa place et bouge librement.
- [ ] **Console, q219, q237, q239 ou q494** : particules de quête visibles (feux, fumées).
- [ ] **Console, q502, étage 10** : deux Recobox dans le mur de la grande salle ; le sabre ne les touche pas (règle du GC), un pistolet ou une technique doit les détruire.
- [ ] **Console, en ligne plus de 92 minutes** depuis l'allumage : noter si la connexion tient (doc 614 §6 ; sous Flycast, coupure à 91 min 37 s).

## PNJ à modèle de q207 et q127 (phase 448, doc 615)

- [x] Agent, Flycast : q127 et q207 finies à une console ; 25 PNJ de q127 et pâtissières de q207 vus en photo.
- [ ] **Console, q127 « Sugoroku »** (image avec la 448) : parler aux Rappies, Booma, loups et au Hildebear de la Forêt 2 ; un PNJ invisible est normal.
- [ ] **Console, q207 « Pioneer Halloween »** : pâtissières au Labo et aux étages 7 et 9 ; clés de l'étage 8 ; fluidité à l'étage 7.

## Tampon des noms de textures (phase 449a, doc 532 §9)

- [x] Agent, Flycast : menu d'objets « Items » de nouveau bien titré ; écrans de titre, de mode, d'épisode et de difficulté inchangés ; rais de lumière présents.
- [ ] **Console, image avec la 449a** : Gallon's Shop, liste des objets du sac, le titre est « Items » ; écran titre et menus normaux.

## Voiles de couleur des quêtes (phase 449, doc 621)

- [x] Agent, Flycast : voiles vus, teintes du GC ; q230, q232 et q494 finies à une console avec trois PNJ ; TA 0,848 au plus.
- [ ] **Console, q232** (image et fichiers servis de la 449 ensemble) : Labo de nuit au départ, éclairs blancs, étage 16 ; texte et carte lisibles.
- [ ] **Console, q230** : fondus noirs du prologue, alarme rouge. **q494** : éclairs aux étages 2, 3, 5 et 7.
- [ ] **Console, à deux** : les voiles de q232 apparaissent-ils chez les deux joueurs ?

## Rang S : menu de prix et KNUCKLE (phase 476, doc 623)

- [x] Agent, Flycast : étape 9 du Défi en solo jusqu'au prix (états forcés), KNUCKLE puis AXE reçus ; KNUCKLE à mains nues, dégâts du GC.
- [ ] **Console, KNUCKLE équipé** (image avec la 476) : poings et pieds, étincelle à l'impact, aucune arme en main ; attaque spéciale.
- [ ] **Console, en ligne** : gagner le Défi de l'épisode 1 en rang S ; le menu finit par J-CUTTER, SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE.

## Progression des quêtes en ligne (phase 482, doc 628)

- [x] Agent, Flycast, compte normal : q9422 cachée tant que q9421 n'est pas finie, visible ensuite (condition d'essai F_0213).
- [ ] **Console, en ligne puis hors ligne** : finir une quête en ligne, jouer hors ligne, se reconnecter ; vérifier que la progression
  hors ligne n'est pas effacée par le chargement automatique du serveur (doc 628 §4, risque 1).


## Image de diagnostic, sur la vraie console (phase 485)

Image : `scratch/p485/diag-i5/gdi/disc.gdi/`. Lecture des lignes : `FICHE.md`, dans le même dossier.
- [ ] La ville de l'épisode 2 se charge-t-elle jusqu'au bout ?
- [ ] Le texte de chargement est-il lisible ?
- [ ] En cas de gel : attendre 5 secondes, puis photo de l'écran.

## Chaînes du Gouvernement en ligne (phase 483, doc 629)

- [x] Agent, Flycast, compte normal : 5-1 à 5-3 s'ouvrent l'une après l'autre ; fins dans la fiche ; reconnexion en OU ; hors ligne ;
  à deux, quête cachée si l'invité ne l'a pas ouverte ; q9073 ne marque plus q608 (`tests/jeu/chaine483.py`).
- [ ] **Console, en ligne puis hors ligne** : finir 5-1 en ligne, sauver, jouer hors ligne au Labo (5-2 doit être ouverte), se
  reconnecter : 5-2 et ce qui a été fait hors ligne restent ouverts en ligne.
- [ ] **Console** : jouer q9073 en ligne, puis le guichet hors ligne : q608 n’y est pas marquée faite.
- [x] Agent, Flycast : chaîne Ep1 du GC, q9180 puis q9181 ouvrent la case suivante (étape 6).
- [ ] **Console** : en ligne, après 1-3, finir q9180 (2-1 du GC) : q9181 et la native 2-2 s’ouvrent.

## Butin de l'épisode 2 en jeu libre (phase 487, doc 633)

- [x] Agent, Flycast strict : monstres tués et caisses cassées aux étages 1 à 9, hors ligne ; 1, 3 et 6 en ligne.
- [ ] **Console, image avec la 487**, jeu libre de l'épisode 2 : tuer des monstres et casser des caisses au Temple, ramasser les objets.

## PNJ équipiers et quêtes (phase 491, doc 637)

- [x] Agent, Flycast strict : ExpShare (80 %) en jeu libre et en quête ; conflits de places hors ligne.
- [ ] **Console** : un PNJ recruté achève seul un monstre ; le joueur reçoit 80 % de l'EXP.

## Partie en ligne coupée (phase 493, doc 639)

- [x] Agent, Flycast strict : console éteinte ou serveur coupé en Forêt 1, avec et sans le patch du serveur ; sac et mésètas gardés.
- [ ] **Console, image avec la 493** : en ligne, entrer dans une partie, éteindre la console, se reconnecter : objets non portés et mésètas sont là.

## PNJ équipiers : places réservées aux PNJ des quêtes (phase 492, doc 638)

- [x] Agent, Flycast strict : recrues sur les places libres en quête hors ligne (QUEST01, 04, 05, 08, 23) et en ligne (q602) ;
  « The team is full for this quest. » ; mémoire et TA avec 1 joueur + 3 PNJ.
- [ ] **Console, hors ligne** : lancer « Magnitude of Metal », aller au guichet pendant la quête, recruter : la recrue arrive,
  ELENOR et DACCI restent ; un second essai répond « The team is full for this quest. ».
- [ ] **Console, en ligne** : prendre une quête avec un PNJ parlant, recruter au guichet ; pas de plantage en lui parlant.

## Attributs des monstres et confusion (phase 498, doc 644)

- [x] Agent, Flycast strict : Olga Flow hors ligne, première forme Dark, mines de la seconde Dark.
- [ ] **Console, image i9** : Olga Flow, première forme : la fenêtre de cible affiche « Attribute:Dark ».
- [ ] **Console** : Barba Ray, un Pig Ray visé affiche « Attribute:A.Beast ».
- [ ] **Console** : une technique ou une arme de confusion sur un Gi Gue, un Gibbles ou un Merikle : aucun effet.


## PNJ du guichet : équipement et techniques selon le niveau, douze PNJ (phase 499, doc 645)

- [x] Agent, Flycast strict : les 12 recrutés hors ligne au niveau 5 (Normal) et 200 (Ultimate) ; arme, armure, bouclier et techniques
  relus en mémoire ; combat court en Forêt 1 avec CASEAL, MARL et FOMAR ; mémoire et TA.
- [ ] **Console, image i10-final** : au guichet, la liste montre 12 PNJ ; la fiche de CASEAL, MARL et FOMAR donne leur classe.
- [ ] **Console** : recruter CASEAL, MARL et FOMAR ; ils ont l'apparence GC en ville et en Forêt 1, se battent, MARL soigne (Resta).
- [ ] **Console, en ligne** : recruter FOMAR au guichet (le serveur reçoit `$npc 57`) ; il arrive, ses techniques sont à son niveau.
- [ ] **Console, personnage de haut niveau** : ASH recruté porte une arme, une armure et un bouclier de son niveau (menu du PNJ
  invisible : le voir aux dégâts et à l'arme tenue).

## Fiches de PNJ des quêtes (phase 501, doc 647)

- [ ] **Console, image avec la phase 501, hors ligne** : accepter « Soul of Steel » (guilde, épisode 1) : la ville de la quête se charge, sans gel.
- [ ] **Console** : jouer « Seat of the Heart » (guichet du Labo, épisode 2) jusqu'à l'arrivée d'un PNJ équipier : pas de gel. Le début seul ne
  prouve rien : la quête démarrait déjà.

## Gel dans la quête 5-1, sac ouvert sous paralysie (phase 500, doc 646)

- [x] Agent, Flycast strict : scène rejouée 131 fois, gel non reproduit.
- [ ] **Console** : même quête **sans le Bitlink**, plusieurs parties. Noter si le gel revient.
- [ ] **Console** : même quête avec une carte mémoire Sega à la place du VMU Pro.
- [ ] **Console** : si le gel revient, noter s'il reste un bourdonnement ou un silence, et prendre l'écran en photo.

## Musique dans les quêtes de l'épisode 2 (phase 505, doc 651)

- [x] Agent, Flycast strict avec le son : q9421, q9423, q9430, q9436, q9494, q9239, jeu libre des deux épisodes, retour en ville.
- [ ] **Console, image avec la phase 505, en ligne** : quête 5-1, étage 1 : la musique du Temple joue, sans coupure, et celle de la ville revient au retour.
- [ ] **Console** : quête 8-1 : la musique des Fonds marins joue aux deux étages.
