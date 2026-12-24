# 532 — Écrans de titre et de création au style GC : étude (phase 422)

_2026-12-24. Spec : `specs/422-ecrans-gc/spec.md`. Étude seulement : rien n'est porté._
_Photo : `photos/etude-422-dc-gc.png` (à gauche DC, à droite GC)._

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
| B | Titre : cercles magiques et hexagones animés (`TAdTitleGC`, `TAdTitleTexGC`) | 2,3 Ko | 1,5 à 2 Ko |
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
- **Lots A à E** : pas encore choisis. Rien n'est codé avant ce choix. Recommandé : A à D.

## 6. Pas vérifié

- Le rendu en VQ.
- La VRAM et le tas mesurés en jeu : on sait seulement que chaque planche nouvelle serait plus petite que celle qu'elle remplace.
- Le code GC qui dessine les cercles : repéré, pas encore lu en détail.
