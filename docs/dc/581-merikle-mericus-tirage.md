# 581 — Merikle ou Mericus : le jeu et le serveur ne s'accordent pas (phases 375 et 376)

_2026-12-27. Étude (375), puis correction dans newserv (376). Le jeu ne change pas. Vu en jouant q494 en ligne (doc [578](578-q494-en-ligne.md) §4)._

## 1. Réponse

**Le jeu et newserv tirent le même nombre, mais rangent les deux espèces rares dans l'ordre inverse.** Notre portage suit le GameCube. L'erreur est dans newserv.

| Nombre tiré | GameCube | V2.5 (`meri_select_variant`) | newserv |
|---|---|---|---|
| jusqu'à 0,8 | Mericarol (0x38) | Mericarol (0x38) | Mericarol (0x38) |
| de 0,8 à 0,9 | Merikle (0x39) | Merikle (0x39) | **Mericus (0x3A)** |
| plus de 0,9 | Mericus (0x3A) | Mericus (0x3A) | **Merikle (0x39)** |

Le tirage n'a lieu que si le placement porte un `param6` hors de 0 à 2.

## 2. Preuves

- **GameCube** : 802CFF20 choisit la variante (seuils 0,8 et 0,9, variantes 1 puis 2). Le constructeur donne le butin 0x39 à la variante 1 et 0x3A à la variante 2.
- **V2.5** : `ext/enemy167b/mericarol.cpp`, `meri_select_variant` et `meri_drop_rt` : mêmes seuils, mêmes numéros.
- **newserv** : `Map.cc`, création de l'état de la carte : au-dessus de 0,9 il note Merikle, au-dessus de 0,8 Mericus. Pour un `param6` fixe, il a le bon ordre
  (1 Merikle, 2 Mericus) ; seul son commentaire est inversé.
- **Quatre parties de q494** (étage 7, trois Mericarol au tirage) : 12 monstres. Les 9 Mericarol concordent. Les 3 autres sont inversés, dans les deux sens : 0x39 contre
  0x3A deux fois, 0x3A contre 0x39 une fois. Avec deux tirages indépendants, on verrait aussi des Mericarol en désaccord.

## 3. Effet en jeu

- Toutes les consoles tirent avec la même graine et le même identifiant : elles devraient voir la même espèce. Aucun écart relevé, mais le banc ne compare pas la variante.
- **Butin rare** : quand le serveur tire le butin, il emploie son espèce, pas celle du jeu. L'objet rare est donc celui de l'autre. Les deux tables de l'image diffèrent pour
  une section sur dix en Hard, et pour les dix en Very Hard et en Ultimate ; elles sont égales en Normal.
- Quand c'est le jeu qui tire le butin (mode « client »), il emploie la bonne espèce.
- Cas touchés : les placements au tirage seulement. Dans q494 : trois, à l'étage 7. Le seul placement du jeu libre relevé au doc [278](278-mericarol.md) est un
  Mericarol fixe : il n'est pas touché. 

## 4. Correction dans newserv (phase 376, acceptée par l'utilisateur)

Les deux espèces sont échangées : Merikle pour la tranche de 0,8 à 0,9, Mericus au-dessus. Un seul fichier, `src/Map.cc`. **Rien ne change dans le jeu ni dans l'image.**
La règle de newserv pour Blue Burst est à part (identifiant pair ou impair) : pas touchée.

| Branche locale de newserv | Commit | Base | Pour |
|---|---|---|---|
| `phase376-mericarand` | 182274856 | `feature/dc-v25` 312b02db9 | la version à garder |
| `phase376-ep2-maps` | da66c6c6e | `phase359-ep2-maps` 0f793c0a2 | jouer l'épisode 2 à plusieurs (mêmes lignes) |

newserv n'est pas poussé.

## 5. Essais

La commande `$rand` de newserv fixe la graine d'une partie. On peut donc choisir une partie qui contient les trois espèces à la fois.

**Vrai jeu GameCube** (Dolphin, réseau isolé, licence et personnage d'essai), q494, graine 102F, étage 7 :

| Monstre | Nombre tiré | Variante en mémoire (+0x45C) | Indice envoyé par le jeu (6x60) | Type noté par le serveur corrigé |
|---|---|---|---|---|
| E-290 | 0,060 | 0 | 0x38 | Mericarol |
| E-291 | 0,837 | 1 | 0x39 | Merikle |
| E-295 | 0,944 | 2 | 0x3A | Mericus |

0 avertissement `rt_index`. Le personnage est au niveau 1 : les monstres sont tués par le message 6x0A du serveur (celui de `$fastkill`), et c'est le jeu qui
demande ensuite le butin. Avec la graine 1031, les trois sont des Mericarol, comme prévu par le calcul.

**V2.5 à deux consoles** (image de la phase 372), q494, étage 7 vidé, 95 monstres sur 95 des deux côtés :

| Graine | E-28E | E-28F | E-293 |
|---|---|---|---|
| 1031, choisie | Mericarol | Merikle | Mericus |
| au hasard (BDCC1D3A) | Mericarol | Mericarol | Merikle |

Les deux consoles et le serveur donnent la même espèce, pour les six. 0 avertissement `rt_index`, 0 écart, 0 refus de mémoire, creux du tas de 155 040.
Avant la correction, les trois variantes rencontrées étaient inversées (§2).

Les numéros diffèrent de 2 entre les deux jeux (E-290 au GameCube, E-28E chez nous). Cause non cherchée. Le serveur compte
pour chaque version : l'accord tient des deux côtés. Mais une même graine ne donne pas les mêmes espèces sur les deux jeux.

## 6. Portée

- Placements au tirage relevés : trois dans q494 (étage 7) et trois dans q224 (étage 17, la Tour). q224 n'a pas été rejouée : même code.
- **Client GameCube en ligne** : premier essai réussi ici. L'étude 341 échouait à l'adresse réseau. Il faut l'adaptateur intégré de Dolphin (`SerialPort1 = 12`),
  `BBA_BUILTIN_DNS` vers le serveur, et `BBA_BUILTIN_IP` **différente** de l'adresse du serveur. Sinon le jeu trouve le nom du serveur, mais n'ouvre jamais la connexion.
