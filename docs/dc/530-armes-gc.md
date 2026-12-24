# 530 — Gestes des armes du GC (phase 420)

_2026-12-24. Spec : `specs/420-armes-gc/`. Code : `ext/items176/armes420.cpp`, `ext/srank276/portees420.cpp`.
Tests : `tests/test_armes420.py`, `tests/jeu/armes420.py`._

## 1. Pour le joueur

- **Cartes** (MAHU, TALIS, HITOGATA, AMORE ROSE, cartes de section, CARDS de rang S) : la carte vole à plat, touche une cible et
  éclate. Au spécial, trois cartes en main, trois cartes lancées.
- **DANCING HITOGATA** : une poupée de plus autour de toi toutes les cinq secondes. L'attaque les lance toutes.
- **GAL WIND** : le spécial lance trois objets plus grands, et chacun coûte 7 % des PV.
- **GUARDIANNA**, **RAPPY'S FAN**, **RAINBOW BATON** : leur tir du GC (traînée violette, éventail deux fois plus grand).
- **Lanceurs** (RED SCORPIO, GUILTY LIGHT, PHOTON LAUNCHER, LAUNCHER de rang S) : leur projectile, qui traverse une cible et touche
  la suivante avec 75 % de la puissance.
- **NUG2000-BAZOOKA**, **GI GUE BAZOOKA** : une roquette, une explosion, plusieurs cibles.
- **DARK METEOR** : au spécial, une nappe de lumière verte balaie tout droit devant.
- **DARK FLOW** : au spécial, sous un huitième des PV, cinq ondes de lumière. L'écran blanchit un instant : c'est pareil au GC.
- **Pièces mobiles** : G-ASSASSIN'S SABERS, PARTISAN of LIGHTNING, DEMOLITION COMET, RIKA'S CLAW, NEI'S CLAW, DARK METEOR,
  GI GUE BAZOOKA et les lanceurs s'ouvrent en attaquant.
- **Seconde main** : SANGE & YASHA montre ses deux épées ; MORNING GLORY tient sa seconde pièce au bon endroit.
- **Visée** : toutes les armes portées ont la portée, l'angle et le nombre de cibles du GC.

## 2. Comment

- Au GC, chaque arme a ses méthodes. Ici, une arme de la table reçoit une copie de la vtable de sa classe DC, avec sept places
  changées : destruction, attaque (49), pièces en attaque (50) et au repos (51), dessin (52), nœud du modèle (57).
  La classe DC ne change pas : une arme d'origine garde tout.
- La vtable d'un objet du DC est à **+0x18**. Elle avait d'abord été écrite en +0x1C, dans du vide : rien ne bougeait en jeu, et les
  essais sous qemu passaient. `test_place_vtable` lit maintenant la place dans le constructeur du jeu.
- Le projectile est un objet neuf, calqué sur `TItemAttackCol` : 19 par image, rayon 5, arrêt au mur, fin à la portée.
- Le second objet des modèles GC est gardé à la conversion (`SECOND` dans `items176.py`) : c'est le projectile.
- **8011E55C n'est pas « type d'attaque »**, malgré son nom importé. Elle rend 1 seulement pour un spécial avec une arme identifiée.
  Les ondes de DARK FLOW et le coût de GAL WIND suivent cette règle.

### Portée de visée

Au DC, la portée suit le groupe de l'arme. Au GC, elle suit le genre. RED SCORPIO visait à 210, mais son projectile s'arrête à 170 :
le tir se perdait. Dix-huit lignes du GC sont ajoutées à la table de l'ItemPMT (148 à 165), et `item_pmt_get_weapon_range` les lit
pour les armes portées. Les écarts notés au doc 446 disparaissent.

### Colonnes de DARK FLOW

La particule 0x1DA du GC manque au DC. Le constructeur du jeu accepte une fiche d'ailleurs : celle du GC est dans l'extension. Son
image (`f128_granz_aln16`, 785591) manque aussi. Elle est ajoutée aux textures de l'arme, donc chargée et rendue avec elle. Pendant les
ondes, elle prend dans la liste d'effets la place de l'effet de chargement de quête, comme dans l'arène d'Olga Flow (doc 498).

### Matériau des pétales

DEMOLITION COMET fait apparaître ses pétales en attaquant. Au GC, la couleur **s'ajoute** au matériau (drapeau 0x20). Le DC sait le faire
aussi, mais sa fonction pose le drapeau 0x10, qui **remplace** : les pétales restaient invisibles. Le module change le drapeau.

### Nappe de DARK METEOR

Le spécial du GC (`TItemEffOrgaFlowShot`) est une nappe verte tendue entre les cinq canons : longueur 200 en quatre images, largeur
qui croît, puis 20 images avant la fin ; huit cibles au plus, une fois chacune. Dix points sans texture : rien à charger.
Le DC jette un triangle entier quand il sort de l'écran. La nappe est donc tracée en tronçons de 25. L'attaque normale part
des vrais canons du modèle (nœuds 6, 9, 3, 10, 4), non de ceux de la SPREAD NEEDLE.

## 3. Non repris

- **Postures** : les genres propres au GC (15 à 18) ont leurs animations ; ici, celles de la classe DC. Exemple : au repos,
  G-ASSASSIN'S SABERS montre le dos de la lame, pas le fil rose. Écart connu depuis la phase 178 (doc 294).
- MORNING GLORY : la troisième traînée. Lanceurs : les étincelles 0x19E, absentes du DC. Lumière autour des projectiles.
- DARK BRIDGE : règle de TP propre (80325A1C). C'est du jeu, pas un geste.

## 4. Coût

| Quoi | Mesure |
|---|---|
| Extension | + 17 248 octets depuis l'image 25 ; marge restante : 5 120 octets sur 523 264 |
| Tas, Forêt 1 | inchangé à 1 Ko près (projectiles : 0,2 à 0,9 Ko chacun, rendus à la fin) |
| TA, Forêt 1, seul | 0,07 à 0,09 pendant toutes les attaques mesurées |
| Texture de DARK FLOW | + 6 240 octets, chargés avec l'arme seulement |
| Quêtes de l'image | 267 fichiers identiques à l'image 25 |

L'émulateur ne mesure pas le temps de remplissage. Les colonnes de DARK FLOW couvrent l'écran : sur console, la cadence peut
baisser une demi-seconde. À regarder (TODO-essais).

## 5. Vérifié

| Quoi | Comment |
|---|---|
| Vtable, mouvements, trajet, colonnes, nappe, fiche de particule, portées | qemu et données GC : `test_armes420.py` (9 tests), `test_srank276.py` |
| Dégâts de chaque arme sur un monstre, PV dépensés par GAL WIND | Flycast, `tests/jeu/armes420.py` |
| Formes et couleurs | films Flycast et Dolphin de la même arme, côte à côte |

Dégâts vus : MAHU 262, GUARDIANNA 281, RED SCORPIO 285 puis 215, GI GUE BAZOOKA 643 et 638, DARK FLOW 259 et 252, DARK METEOR
180 et 177 au spécial.

## 6. Pas vérifié

- Console. En ligne à plusieurs : chaque console calcule ses propres projectiles, comme pour les armes d'origine.
- Dégâts des poupées de DANCING HITOGATA : elles partent dans plusieurs directions et n'ont pas touché dans le banc.
