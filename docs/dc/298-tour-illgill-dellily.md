# Ill Gill et Del Lily sur le DC (phase 184, lot D)

_Essayé depuis dans Flycast : voir `298-tour.md` §7. Les lignes « pas essayé dans le jeu » ont été retirées ; ce qui reste supposé
est listé en fin de page._

_2026-12-20. Classes GC `TObjEneIllGill` et `TObjIllGillKage` (type 0xE1) ; Del Lily = `TObjEneRe2Flower` (type 0x61) dans la
zone GC 0x23. Code : `ext/enemy184d/`. Outil : `tools/dc/enemy184d.py`. Test : `tests/test_enemy184d.py`.

## 1. En bref

- Réécriture C++ d'après le comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 60/60 cas sous qemu-sh4 avec une table GC factice, 60/60 sans table (replis DC). Liaison seule : OK.

## 2. Intégration

Inclure `ext/enemy184d/core.json` et le `gc_data184d.cpp` généré (il remplace `bp_dc.cpp`).

| Table | Ligne |
|---|---|
| création | `{ 0xE1, (unsigned long)ext184d_illgill_create, 250000.0f, 0 }` |
| création, dans la Tour seulement | `{ 0x61, (unsigned long)ext184d_lily_create, 250000.0f, 0 }` ; ailleurs la fabrique DC 8C05CCD0 |
| ressources | `ext184d_illgill_load_assets` / `_release_assets`, `ext184d_lily_load_assets` / `_release_assets` |

- Enfants réservés : 0 pour les deux. L'ombre n'a pas d'identifiant réseau.
- Fichiers : `/PSO/ZONE184D_ILLGILL.BML` (100 416 octets) et `/PSO/ZONE184D_LILY.BML` (55 904 octets).
- `bm_ene_ill_gill.bml` est un fichier libre du disque GC. `bm_ene_dkflower.bml` vient de `gsl_jungle07.gsl`.
- `ext184d_lily_load_assets` écrit dans la globale DC du modèle de fleur (8C4784A4). Ne pas charger les ressources de la
  Poison Lily (8C05CC54) dans la même carte.
- Fichier absent ou mémoire pleine : la création rend 0, sans plantage (essayé, cas 1 à 7).

```
python3 -I tools/dc/enemy184d.py --selftest DIR
python3 -I tools/dc/enemy184d.py convert --gc-files disc/extract/files --out DIR [--sounds SE_ZONE.MLT]
python3 tests/run.py test_enemy184d
```

## 3. Ill Gill

Parent DC : `TObjEnemy` (vtable 8C26C4FC, 89 slots), comme sur GC. Objet de 0x41C octets. Ombre : 0x3C octets.

| Phase | Rôle |
|---:|---|
| 0 | apparition en fondu, ronde autour du départ, retour au départ au-delà de 100 |
| 2 | poursuite : se tourne, puis marche vers la cible |
| 3 | poing |
| 4 | charge : élan de 10 images (invincible), course, pause |
| 5 | ombre : tient le joueur visé 180 images |
| 7 | recul |
| 8 | mort |

- **Choix** : première attaque dont la portée et l'angle conviennent, dans l'ordre poing, poing, ombre, charge. Un joueur
  déjà tenu, ou un ennemi (confusion), ne reçoit que le poing.
- **Poing** : 35 % mort, sinon gel ou foudre à parts égales. Frappe à l'image 30 (gel, foudre) ou 35 (mort, simple).
- **Charge** : vise derrière la cible. Chaque joueur n'est touché qu'une fois, avec un recul double.
- **Colère** : sous le quart des PV, à la fin d'un recul, il ne fait plus que charger. Elle tombe s'il n'a plus de joueur.
- Pendant le poing, un coup reçu ne le fait pas reculer.

| Paramètre | Effet |
|---|---|
| `param1` ≠ 0 | en colère dès le début |
| `param2` = 0 | élément du poing au hasard |
| `param2` = 1, 2, 3 | gel, foudre, mort |
| 0 < `param2` < 1 (0,2 dans les quêtes) | coup simple, avec l'effet visuel de la mort |
| les autres | aucun effet trouvé |

Valeurs du disque GC (hors ligne, indices 0x26 à 0x29) :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV | 720 | 1348 | 1758 | 3300 |
| ATP | 1100 | 1640 | 2025 | 4300 |
| Expérience | 45 | 66 | 122 | 475 |
| Pause après la charge (images) | 20 | 15 | 10 | 0 |
| Vitesse du poing | 1 | 1,2 | 1,4 | 1,6 |
| Niveau d'élément | 1 | 2 | 3 | 4 |
| Force de la mort | 100 | 120 | 150 | 150 |

Le niveau de la fiche vaut 0 dans les quatre difficultés. La foudre vaut donc (niveau d'élément + 1) × 100.

## 4. Del Lily

**Ce que fait le GC.** Une seule classe donne trois monstres. La zone 0x23 pose le drapeau 0x800 (Del Lily). Ailleurs, un tirage
donne Poison ou Nar Lily (0x400).

| Sujet | Poison et Nar Lily | Del Lily |
|---|---|---|
| modèle | `bm_ene_re2_flower.bml` | `bm_ene_dkflower.bml` : mêmes 44 nœuds, 1,7 fois plus grand (mesuré) |
| motions | 7 | les mêmes noms, dans le même ordre |
| fiche de combat | celle de la fleur | 0x25 (stats, attaque, résistances, mouvement) |
| attribut | bête | noir |
| sphères | rayon 5 | rayons 10 et 20 |
| tir | bombe (`TObjEneRe2Flower_Bomb`) ; Megid en Ultimate seulement | Megid dans toutes les difficultés, niveau pris dans la fiche |
| malédiction | attaque avec dégâts (fonction DC) | laisse 1 PV |
| explosion | poison | feu, rayon 30, force prise dans la fiche, joueurs seulement |
| mort | s'enfonce | fondu rouge de dix images |
| butin | 0x0D, 0x0E | 0x53 |
| nom | Poison Lily, Nar Lily | Del Lily |
| sons | les siens | neuf ids propres |

**Sur la Ver.2.** La classe existe, sans la troisième variante. `ext184d_lily_create` construit une fleur DC (8C05CD44), puis change
son modèle, sa fiche, ses sphères, son attribut et sa vtable (copie de 8C26DE98, slots 13 et 93). Rien n'est modifié dans la
classe DC : les Poison et Nar Lily des autres zones ne changent pas.

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| PV | 1100 | 1853 | 2290 | 3300 |
| ATP | 590 | 1028 | 1388 | 4300 |
| Expérience | 49 | 116 | 183 | 495 |
| Force de l'explosion | 500 | 750 | 1300 | 2500 |
| Niveau de Megid (valeur de la fiche) | 13 | 18 | 15 | 19 |

`clamp_technique_level` (8C05BF74) borne ce niveau sur le DC.

## 5. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| butin de l'Ill Gill | ligne 0x52 | ligne 30 (Delsaber) : 0x52 est hors de la table DC |
| butin du Del Lily | ligne 0x53 | ligne 13 (Poison Lily), même raison |
| effets du poing | réception des attaques de joueur | refaits : 8C048F80 ne marche que pour un joueur attaquant |
| foudre | choc tiré une fois | le slot DC 25 fait aussi son propre tirage (1/15) |
| ombre | immobilisation de genre 3 | la commande DC n'a pas ce genre |
| charge contre un mur | glisse (80017EE4) | `entity_move_with_floor` |
| charge en ligne ou Ultimate | vitesse double dans un mode GC | non porté |
| particules 0x223, 0x224 | effet 0xBFDF7 | effet 0xB71ED : le premier n'existe pas sur le DC |
| particule 0x188 | celle du GC | entrée DC proche |
| points de la main, hors écran | derniers points dessinés | centre du monstre |
| phases 1 et 6 de l'Ill Gill | jamais posées par le code lu | non portées |
| vue du Del Lily en ligne | 600 | non porté |
| sons 3A356 et 3A357 | en boucle | une passe, relancée à chaque image |
| motions | toutes les clés | allégées à 0,35 degré et 0,02 unité près |

## 6. Sons

Banque 3, 11 025 Hz, jeu GC 20. Les 21 ids ont un échantillon dans ce jeu (mesuré).

| Monstre | Ids DC | Ids GC, dans l'ordre | RAM son |
|---|---|---|---:|
| Ill Gill | 0x30001 à 0x3000C | 3A34D à 3A353, 3A356, 3A357, 3A358, 39E54, 39E55 | 70 240 |
| Del Lily | 0x3000D à 0x30015 | 3A339, 3A53A, 3A33B, 3A63C, 3A83D, 3A83E, 3A13F, 3A341, 3A840 | 37 948 |

Un `#define SE_BASE` par classe. Les phases DC réutilisées ne jouent aucun son (lu dans la preuve) : le Del Lily
n'a pas besoin des sons de la Poison Lily, dont les numéros (0x3000E à 0x30015) sont repris ici. Les autres lots suivent : Delbiter 0x30016, Epsilon 0x3001F, Recobox 0x30029. 3A358 est aussi dans
la liste du Delbiter.

## 7. Mémoire (mesuré ; tas et VRAM selon le modèle de docs/11)

| | Octets |
|---|---:|
| Code et données chargés, avec les données GC | 18 272 |
| Code chargé sans données GC (`ext.json`) | 15 936 |
| bss | 960 |
| Ill Gill : tas du BML / VRAM | 101 272 / 45 120 |
| Del Lily : tas du BML / VRAM | 64 516 / 19 504 |
| RAM son | 108 188 |

## 8. Supposé, à voir en jeu

- L'aspect des particules données par notre code, dont les effets de remplacement.
- La foudre, la mort et le gel sur un vrai joueur : le calcul est essayé, pas la réaction du jeu DC.
- L'ombre en réseau : chaque console ne tient que son propre joueur.
- Le fondu de mort du Del Lily, et ses sphères plus grandes contre de vrais joueurs.
