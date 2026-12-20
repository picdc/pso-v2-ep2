# Delbiter (lot A de la phase 184)

_Essayé depuis dans Flycast : voir `298-tour.md` §7. Les lignes « pas essayé dans le jeu » ont été retirées ; ce qui reste supposé
est listé en fin de page._

Type GC 0xDC, TObjEneDellBiter (vtable 804E7C6C, constructeur 80305AF8, fabrique 80305BE4). Même parent que le Chaos
Bringer du DC (TObjEneDD_ST) : sa classe prouvée (TObjEneDf2Bringer) a servi de modèle pour les appels du jeu. Réécriture
DC : `ext/enemy184a/delbiter.cpp`. Aucun code GC recopié.

Mesuré : lecture du code GC, octets des deux disques, compilation, liaison, essai qemu avec bouchons.

## Branchement

- `{ 0xDC, ext184a_delbiter_create, 250000.0f, 0 }` et `{ ext184a_delbiter_load_assets, ext184a_delbiter_release_assets }`.
- Aucun enfant. Objet : 0x494 octets ; rayon 0x10C.
- `core.json` plus une source : `gc_none.cpp` (sans GC) ou `gc_data184a.cpp` (`tools/dc/enemy184a.py --data`).
- Fichier absent : le chargement libère le modèle, la fabrique rend 0.

## Paramètres de la fiche

Constantes ajoutées par 80305330. Un tirage réussit si le hasard (0 à 1) est inférieur ou égal à la chance.

| Champ | Nom du mode édition GC | Valeur utile | Dans la Tour |
|---|---|---|---|
| param1 | HOWL PER | chance de hurler = p1 + 0,3 (après une charge ou un recul) | 0 : 30 % ; 1 : toujours |
| param2 | CONFUSE PER | chance de confondre chaque joueur touché par le hurlement = p2 + 0,3 | 0,2 : 50 % |
| param3 | CONFUSE DIST | portée du hurlement = p3 + 30, au moins 10 | 2 : 32 ; 20 : 50 |
| param4 | LASER PER | chance de rayon = p4 + 0,3 (après charge, griffes ou recul) | 0 : 30 % |
| param5 | CHANGE PER | chance de s'électriser = p5 + 0,05 (après un recul, à la moitié des PV ou moins) | 0,45 : 50 % ; 0,5 : 55 % ; 45 : toujours |
| param6 | TYPE | 0 (STAND) : apparaît et s'avance ; plus de 0 (RUN) : surgit en courant, 100 derrière sa place | 0 ou 1 |

45 est donc sans doute « 45 % » écrit dans la mauvaise unité (supposé) ; l'effet, lui, est certain : toujours.
`num_children` n'est pas lu.

## Phases

| N° | Rôle |
|---|---|
| 0, 1 | début ; caché, sans cible possible, jusqu'à un joueur à moins de 300 |
| 2 | arrivée au pas : 21 images à 1,2, puis arrêt, en fondu |
| 3 | arrivée en courant : percute, puis glisse |
| 4 | cible perdue : 60 images, puis disparaît et retourne en 1 |
| 5 | approche. Cible loin (55 à 70 selon la difficulté) : charge, deux de suite au plus. À moins de 30 et de face : griffes |
| 6 | charge : il gratte le sol (motion kamae), puis course, puis glissade. Suite : hurlement, rayon ou approche |
| 7 | griffes : coup des images 10,8 à 13, puis repos de 20 / 16 / 10 / 0 images |
| 8 | hurlement : confusion à l'image 11, si le joueur est à portée et en vue |
| 9 | rayon sur le joueur **le plus loin** à moins de 300 et en vue. Ultime : jusqu'à trois tirs |
| 10 | recul. Suite : électrisation, hurlement, rayon, ou approche |
| 11 | mort |
| 12 | électrisation : 60 s |

- Pendant la charge, les griffes, le hurlement, le rayon et l'électrisation, un coup ne le fait pas reculer. Électrisé, jamais.
- Électrisé, la charge devient une attaque de foudre (puissance 75 / 55 / 40 / 40) ; en **Ultime, une mort subite**.
- Frappé, il garde son attaquant pour cible tant qu'il le voit (jusqu'à la fin d'une charge, d'un rayon ou de deux griffes).
- La course de charge ne dure qu'une image au GC : la longueur lue (4 à 5) est plus petite que la vitesse (6 à 12).
  Le déplacement vient de la glissade. Vérifié au désassemblage (80303BFC), gardé tel quel.

## Combat (BattleParamEntry_lab.dat, indice 0x0D)

| | Normal | Hard | Very Hard | Ultime |
|---|---|---|---|---|
| ATP / PV / DFP / ATA | 676 / 1264 / 155 / 150 | 1131 / 2071 / 293 / 235 | 1495 / 2520 / 460 / 298 | 3028 / 4660 / 855 / 330 |
| EXP | 40 | 101 | 165 | 450 |
| Charge (vitesse, puissance) | 6, 630 | 7, 790 | 8, 1720 | 12, 3000 |
| Rayon | 515 | 750 | 1560 | 2770 |

L'indice est le même dans les quatre parties au GC. Sans table : entrée DC 0x0D, celle du Chaos Bringer.

## Modèle

| Version | Fichier | Tas | VRAM |
|---|---|---|---|
| plein (gsl_jungle07) | 132 864 | 181 824 | 49 744 |
| plein, clés réduites | 107 840 | 125 296 | 49 744 |
| léger (gsl_seabed01_multi), clés réduites (retenu) | 101 088 | 116 676 | 49 744 |

- Même squelette (63 nœuds), mêmes dix motions, mêmes textures. Clés : 8 505 -> 4 972, écart d'au plus 0x80 (0,7 degré) et 0,05.
- Nom sur le disque : `/PSO/ZONE184A_DELB.BML`. Échelle de dessin 0,6, comme au GC.
- La texture 0 défile (12 par image), par `StripUvTable` du DC.

## Particules et sons

- Dix particules de `particleentrya35.dat` (0x210, 0x211, 0x215, 0x216, 0x219, 0x21B à 0x21F). Leurs numéros de texture
  existent tous dans `EFFECT_NT.PVM` du DC (vérifié) ; l'égalité des images ne l'a pas été. Sans table : effets DC voisins.
- Neuf sons, 43 896 octets de RAM son à 11 025 Hz. `SE_BASE` (`include/delbiter.h`) = 0x30016 ; place 0x30016..0x3001E.

| DC | GC (zone 35, jeu 20) | Usage |
|---|---|---|
| +0 | 0x40039E24 | pas |
| +1 | 0x40039E25 | départ de course, arrivée |
| +2 | 0x40039E26 | galop |
| +3 | 0x40039B27 | glissade |
| +4 | 0x40039E28 | hurlement |
| +5 | 0x40039E29 | griffes |
| +6 | 0x40039F2A | rayon |
| +7 | 0x4003A358 | mort |
| +8 | 0x4003A830 | éclatement |

## Écarts au GC

- Un fondu de caméra au lieu de quatre ; une sphère de griffes au lieu de deux superposées ; traînée d'attaque non créée
  (le GC la crée mais ne l'alimente jamais).
- Objet rare : indice 0x24 (Chaos Bringer). L'indice GC 0x48 dépasse la table du DC.
- Rayon : masque de décor du rayon du Bringer DC (0x16EF) au lieu de 0x1EFF ; vie bornée à 300 images (sans borne au GC).
- Poussée de la charge : classe du Bringer DC (8C104134), même effet.
- Mode édition : réglages en direct non portés.

## Supposé

- Bit de sphère 0x800000 du corps (GC 0x400000) : déduit du décalage des autres bits.
- Aspect à l'écran : défilement de la texture, torsion du cou, taille des particules, matière du fondu.
- En ligne : la classe n'envoie rien de plus que le parent. Non essayé.

## Essais

- `python3 tests/run.py test_enemy184a` : 5 tests, 0 échec.
- `python3 -I tools/dc/enemy184a.py --selftest DIR` : 46/46 cas sous qemu-sh4.
- Liaison : 16 704 octets sans tables, 18 880 avec, plus 608 de bss.
