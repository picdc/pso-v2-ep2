# 278 — Mericarol, Merikle, Mericus (phase 167, lot B)

_2026-12-20. Classe : `ext/enemy167b/`. Outil : `tools/dc/enemy167b.py`. Test : `tests/test_enemy167b.py`._

**État : essayé sous qemu-sh4 avec des bouchons, et lié. Jamais lancé dans le jeu : ni Flycast, ni console.**
Rien n'est branché : l'intégration reste à faire.

## 1. Ce qui est livré

| Pièce | Contenu |
|---|---|
| `mericarol.cpp` | ennemi 0xD6 complet, bombe, malédiction, gaz |
| `bp167b.cpp` | choix des paramètres de combat selon la variante et la difficulté |
| `gc_none.cpp` | tables GC vides, pour lier sans disque GC |
| `core.json`, `ext.json` | manifestes : la classe seule ; la classe avec `gc_none.cpp` |
| `selftest_mericarol.cpp` | 46 cas |

Parent DC : `TObjEneDD_ST` (vtable 8C26DB1C), le même qu'au GC. La fleur DC (`TObjEneRe2Flower`) a le même parent, une
bombe et une malédiction voisines : elle a servi de modèle pour les appels du jeu.

## 2. Intégration

Table de création, puis table des ressources :

```
{ 0xD6, ext167b_mericarol_create, 250000.0f, 0 }
{ ext167b_mericarol_load_assets, ext167b_mericarol_release_assets }
```

1. Créer les données, hors du dépôt :
   `python3 -I tools/dc/enemy167b.py --data DIR --gc-files disc/extract/files`
2. Mettre `DIR/ZONE167B_MERI.BML` sur le disque, dans `PSO/`.
3. Inclure `ext/enemy167b/core.json` et ajouter la source `DIR/gc_data167b.cpp`. Ne pas garder `gc_none.cpp` avec elle.
4. Ajouter les 11 sons GC (§6) à la banque 4 de la zone.

Sans `gc_data167b.cpp`, la classe se rabat sur les entrées DC de mêmes indices. Les valeurs de combat sont alors fausses.

## 3. Comportement repris du GC

Lu dans `PsoV3.dol`, 802CDC80..802D1418.

| Phase | Rôle | Suite |
|---|---|---|
| 0, 1 | début, apparition en fondu | 2 |
| 2 | repos, cherche un joueur à moins de 250 | 3 |
| 3 | se tourne vers la cible, sans marcher | 2, 4, 5 ou 9 |
| 4 | crache une bombe (image 10) | 3 |
| 5 | coup de griffes (image 8), puis attente | 3 |
| 6 | charge en ligne droite, 200 au plus | 3 |
| 7 | malédiction : les PT du joueur tombent à 0 | 3 |
| 8 | rire : bombe au but, ou gaz retenu | 3 |
| 9 | charge du gaz, puis gaz de mort subite | 3 ou 8 |
| 10 | recul | 6, 7, ou phase d'avant |
| 11, 12 | mort : expérience, objet, le corps s'enfonce | détruit |

- Après un recul : charge si les PV sont entre 1/5 et 1/2, selon la chance de placement. Sinon 5 % de malédiction.
- Pendant l'apparition, les griffes, le crachat, la course, la malédiction et le gaz, un coup ne le fait pas reculer.
- Bombe : 150 images au plus, détruite par le décor. Mericarol : dégâts, avec une chance de confusion (entrée de combat).
  Merikle : type 2. Mericus : type 3. En Ultime : mort subite pour les trois.

| Paramètre | Effet |
|---|---|
| param1 | + 0,5 : chance de charger après un coup |
| param2 | + 3,0 : vitesse de charge, au moins 1 |
| param3 | + 0,1 : chance de gaz au contact |
| param6 | 0 Mericarol, 1 Merikle, 2 Mericus ; autre valeur : tirage 80 / 10 / 10 % |

Le seul placement trouvé est dans `map_jungle03_0{0,1,2}`, salle 5 : (0 ; −0,3 ; 0,2 ; param6 0). C'est donc un Mericarol.

## 4. Combat

`BattleParamEntry_lab.dat`, entrées 0x3A, 0x45, 0x46. ATP / PV / EXP :

| Difficulté | Mericarol | Merikle | Mericus |
|---|---|---|---|
| Normal | 400 / 930 / 47 | 320 / 799 / 50 | 480 / 1110 / 55 |
| Difficile | 800 / 1627 / 113 | 704 / 1453 / 118 | 896 / 1866 / 126 |
| Très difficile | 1150 / 2052 / 179 | 1050 / 1869 / 185 | 1250 / 2304 / 195 |
| Ultime | 2200 / 3825 / 485 | 1960 / 3498 / 500 | 2440 / 4275 / 525 |

## 5. Mémoire (mesuré)

| Poste | Octets |
|---|---:|
| Code et données, avec les tables GC | 19 424 |
| Bss | 672 |
| Une instance (0x460), hors sphères, traces et sonde | 1 120 |
| Bombe / malédiction / gaz | 324 / 44 / 272 |

Famille convertie. Le tas est la taille décompressée du modèle et des motions ; la VRAM est de 129 168 octets partout.

| Réglage | Fichier | Tas |
|---|---:|---:|
| `--model full --keys 0,0` | 216 512 | 201 548 |
| `--model low --keys 0,0` | 206 912 | 189 876 |
| **par défaut : `low`, `0x40,0.02`** | 191 520 | **155 060** |

- `low` est le modèle allégé du GC. Il a le même squelette, les mêmes motions et les mêmes textures.
- `--keys` retire les clés qu'une interpolation redonne à 0,35° et 0,02 près, piste par piste : 8 682 clés deviennent 6 506.
  L'écart se cumule le long des os. L'effet à l'écran n'a pas été regardé.
- Économie possible, non faite : les textures de Merikle et Mericus prennent environ 2/3 de la VRAM, et aucun placement
  trouvé ne les demande.

## 6. Sons

Ids GC de l'ensemble 12, dans l'ordre. L'outil en donne la liste ; `tools/dc/zone167.py` les ajoute à la banque 4.
La banque 3 ne convient pas : `sdShotPlay` (8C352220) refuse un numéro au-delà de 0x7F.

| DC | GC | Son |
|---|---|---|
| 0x40017 | 0x3B211 | pas de la charge |
| 0x40018 | 0x3A80A | gaz |
| 0x40019 | 0x3A809 | charge du gaz |
| 0x4001A | 0x3AD0F | rire |
| 0x4001B | 0x3AA0B | mort |
| 0x4001C | 0x3AA0C | recul |
| 0x4001D | 0x3A808 | malédiction |
| 0x4001E | 0x3AD0E | réveil, départ de charge |
| 0x4001F | 0x3A40D | griffes |
| 0x40020 | 0x3A307 | crachat |
| 0x40021 | 0x3A810 | souffle entretenu |

## 7. Écarts au GC

- **Objet rare** : les tables GC 0x38 à 0x3A n'existent pas au DC. Remplacées par 0x10 à 0x12 (famille Evil Shark). C'est un
  choix, à revoir si l'on veut d'autres objets.
- **Bouche** : la position de départ de la bombe est calculée au chargement. Le tampon de matrices DC a 100 places et le
  modèle 102 nœuds : le lire en jeu aurait débordé.
- **Particules** : les 7 entrées GC 0x207 à 0x20D sont embarquées (1 064 octets). Leurs textures ont un numéro présent dans
  `EFFECT_NT.PVM` du DC ; l'égalité des images n'a pas été vérifiée. Sans table : effets DC 0xD0, 0xD3, 0xDE.
- **Attribut** : bête seulement. Le bit GC 0x10 n'existe pas au DC.
- **Rendu** : un seul fondu de caméra au lieu de quatre. Ni yeux lumineux pendant le suivi d'une cible, ni dessin une image
  sur deux pendant un fondu.
- **Pas dans l'eau** : éclaboussures sans bruit. Le son GC dépend de la zone.
- **Malédiction** : la cible est posée par son identifiant, pas seulement par son pointeur. Les PT ne sont mis à 0 que
  pour un joueur.
- **Charge** : les joueurs déjà heurtés sont notés dans un mot, pas dans une liste du tas. Sans effet visible.
- **Mode édition** : l'objet est dessiné, sans réglage en direct de la variante.

## 8. Essais

`python3 -I tools/dc/enemy167b.py --selftest DIR` : **46 cas sur 46**, la classe compilée par `mwshc`, 31 fonctions du jeu
sans effet et les autres imitées. Couvert : chargement, variantes, toutes les phases, bombe, malédiction, gaz, mort, rendu,
libération.

La division entière du jeu est bouchonnée dans cet essai. La classe n'en fait donc aucune.

Non essayé :

- le jeu réel : collisions, décor, dessin, sons, particules, mémoire libre ;
- le jeu en ligne : la malédiction met à 0 les PT d'une copie locale si la cible est un joueur distant (supposé) ;
- les points des griffes et de la bouche sur le vrai modèle.
