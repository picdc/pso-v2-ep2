# 550 — Où gagner de la place dans l'extension (phase 430)

Étude, 2026-12-25. Aucun code de jeu changé. Mesures sur l'image de la phase 429 : il reste **4 576 octets**.

## 1. Réponse

**Environ 43 Ko sont récupérables sans rien prendre au tas des zones**, par trois changements de données :

| Ordre | Changement | Gain estimé | Tas en zone | Risque |
|---|---|---:|---|---|
| 1 | Table de `/PSO/EP2` compactée en mémoire | 14 Ko | rien | faible |
| 2 | Noms de textures des classes GC remplacés par un condensé | 20 Ko | rien | moyen |
| 3 | Ancienne table des gains de niveau lue sur le disque | 8,8 Ko | rien | faible |

Je conseille de les faire dans cet ordre. Le premier suffit déjà aux règles 431 à 435 si elles tiennent en 14 Ko, ce qui reste à chiffrer.
Le module « titre et création » (environ 7,5 Ko) vient ensuite. Le code mort de l'exécutable n'est pas conseillé : l'essai a montré qu'il
n'est pas toujours mort.

Les gains sont calculés, pas construits. Ils comptent 150 à 300 octets de code neuf par changement.

## 2. Ce qui prend la place

456 Ko résidents : 287 Ko de code, 108 Ko de données, 61 Ko de tableaux de travail (`tailles.py`, objets compilés de l'image).

| Poste | Octets |
|---|---:|
| Monstres de l'épisode 2 et leurs données | 223 467 |
| `classes372` : classes GC, dont `modeles373` 31 726, `tables372` 9 552, `tables374` 3 774 | 46 320 |
| `items176` : armes et objets | 27 290 |
| `sauve296` : sauvegarde, dont tampon 13 328 et `gains_dc` 9 004 | 25 068 |
| `zone191` : table des fichiers de `/PSO/EP2` | 20 008 |
| `banque297` : banque à 200 places | 6 674 |

## 3. Les trois changements conseillés

### 3.1 Table des fichiers (14 Ko)

- Aujourd'hui : 448 places de 44 octets, soit 19 728 octets, lues une fois au démarrage. Le nom seul prend 34 octets.
- Proposé : 12 octets par fichier (condensé du nom, position, taille), soit 5 376 octets. La table complète est lue dans un bloc du tas au
  démarrage, compactée, puis rendue. Le tas est déjà prêt à ce moment : `game_system_init` alloue juste après `gdFsChangeDir`.
- `gdFsOpenG` veut une entrée complète : on lui en refait une seule, à l'ouverture.
- Contrôle à la construction : aucun condensé en double, ni entre nos fichiers, ni avec un nom demandé par le jeu.
- À savoir : **435 fichiers sur 446 places**. Le dossier est presque plein. Avec la table compacte, 64 places de plus coûtent 768 octets.

### 3.2 Noms de textures des classes GC (20 Ko)

- `modeles373` contient 1 073 noms (`pxtJb_01a_w_huku1`…) : 18 572 octets de texte et 4 292 de pointeurs.
- Ils ne servent qu'à une chose : `TObjCMLoadAfsTextureReq_find_afs_index` (8C140128) y cherche le nom demandé pour avoir son rang dans
  l'archive.
- Proposé : 2 octets par nom, et notre recherche pour les lignes 14 à 18 ; celle du jeu pour les autres. Reste 2 146 octets.
- Vérifié : CRC sur 16 bits, aucun double dans les cinq listes.
- Risque : le jeu compose le nom demandé (costume, peau, visage). `controle_noms` énumère déjà tous les noms possibles ; il servira de test.
- À vérifier avant de coder : aucun autre lecteur de la colonne des noms. Je n'en ai pas trouvé dans le code décompilé.

### 3.3 Ancienne table des gains (8,8 Ko)

- `gains_dc` (9 000 octets) ne sert qu'à estimer les matériaux d'un personnage dont la sauvegarde n'a pas notre bloc, à sa lecture.
- Proposé : un fichier de plus dans `/PSO/EP2`, lu à ce moment dans le tas, puis rendu.
- Tas au pire : 10 Ko pendant la lecture, quand 6,1 Mo sont libres au titre.
- À vérifier : lire le disque est permis dans la suite d'appels de la lecture de carte. Sinon, lire la table en entrant dans ce menu.

## 4. Code utile hors des zones seulement

Le mécanisme des modules (doc 312) **marche au titre et en ville**. Essai dans Flycast avec le module du Gol Dragon :

| Moment | Tas libre | Résultat |
|---|---:|---|
| Titre, module chargé | 6 097 568 | chargé, retour 1 |
| Menus, même module gardé | 6 096 192 | |
| Ville, module du titre rendu | 2 179 616 | bloc rendu |
| Ville, module rechargé | 2 137 248 | 5 fonctions branchées |
| Ville, module rendu | 2 179 616 | exactement comme avant |

| Candidat | Octets | Avis |
|---|---:|---|
| Titre et création : `ecrans422`, `creation374`, `tables374` | 8 335 | possible, gain net d'environ 7,5 Ko |
| Guichet des PNJ : `guichet406` | 3 152 | possible, gain net d'environ 2,5 Ko ; à garder pour plus tard |
| Sauvegarde, banque, menus, opcodes de quête | — | non : ils servent aussi en zone |

- **Limite** : un seul module à la fois. Le module du titre et celui du guichet ne se croisent pas, et aucun ne croise ceux des zones.
- **Quand libérer** : à la sortie du mode titre ou création ; pour le guichet, à la sortie de la ville, avant la lecture de la zone.
- **Risque à l'entrée d'une zone** : un module oublié prend sa place dans le tas, et une adresse gardée par le jeu mène dans un bloc rendu.
  Un contrôle « aucun module » à l'entrée des zones est nécessaire.
- **Travail en plus** : cinq tables de la création sont visées par des mots fixes de l'exécutable. Il faudrait les poser au chargement et
  les remettre à la sortie ; l'outil refuse aujourd'hui qu'un résident lise une donnée de module.

## 5. Autres tables sur le disque

| Table | Lue quand | Tas au pire moment | Avis |
|---|---|---|---|
| `modeles373` entière (28 Ko) | arrivée d'un personnage, même en zone | 104 → environ 76 Ko | non : le §3.2 rend presque autant, sans tas |
| `tables372` (9,5 Ko) | montée de niveau et calcul des forces, en zone | 104 → environ 94 Ko | non |
| Tampon de sauvegarde (13,3 Ko) | chaque sauvegarde, même en zone | 104 → environ 91 Ko, le temps d'écrire | non : une sauvegarde pourrait échouer faute de place |

Le creux de 104 Ko (106 304 octets) est mesuré par `charge343.py` sur cette image (q494, Jungle Est, quatre joueurs). Les creux
« environ » sont des soustractions, pas des mesures. Ils tiennent la règle des 64 Ko, mais prennent au tas des zones : écartés par la consigne.

## 6. Code mort de l'exécutable d'origine

Méthode : partir de toutes les adresses de l'exécutable final, de l'extension et des modules, puis suivre les appels et les sauts.
Une fonction jamais atteinte est dite morte.

- Trouvé : 1 201 fonctions, 90 Ko, mais en miettes. Blocs d'au moins 512 octets : 40, pour 33 970 octets.
- **Essai** : ces blocs sont remplacés par une instruction interdite, puis on va du titre à une partie en ligne. **Le jeu s'arrête.**
- Recherche par moitiés : **16 blocs sur 40 servent** (16 328 octets), rien que sur ce trajet : modem, carte mémoire, manette, bibliothèques
  graphiques. Les 24 autres (17 642 octets) n'ont pas arrêté le jeu, ce qui ne prouve pas qu'ils sont morts.
- Le plus gros bloc (4 024 octets, pilote du modem) est du nombre. La lecture du code ne suffit donc pas comme preuve. Je n'ai pas cherché
  par quel chemin ces fonctions sont appelées.

Le recensement (`tests/recensement.csv`) ne tranche pas : il exécute les fonctions une par une, il ne dit pas qui les appelle.

**Avis : non.** Reste au mieux 24 blocs de 0,5 à 1,5 Ko, non prouvés. Une fonction rare (erreur de carte, coupure du modem) y passerait inaperçue,
et rien n'est encore testé sur console.

## 7. Une réserve, hors de la consigne

Les monstres font la moitié de l'extension. Ceux de la Tour (`enemy184a` à `d` et leurs données) font 81 864 octets, et la Tour garde 969 Ko
de tas au banc de Lieux (doc 542). En module, ils rendraient environ 80 Ko, mais les prendraient au tas de cette zone. La consigne l'interdit.
Si 43 Ko ne suffisent pas un jour, c'est la première question à poser à l'utilisateur. À vérifier alors : les quêtes qui les placent ailleurs.

## 8. Outils

Dans `scratch/p430`, hors du dépôt : `tailles.py` (place par source), `tas430.py` (tas et module au titre et en ville), `mort2.py` (code
jamais atteint), `moitie3.py` (essai par moitiés).

Pas vérifié : console ; les gains eux-mêmes, tant que rien n'est construit.
