# 532 — Écrans de titre et de création au style GC (phase 422)

_2026-12-24. Spec : `specs/422-ecrans-gc/spec.md`. Lots A à D portés ; lot E abandonné._
_Photos dans `photos/` : `etude-422-dc-gc.png`, `ecrans-422-avant-apres-gc.png`, `titre-422-dreamcast-edition.png`._
_Les sections 1 à 4 sont l'étude ; le résultat est aux sections 6 à 8._

## 1. En bref

- Une bonne part est un **échange d'images** : les planches GC portent les mêmes noms et la même découpe que celles du DC.
- La **VRAM ne bloque pas** : les planches DC sont non compressées. En VQ, celles du GC prennent moins de place.
- La limite est l'extension : 8 256 octets libres après la phase 423.
- Les lots A à D (titre, création turquoise, menus d'avant-partie) devraient y tenir. Le lot E (choix de la classe) ne tient pas en plus.

## 2. Ce qui diffère

| Écran | Dreamcast | GameCube |
|---|---|---|
| Titre | planète, étoiles, « Ver.2 » | code qui défile, hexagones, cercles magiques, « EPISODE I&II » |
| Menus d'avant-partie | bandeau bleu clair, fond d'hexagones bleus | titre orange, filets bleus, fond quadrillé |
| Création : menus | hexagones bleus | mêmes menus, mêmes places, en turquoise |
| Création : choix de la classe | douze bandes verticales | liste par métier à gauche, portrait et description à droite |

## 3. Images

Tailles une fois décompressées. VQ : 18 Ko pour 256 × 256, 6 Ko pour 128 × 128, 68 Ko pour 512 × 512 (calcul, pas encore converti).

| Planche | DC | GC | Remarque |
|---|---:|---:|---|
| Titre | `S256_1ST_TITLE`, 918 Ko | `Title_eng`, 984 Ko ; environ 720 Ko si le fond, les hexagones et les cercles sont en VQ | huit images de fond aux mêmes noms |
| Fond des menus | `F256_AD_PIC`, 656 Ko | `f256_ad_pic_2`, environ 100 Ko en VQ | mêmes noms, même découpe |
| Titres des menus | `F256_AD_TITLE`, 525 Ko | `f512_midashi_eng`, environ 135 Ko en VQ | autre découpe : code à écrire |
| Création | `CCCONSOLE`, 1 574 Ko | `hexback0` à `hexback5` : mêmes noms | échange direct |
| Choix de la classe | `cs_parts0` à `cs_parts4`, 655 Ko | sept planches de portraits, trois de fond, trois de mots : environ 240 Ko en VQ | autre découpe |

Le VQ abîme les textes et les traits fins. Ce qui se verrait restera en 16 bits.

## 4. Code

Taille GC lue dans le DOL. Taille extension : **estimation**, à partir du code DC des mêmes classes et de l'option de la phase 423.

| Lot | Contenu | Code GC | Extension, estimation |
|---|---|---:|---:|
| A | Titre : fond et logo | 0,5 Ko | 0,3 à 0,5 Ko |
| B | Titre : cercles magiques et hexagones animés (80335CB8, 80335EB0 ; `TAdTitleGC` est le titre des menus, lot D) | 2,3 Ko | 1,5 à 2 Ko |
| C | Création en turquoise : images et couleurs | — | 0,1 à 0,3 Ko |
| D | Menus d'avant-partie : titre orange, filets, fond | non isolé | 2 à 4 Ko |
| E | Choix de la classe (`TChCrTag*` et effets) | environ 10,5 Ko | 6 à 8 Ko |

A + B + C + D : 4 à 7 Ko, pour 8,1 Ko libres. Avec E : 10 à 15 Ko.

Pas proposé : le reste des 33 classes `TAd*GC` (partie à plusieurs, réglages du téléviseur, réseau du GC). Rien d'équivalent sur DC.

## 5. Décisions de l'utilisateur (2026-12-24, relayées par la coordination)

- **Logo** : « EPISODE I&II », comme au GC.
- **Ligne légale** : celle du DC. Celle du GC est effacée du fond.
- **Mots du menu du titre** : ceux du DC (« NEW GAME », « CONTINUE »).
- **Phase 423** : aucune autre source en froid. Le lot E ne tient donc pas avec A à D.
- **Lots** : A, B, C et D portés ; E abandonné. Si la marge ne suffit pas, le lot le moins utile est retiré.
- **Compilation** : on ne touche plus aux options (rien n'est encore essayé sur console).
- **« DREAMCAST EDITION »** sous « EPISODE I&II », pour distinguer cette version (demande directe de l'utilisateur, 2026-12-24).

## 6. Ce qui est porté

Code : `ext/ecrans422/ecrans422.cpp`, lié avec `ext/carte299`. Images : `tools/dc/ecrans422.py`. Tests : `tests/test_ecrans422.py`.
Les fichiers du disque gardent leurs noms ; seul leur contenu change.

| Lot | Porté |
|---|---|
| A | Fond, logo. Ligne légale du GC effacée ; celle du DC passe dans une place vide de `f256_ad` |
| B | Cercles : un tour en 900 images, éclat blanc toutes les 300. Éclair qui passe derrière le fond percé d'hexagones |
| C | `hexback0` à `hexback5`, hexagones et cadres de `y256_cc04`. Aucun code |
| D | Quadrillage, cercles de code (cinq images), titre orange qui se rejoint en dix images, filets du haut et du bas |

- **Filets** : le moteur `TAdDrawLineCtrl` et son fichier `AdDrawLineTask.prs` existent des deux côtés. Le jeu 3 du DC (13 traits)
  n'est jamais créé. Il reçoit les jeux 8 et 9 du GC (7 + 6 traits). Même taille de fichier.
- **Titres** : DC « GAME DIFFICULTY », « SELECT MODE », « SELECT A MEMORY CARD », « OPTIONS » deviennent
  « SELECT GAME LEVEL », « SELECT GAME MODE », « SELECT MEMORYCARD », « OPTIONS ».
- **« DREAMCAST EDITION »** : dessiné avec Liberation Serif Bold (licence OFL), au dégradé de « EPISODE I&II », avec sa lueur.
  Le motif est dans `tools/dc/edition422.txt`. Rien ne vient d'un disque.
- **Éclat du logo** (particules) : deux mots de données, pour le mettre entre « PHANTASY STAR » et « ONLINE » comme au GC.
- Restent au DC : le choix de la classe (lot E, abandonné), les cadres et l'emplacement des menus, les boutons.

### Deux pièges

- `njQuadTextureStart` lit le mélange de couleurs. Il faut donc régler l'additif **avant** de l'appeler.
- Une série de quads doit être fermée (`njQuadTextureEnd`) avant d'en ouvrir une autre. Sinon seule la dernière se voit.

Le test contrôle les deux.

## 7. Mesures (Flycast, image complète)

| | Avant | Après |
|---|---:|---:|
| Extension, marge | 8 256 octets | 4 672 octets (coût 3 584) |
| VRAM des textures, du titre aux options | 3 419 904 octets | 2 500 352 octets (−919 552) |
| TA, pic sur le titre | 0,030 | 0,030 |
| TA, pic dans les menus | 0,043 | 0,032 |

- Les textures sont chargées ensemble : la VRAM est la même sur le titre et dans les options.
- `S256_1ST_TITLE` fait 726 400 octets une fois décompressé. Le tampon du jeu en fait 1 048 576.
- `CCCONSOLE.PVM` garde sa taille : la VRAM de la création ne change pas.
- Le code neuf garde l'option habituelle, `-O4`.

## 8. Pas vérifié

- La vraie console.
- « NOW DIALING » (connexion) garde le bandeau du DC : ce n'est pas la même classe.
- Le choix de l'épisode affichait « SELECT GAME MODE », comme le mode. Corrigé en phase 466 : « SELECT EPISODE » du GC, cinquième rangée de la planche, 0 octet de VRAM (doc [610](610-ultimate-terminaux-ecran-episode.md)).

## 9. Correctif : le tampon des noms de textures débordait (phase 449, 29 décembre 2026)

- **Cause.** Les 34 textures de ce module avaient toutes pour nom la même chaîne constante, « ext422 » (7 octets avec le zéro). Au
  chargement, le jeu recopie à cette adresse le nom lu dans le PVM (champ de 28 octets), et écrase la suite.
- **Relevé sur l'image 448** (mémoire, en jeu) : le tampon contient « f256_backtext0508 ». Les constantes qui suivent, « Items » et
  « fe_obj_komo.nj », sont abîmées.
- **Effet vu** : le menu d'objets de quest417 affiche « cktext0508bj_komo.nj » au lieu de « Items ».
- **Pas d'effet sur les rais de lumière** : `TBinModel_load_bml` prend les modèles par leur rang, le nom n'est pas lu. Avant comme
  après, 13 rais en Jungle Est, 2 en Montagne, 4 sur la Côte (q494).
- **Phases passées.** Les 61 images gardées de la 422 à la 473 ont toutes ces deux mêmes chaînes après le tampon : aucune mesure
  n'est faussée, seulement ce titre. L'image d'essai i449a est la seule où le débordement touchait autre chose (le voile de la 449).
- **Correction** : un tampon de 32 octets (extension : +32 octets, aucun mot du jeu modifié), contrôlé par `test_noms_des_textures`.
- **Écrans** (i448a et i449c) : titre, choix du mode, de l'épisode et de la difficulté (quatre positions du curseur) identiques au
  pixel. Même VRAM de textures. Ailleurs, petits écarts d'animation des cercles.
- **Rais de lumière** : photographiés avec et sans leur dessin, en Jungle Est, en Montagne et sur la Côte ; ils sont là sur les deux
  images.
- **Banc** : l'écran de difficulté se saute si seul « Normal » est débloqué. Pour la photo, il a été ouvert de force en mémoire.
- **À savoir** : tout `NJS_TEXNAME` chargé par le jeu doit pointer sur 28 octets au moins, en mémoire modifiable.
