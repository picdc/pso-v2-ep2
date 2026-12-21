# Deldepth (phase 214)

Type GC 0xDB, `TObjEneDelDepth` (vtable 804E94E8, ctor 80314D9C, fabrique 80314FC0) et sa mine `TObjEneDelDepthBomb`
(vtable 804E93AC). Réécriture DC : `ext/enemy214/deldepth.cpp`. Aucun code GC recopié.

Deldepth est un clone du Pofuilly Slime : même table de 15 états, même animateur à deux modèles, mêmes formules.
La classe DC prouvée `TObjEneSlimeOne` (`decomp/tests/mwshc/units/TObjEneSlimeOne.cpp`, `slime_anim.cpp`) a servi
de modèle pour les appels du jeu, et de juge pour chaque point incertain.

Mesuré : étude de la phase (lecture du code GC, octets du DOL), compilation, liaison, essai qemu avec bouchons.
Pas essayé dans le jeu : l'intégration dans la carte des Fonds marins est faite ailleurs.

## Branchement

- `{ 0xDB, ext214_deldepth_create, 250000.0f, 0 }` et `{ ext214_deldepth_load_assets, ext214_deldepth_release_assets }`.
- Aucun enfant dans la fiche. Une mine par attaque « mine ».
- `core.json` plus une source : `gc_none.cpp` (sans GC) ou `gc_data214.cpp` (`tools/dc/enemy214.py --data`).
- Fichier `/PSO/ZONE214_DELD.BML` absent : le chargement libère le modèle, la fabrique rend 0.
- Objet 0x3F8 octets (parent `TObjEnemy`, contrôleur `TObjControl`) ; mine 0x3B4 (parent `TObjEnemy`).

## Paramètres de la fiche

| Champ | Usage |
|---|---|
| param1 | vitesse horizontale de la mine = p1 + 0,6, au moins 0 (recalculée en mode édition) |
| param2 à param7, `num_children` | non lus |

## États

| N° | Rôle | Forme |
|---|---|---|
| 0 | caché sous le sol ; cherche un joueur à 200 toutes les 15 à 29 images ; après 5 échecs, revient au point de la fiche | — |
| 1 | émersion, 30 images ; puis nage (joueur à 200) ou plongée | disque |
| 2 | plongée, 90 images, puis caché | disque |
| 3 | nage vers le joueur : 70 à 100 unités, glissement le long des murs, refus des sols 0xE0 ; contact une image sur cinq | disque |
| 4, 5 | disque -> corps, corps -> disque (20 images à 0,6 : 33 images) ; invincible | les deux |
| 6 | rotation et recherche (162,5 unités, 40° devant) | corps |
| 7 | toupie sous confusion, puis Barta / Megid | corps |
| 8 | visée, puis **45 % Barta / Megid, 55 % mine** | corps |
| 9 | Barta (Megid en Ultime) à l'image 12, 30 images | corps |
| 10 | mine à l'image 8, 30 images | corps |
| 11 | attaque ratée | corps |
| 12 | recul : corps -> motion puis 5 ; disque -> 16 images puis fin de nage | les deux |
| 13 | mort : motion (34 / 32 images), son, fondu de 5 images, messages, `TDeadSpot_Dark` | les deux |
| 14 | chute balistique du Slime : aucun appel n'y mène au GC, non porté | — |

Contact de nage : pour chaque joueur de cette console touché, slots DC 22 (`find_hit_sphere`, 1), 24
(`take_physical_damage`, 1) et 27 (`apply_knockback`, 5) ; slots GC 18, 20, 23.

Mine : chute de 0,05 par image, explose au sol, sans sol, après 200 unités de parcours ou après 335 images. Explosion :
Ra Barta du propriétaire (`TTecRaBarta_create_cast`), sans dégâts propres. Ombre : celle de la bombe d'eau du Slime DC.

## Combat (BattleParamEntry_lab.dat, indice 0x30)

| | Normal | Hard | Very Hard | Ultime |
|---|---|---|---|---|
| ATP / PV / DFP / ATA | 150 / 270 / 75 / 80 | 500 / 749 / 191 / 158 | 838 / 1128 / 336 / 217 | 1450 / 2175 / 659 / 260 |
| EXP | 24 | 75 | 133 | 370 |
| Nage (accélération / plafond) | 3 / 5 | 3 / 5 | 4 / 8 | 5 / 10 |
| Niveau des techniques | 3 | 6 | 9 | 12 |
| Rotation (état 6) | 0x800 | 0x800 | 0x800 | 0x800 |

L'indice 0x30 est pris au DC par le Pofuilly Slime. Comme au lot A de la phase 184, la table GC est générée dans
`gc_data214.cpp` (entrée propre au module). Le repli sans table (`gc_none.cpp`) prend l'entrée DC du Pofuilly Slime
pour stats, attaque et résistance. Son mouvement DC est la puissance de la bombe d'eau (100 à 1300), inutilisable
comme vitesse : le repli prend les constantes du Slime DC (0,25 ; 2,5 ; 0x400) et le niveau GC (3 + 3 × difficulté).

## Modèle, coût

Modèle complet (`gsl_seabed01.gsl`, `bm_ene_del_depth.bml`), jamais la version low. 3 modèles, 12 motions, dans l'ordre
du BML GC ; les noms du BML DC sont ceux du descripteur de la classe (vérifié par l'outil).

| | Fichier | Tas | VRAM |
|---|---|---|---|
| complet, clés gardées (retenu) | 91 008 | 79 572 (modèles 24 012, motions 55 560) | 51 280 |
| complet, clés réduites (`--keys 0x80,0.05`) | 83 392 | 62 276 (clés 2 964 -> 1 883) | 51 280 |

Coût sur le tas dans une zone (mesuré par `--data`) :

- modèle : **80 660 octets**, une fois par zone (`TBinModel` 0x440 + entrées) ;
- par Deldepth : **3 036 octets** (objet 0x3F8, contrôleur 0x24, animateur 0x2C, sphère 0x2C, deux mines de 0x3B4 au
  plus en vol) ;
- code : 12 544 octets + 768 de bss sans tables, 13 184 avec ; dans la zone d'extension (8CF80000), pas sur le tas.

Exemple : 4 Deldepth = 80 660 + 4 × 3 036 = **92 804 octets** de tas, sous les 115 Ko de sa part des 230 Ko des
Fonds marins. Les clés réduites ne sont pas nécessaires (gain : 17 296 octets).

Durées des motions (images, mesurées) : changea / changeb du corps et du disque 20, attaque 30, attaque 2 20, recul du
corps 18, mort du corps 20, attente 20 ; disque : recul 10, mort 15, nage 10.

## Sons

Ligne `@se214` : GC 0x4003A820 (transformation), 0x4003A822 (retour à la nage), 0x4003A321 (recul, fin de la mort),
0x4003A81D (mine). Par défaut, la classe joue les sons du Pofuilly Slime DC aux mêmes places : 0x3001D, rien,
0x3001A, 0x3001B, 0x30018 (banque 3 de la zone). Avec `SE_BASE` défini (`include/deldepth.h`), les quatre sons GC à
`SE_BASE + 0..3` : à convertir dans la banque de la zone par l'intégration (non fait par l'outil).

Particules : aucune au GC (le Slime DC en lance à presque chaque état) ; aucune ici.

## Choix (point incertain -> le plus proche du DC)

1. Parent `TObjEnemy` pour la mine (GC `TObjAction`), comme la bombe d'eau du Slime DC.
2. Point de départ de la mine : celui de la bombe d'eau DC, pos + (15 sin, 20, 15 cos). Le GC capture le nœud 23
   (supposé) de la motion à l'image 8.
3. Pose au sol (GC 803146DC) : sonde verticale comme le Slime DC. Le GC sonde en x + 15 cos + 15 sin (les deux
   termes sur x) : défaut d'origine absent du DC, non repris.
4. Glissement le long du mur : le GC écrit l'angle de la tangente dans la phase de l'onde de nage : défaut d'origine
   absent du DC, non repris.
5. Drapeaux de sphère : GC décalés d'un rang (bits 0 et 1 gardés), ce qui redonne exactement les trois valeurs du
   Slime DC (0x14001AD0, 0x14000A50, 0x14000050) ; nage : 0x500 -> 0xA00. Sphère 0x8003 -> 0x10003.
6. Masques de collision : `csnVector` 0x88E0 -> 0x400008E0 (bit 0x8000 -> 0x40000000, `tools/convert/maps.py`) ;
   0x16EF, 0xE0 et 0x4000 inchangés.
7. Compteur « une image sur cinq » : `frame_counter` DC (8C428D44).
8. Megid si `difficulty` vaut 3 (GC 805D1790 = 3).
9. Niveaux de technique passés par `clamp_technique_level` (convention DC ; sans effet pour 3 à 12).
10. Sons : ceux du Slime DC par défaut (voir plus haut).
11. Objet rare : indice GC 0x47 (tables Ep2 de la phase 202, comme 0x48 au Delbiter).
12. Attribut Dark (GC +0x2E4 |= 8 -> DC +0x2BC |= 8).
13. Normale de l'ombre : prise au relevé du sol toutes les cinq images (le DC lit +0x170) ; (0, 1, 0) au départ.
14. Disque et double : `njCnkSimpleDrawMotion`, comme les animations doubles du Slime DC.
15. Repli de combat sans table : voir « Combat ».

## Défauts d'origine gardés (présents aussi au DC)

- Visée (état 8) : le test « |v| > 50 » porte sur un pas de 0,2 et ne joue jamais ; seul le tirage compte.
- Animateur : le bit 0x1000 (relance) est lu sur l'ancienne demande, jamais posé ; « durée − 1 » des animations
  doubles gardée au premier passage. Sans effet ici : changea et changeb ont 20 images.
- Transformations : minuteries 8 et 20 posées, jamais relues. L'état 5 repose l'invincibilité à sa fin : Deldepth
  nage invincible jusqu'à la sortie suivante.

## Écarts au GC

- Passe de reflet (80314878, bit 0x20 de 80516F34) et global 805D282A : sans équivalent DC, non portés.
- 802D6974 (ids 0x47 / 0x48) : rôle inconnu, non porté.
- État 14 : non porté (inatteignable au GC).
- Mode édition : rien n'est dessiné (comme au GC).

## Supposé

- Sens de 0x4000000 (invincible, comme au DC) et des slots de contact 22 / 24 / 27.
- Rendu à l'écran : motions du disque en `njCnkSimpleDrawMotion`, ombre, teinte.
- En ligne : la classe n'envoie rien de plus que le Slime. Non essayé.

## Essais

- `python3 -I tools/dc/enemy214.py --selftest DIR` : 40/40 cas sous qemu-sh4 (création, chaque état, émersion et
  plongée, nage, Barta / Megid, mine : lancement, trajectoire, explosion au sol, à 200, à 335 images, sans sol ;
  recul, mort, rendu, libération, repli sans fichier).
- `--data DIR --gc-files disc/extract/files` : BML DC 91 008 octets, `gc_data214.cpp` (164 mots).
- `--link DIR` : 12 544 octets sans tables, 13 184 avec, plus 768 de bss.
- `python3 tests/run.py test_enemy214` : 4 tests.

## Correction après l'essai Flycast (phase 215)

Dans les Fonds marins, Deldepth restait sur place en nage : les masques de collision GC convertis (murs 0x88E0 → 0x400008E0,
sol 0x16EF, sol interdit 0xE0) refusaient chaque pas. Le pas de nage suit maintenant la règle du Slime DC (8C100470) :
sol trouvé par `entity_find_floor`, et `csnLookAt` libre entre l'ancienne place et la sonde. Le glissement le long des murs
du GC n'est plus repris. Selftest : 40/40 (cas 10 à 12 adaptés).
