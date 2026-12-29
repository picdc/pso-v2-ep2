# 614 — Défauts des quêtes GC déjà servies (phase 447)

_2026-12-28. Outils, et 32 octets d'extension (§3). Suite des docs [596](596-quetes-d.md) et [612](612-opcodes-gc.md)._

## 1. Joueur local et particules

Avant, ces quêtes figeaient le joueur local à 0 : à plusieurs, la console B prenait la place de départ de A. Le numéro est maintenant lu
à l'exécution.

- `quest216.LIVE_ONLY` : seules les règles du joueur local s'ajoutent. La quête garde ses propres sauvegardes de registres.
- `quest216.FPARTICLE` : particules gardées, par l’opcode F8F1 (phase 446).
- `quest452.exit_from_image` : pour une quête déjà dans l'image, la chaîne doit d'abord refaire le script de l'image à l'octet,
  affiches du Labo comprises. Sinon, refus.

Fichiers servis changés (sur 53 quêtes, 0 erreur) :

| Fichier | Quêtes | Pourquoi |
|---|---|---|
| `.bind` (script) | q082, q124, q141, q182, q184, q186, q201, q210, q216, q219, q220, q222, q237, q239, q295, q421 à q438, q494 | joueur local, particules |
| `.datd` (placements) | q211, q235 | monstres retrouvés (§2) |

**Attention** : q219, q222, q237, q239 et q494 se servent de F8F1. Elles demandent l'image de la phase 446. Les autres n'utilisent que
des opcodes déjà présents.

## 2. Monstres retirés à tort

`enemy154b.settle` retirait un monstre s'il ne trouvait pas de sol **sous** lui. Deux cas étaient faux :

- monstre écrit un peu sous le sol : le sol est cherché jusqu'à 15 unités au-dessus, le monstre est posé dessus ;
- Gi Gue (0xDA) qui arrive du ciel (paramètre 1 ≥ 1) : il n'a pas besoin de sol, il est gardé.

| Quête | Étage | Retrouvés | Fichier |
|---|---|---|---|
| q211 | 6, salle 15, vagues 3 et 4 | 2 Gi Gue | servi |
| q494 | 6 | 2 | disque, `VR494_J.DAT`, +144 octets |
| q438 | 11 | 4 | disque, `LABO438_J.DAT`, +288 octets |
| q235 | 10, salle 70 | 1 Morfos, écrit 6 sous le sol | servi |

Le nouveau chemin ne sert que là où l'outil refusait avant. Placements du jeu libre : identiques à l'octet (images i446f et i447a comparées).

**q235, étage 10, salle 71** : huit fiches ne sortent jamais. Le `.dat` du GC n'a aucun évènement pour les vagues 3 et 4 de cette salle :
l'évènement 7112 nomme la salle 70. Le GC fait donc pareil ; rien n'est changé.

## 3. Morfos jamais créés aux Fonds marins hauts

- Vu au banc : q235, étage 10, 138 morts sur 158. Les 20 restants étaient **tous** des Morfos (0xDE), jamais sortis.
- Cause : `ext/zone231` ne chargeait le Morfos que sur les cartes du bas (variantes 21, 22 et 29). Sans modèle, la création rend 0 sans
  rien dire. Au GC, la zone 0x1C (cartes du haut) charge et crée le Morfos (tables 804990E8 et 80499BD8).
- Remède : la règle de la phase 381 (doc [608](608-seabed-bas-02.md) §4). En quête de l'épisode 2, le Morfos est chargé si un placement
  de l'étage l'emploie. `ext167_quest_uses` (ext/zone167) devient visible. **32 octets** (454 048 → 454 080), bss inchangée.
- Jeu libre inchangé : `test_zone231.Chargement` essaie les 30 variantes, avec un étage qui place des Morfos.

| Quête | Étage | Variante | Morfos placés |
|---|---|---|---:|
| q235 | 10 | 28 | 23, dont 3 en salle 71 que rien n'appelle |
| q087 | 10 | 19 | 23 |
| q494 | 10 | 19 | 5 |
| q502 | 10 | 20 | 9 |

## 4. Quêtes notées « ratées » par le banc, sans défaut de la quête

- **q141 à deux** : le guichet ne donne rien (docs [606](606-quetes-a-deux.md) §4 et 608). Même résultat avec l'ancien script.
- **q210** : une scène au Labo, qui se finit pendant les textes et ramène en ville. Même résultat avec l'ancien script.
- **q222 à deux** : la quête n'est proposée qu'à un joueur seul (`AvailableIf` du GC, gardé dans le fichier servi). Son script crée Elly
  dans la place du second. Le banc passait outre cette condition ; il refuse maintenant.
- q124, q082 et q295 : elles aussi à un joueur seul. Lire le joueur local y est sans effet visible.

## 5. Essais (Flycast, image i447b, 454 080 octets d'extension)

**Suite complète** : 1 486 tests, 0 échec, 17 sautés (8f60199 ; ensuite, un banc et des docs seulement). Service : 59 quêtes, 0 erreur ; 45 fichiers diffèrent de ceux de master (§1, §2).

**À deux consoles** : 33 quêtes, toutes réussies au banc, q141, q210 et q222 mises à part (§4). La plupart sur l'image i446f ; q182, q235, q421 et q494
sur i447b. B part de sa propre place et bouge. Exceptions, comme au GC : q124
donne la même place à tous ; q237, étage 6, n'a aucune place de départ dans le `.dat`. q222 seule : réussie. 0 refus, pire tas 117 152.
À q220, étage 6, B arrivait à 250 unités de sa place ; il est maintenant dessus.

**Un joueur et 3 PNJ** (règle : creux ≥ 65 536, 0 refus, TA < 0,9) :

| Quête, étage | Monstres vaincus | Creux du tas | Refus | TA au plus |
|---|---|---:|---:|---:|
| q235, 10 | 158 sur 158, Morfos compris | 327 552 | 0 | 0,612 |
| q087, 10 | 80 sur 81 (reste une Recobox) | 170 624 | 0 | 0,768 |
| q502, 10 | 104 sur 121 | 216 064 | 0 | 0,615 |
| q494, 10 | 108 sur 143, essai interrompu | 139 840 | 0 | 0,582 |
| q438, 11 | 89 sur 97, essai interrompu | 221 856 | 0 | 0,478 |
| q494, 6 | 56 sur 62 | 125 568 | 0 | 0,645 |
| q211, 6 | 59 sur 62 | 131 264 | 0 | 0,649 |

q494 (étage 10) et q438 : premiers essais coupés après 91 minutes de jeu, cause au §6.
q438 : les quatre monstres retrouvés (salles 70 et 71) sortent et meurent ; les 23 monstres de ces deux salles sont vaincus.
q211 : les deux Gi Gue retrouvés sortent et meurent (salle 15, vagues 3 et 4). Les trois absents sont la vague 2 de la salle 11 : le banc
n'atteignait pas le Gi Gue de la vague 1, puis le joueur a changé d'étage.
q494, étage 6 : mêmes placements que q211. Le premier Gi Gue retrouvé sort ; la vague du second n'a pas été atteinte.
q502 : deux Recobox de la salle 20 (vague 2) restent debout et retiennent 15 monstres. Le fichier du GC les pose dans le mur, 5 unités après le bord
du sol. Sans sol dessous, la règle du GC les met hors de portée du corps à corps (drapeau lu en jeu : elles seules, sur onze) : il faut une arme à distance ou une technique. Le banc n'a
qu'un sabre. Rien n'est changé.
**Suite (phase 478, doc 624)** : vérifié au GameCube, même règle. Avec une technique, q502 étage 10 se finit (121 sur 121) et q087 étage 10 aussi (81 sur 81).
**Aucun essai sur console.**

## 6. Coupure après 91 minutes de jeu (vue sous Flycast)

Le serveur coupait la console (« Idle timeout ») environ 91 minutes après son démarrage, quel que soit l'étage. Vu quatre fois : deux en
phase 444, deux ici. Le banc lisait alors des listes de monstres vides.

- La minuterie 0 de la SH4 compte à 781 250 Hz sur 32 bits. Elle fait un tour en 5 497,6 s, soit 91 min 37 s.
- La bibliothèque modem en tire une horloge à 10 ms (`_osifGet10msCount`, 8C3EDC74). À chaque tour, elle ajoute la constante de `8C3EDD24` :
  515 396, alors qu'un tour vaut 549 756. L'horloge recule de 343 s, les délais du réseau se bloquent et la console se tait.
- La constante est celle du disque d'origine. Ni l'extension, ni les quêtes ne sont en cause.

Preuve en cinq minutes (`scratch/p447/minuterie2.py`) : la minuterie est avancée dès le chargement, avant le réseau, et fait son tour en pleine
partie, joueur immobile. Les deux essais ne diffèrent que par la constante.

| Constante | Horloge avant, après le tour | Réponses au serveur après le tour |
|---|---|---|
| 515 396 (disque) | 549 226, 515 670 | aucune ; coupée après une minute |
| 549 756 | 549 614, 550 418 | une toutes les 30 s ; pas de coupure en deux minutes |

Un premier essai avançait la minuterie en pleine connexion : le saut coupait la console dans les deux cas. Écarté.

**Sur vraie console, rien n'est vérifié, et le défaut peut venir de l'émulation** : en 2001, on jouait des heures en ligne. L'essai est dans
`docs/TODO-essais.md`.

Décision de l'utilisateur (2026-12-29) : ne pas toucher l'image. La correction est réservée aux bancs, en mémoire :
`enligne.horloge_modem`, appelée par `enligne.connexion`.
