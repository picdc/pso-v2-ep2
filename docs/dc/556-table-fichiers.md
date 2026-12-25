# 556 — Table de /PSO/EP2 réduite en mémoire (phase 436)

2026-12-25. Gain 1 du doc 550, choisi par l'utilisateur. Code : `ext/zone191/files191.cpp`.

## 1. Résultat

| | Avant (image 429) | Après |
|---|---:|---:|
| Table en mémoire | 19 728 octets | 5 380 octets |
| Place libre dans l'extension | 4 576 | 18 560 |

**Gain mesuré sur l'image : 13 984 octets.** Le tas des zones ne perd rien. Aucune option de compilation changée.

## 2. Ce qui change

- Le jeu garde 44 octets par fichier, dont 34 pour le nom. Nous en gardons 12 : condensé du nom, position, taille.
- `ext191_enter_pso` lit le dossier dans un bloc du tas (19 728 octets), au démarrage, le réduit, puis rend le bloc.
- `ext191_open` : `gdFsOpenG` ne garde du dossier que la position et la taille. On lui donne un dossier d'un seul fichier, sur la pile.
- « . » et « .. » ne sont plus gardés.
- Dossier absent, ou tas plein : table vide. Le jeu cherche alors dans ses propres dossiers, comme avant.

## 3. Deux noms de même condensé

- Le condensé a 32 bits et ne distingue pas les majuscules.
- `zone154.to_ours` calcule le même et refuse de construire l'image si deux noms tombent sur le même condensé, entre nos fichiers ou avec un
  fichier du jeu. Aujourd'hui : aucun, sur les 435 fichiers et tous ceux du jeu.
- Limite : un nom demandé par le jeu mais absent du disque n'est pas contrôlé.

## 4. Un défaut du jeu d'origine, découvert ici

La première image restait dans le téléporteur à l'entrée en ville.

- `pvm_texname_buffer_alloc` (8C033C18) prend au démarrage une liste de 512 textures (0x1800 octets) et ne la met pas à zéro.
  `load_pvm_into_texlist` (8C033C84) n'en efface que la première entrée.
- Avec la table réduite, cette liste tombe dans le bloc que nous venons de rendre : elle contient des morceaux de noms de fichiers.
- Dichotomie sur le bloc : le mot fautif est l'attribut de l'entrée 240 (+0xB44 dans la liste).
- **Preuve sur l'image 429, sans la phase 436** : écrire 0x3431454E dans ce seul mot, à la création de la liste, donne le même blocage.
  Trois autres valeurs (0x41414141, 0x4F425F50, et 0x00C0C0C0, celle de Flycast) passent.
- Le défaut existait donc avant. Sur console, le contenu de cette mémoire au démarrage n'est pas connu : le risque y est possible, pas mesuré.
- Non établi : quel fichier de textures va jusqu'à l'entrée 240, et quel bit de l'attribut bloque.

Deux corrections :
- `ext191_texnames`, à la place de `syMalloc` dans 8C033C18 (mot 8C033C30) : la liste arrive à zéro.
- le bloc du dossier est remis à zéro avant d'être rendu.

## 5. Position d'un fichier

`gdFsGetDirInfoG` (8C375EFC) ajoute 0x96, soit 150. La phase 191 ajoutait 96. Corrigé. Aucun effet vu en jeu.

## 6. Contrôles

- `tests/test_zone191.py`, 9 tests sous qemu : réduction, ouverture, vraie `gdFsOpenG`, dossier absent, tas plein, bloc rendu à zéro, liste de
  textures à zéro, condensés en double refusés.
- Flycast : titre, puis ville. Liste de textures relue à zéro à sa création.
- Banc de charge 343 (quête 494, Jungle Est, quatre personnages, 95 monstres) : 0 refus, creux du tas 106 464 octets, plus grand bloc 104 576.
  La règle demande 64 Ko et 32 Ko. Avant (phase 429) : 106 304 et 89 984 ; les équipes tirées diffèrent.
- Reste à faire : la console.
