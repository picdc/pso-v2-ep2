# 509 — S-BERILL'S HANDS #1 et Berill Photon (phases 409 et 410)

_2026-12-23. Suite du [446](446-armes-montague.md) (#0) ; combinaisons : [295](295-combinaisons.md), [323](323-outils-combinaison.md)._

## 1. Les objets

| Objet | Code GC | Code DC | Id | Fiche du GC |
|---|---|---|---|---|
| S-BERILL'S HANDS #0 (déjà portée) | 008E00 | 00030C | 33E | ATP 158–197, ATA 30, grind 35, ATP demandée 450, spécial 37 |
| S-BERILL'S HANDS #1 | 008E01 | 00030E | 345 | ATP 320–321, ATA 30, grind 15, ATP demandée 600, spécial 38 |
| Berill Photon | 030E00 | 030E69 | 346 | prix 80 |

- #1 a le modèle et la texture de #0 (GC 173) : aucune entrée d'archive de plus.
- Le spécial 38 existe au Ver.2 (PANZER FAUST, FROZEN SHOOTER voisins : 004E00, 003500).
- **Piège** : 030E00 est « S-red's Arms » au Ver.2. D'où le code 030E69.
- Noms et descriptions : ceux du GC, cinq langues. Le japonais dit « ベリルナックルType1 » et « ベリルフォトン ».

## 2. Où l'obtenir

- **Au GC** : dans aucune table de butin. Gallon (quêtes 204 et 219) prend **tous** les Photon Drops du joueur contre un lot tiré au sort.
  En dessous d'une vingtaine, le Berill Photon n'est pas dans le tirage. Au-dessus, c'est un lot sur 12, puis 15 (vers 50) et 16 (vers 99).
- **Chez nous** : la boutique d'outils, à tour de rôle, une fois sur 30. C'est le choix déjà fait en phase 205 pour les quatre autres
  outils du même échange (Photon Booster, Blue-black stone, Magic Water, Parasitic cell Type D).
- **#0** vient de Montague (quêtes 20 et 21, doc 447) : un Sinow Berill's Arms.
- **Butin du serveur** (263 à 269) : rien à ajouter, ni l'arme ni l'outil n'y sont. L'export (`newserv_export.py`) prend l'ItemPMT de l'image,
  donc les deux objets neufs aussi.

## 3. La combinaison

Première ligne de la table du GC : #0 équipée + Berill Photon → #1. **Aucune condition** de grind, de niveau ou de section. Comme pour toute
combinaison : le joueur doit pouvoir équiper le résultat (ATP 600), les attributs restent, le grind est perdu.

## 4. Le camouflage

La description parle de « camouflage de Photons ». Lu dans le code du GC (803069C4, 80306A38, 80306AD0) et vu dans Dolphin :

- au repos, #1 déforme le décor derrière elle : les mains sont presque invisibles ;
- pendant une attaque, et trois images après, elle se voit comme #0 ;
- #0 est toujours visible.

**Au DC** : pas de copie d'écran pour déformer le décor (même limite que le Sinow Berill, doc 256). L'arme est dessinée très transparente au repos
(opacité 0,2), par le fondu que le jeu a déjà pour les armes. Un mot changé : 8C075BC0, dans `weapon_draw_at_owner_node`.
Ce fondu ne rend pas une arme opaque transparente : il pose `CONSTANT_ATTR` (bit 2), pas `CNK_CONSTANT_ATTR` (bit 11), que lisent les modèles
d'armes. Le crochet ajoute le bit 11, pour #1 camouflée seulement.

## 5. Code

- `tools/dc/items176.py` : listes `BERILL` et `TOOLS409`, ids à la fin ; aucun id existant ne bouge.
- `ext/items176` : une ligne d'arme, une ligne de combinaison (166), la vente, le dessin des deux mains et le camouflage (`montague327.cpp`).
- `tools/fiche_gc_dc.py` : les armes de Montague et ces deux objets passent maintenant du GC au DC. Les premières manquaient depuis la 327.

## 6. Essais

**Banc** : combinaison permise ou grisée, sous-commandes ; vente de chaque outil ; deux mains ; camouflage image par image.

**Dolphin** (#1, HUmar) et **Flycast** (`tests/jeu/berill409.py`, `../scratch/p372/image16`, hors ligne, Forêt 1) :

| Point | GC | DC |
|---|---|---|
| Table de #1 (ATP mini, maxi, troisième mot) | 325, 331, 950 | 325, 331, 950 |
| Au repos | presque invisible | presque invisible |
| Pendant un coup | visible | visible |

- Au menu, #0 +7 (attribut 30 %), « Use » sur Berill Photon : #1 en main, grind 0, attribut 30 % gardé, l'outil disparaît.
- Boutique d'outils : 30 tirages par la vraie fonction du jeu, un Berill Photon, jamais plus de 18 lignes.
- Planche : `photos/objets/s-berill-hands-1.png` (hors dépôt).

**Place** : aucun modèle de plus, donc rien de plus au tas pour une arme en main. TA : les mêmes polygones, en liste transparente au repos ; non mesuré.
Extension : marge 33 152 octets (33 440 en phase 408).

## 7. Pas vérifié

- Console, jeu en ligne, achat au comptoir de la boutique.
- Coup sur un ennemi et effet du spécial 38 avec cette arme.
- Tables du newserv local : à exporter de nouveau (`newserv_export.py`) pour qu'il connaisse les deux objets neufs.
