# 631a — Image de diagnostic pour une vraie Dreamcast (phase 485)

## 1. Le besoin

- Premier essai sur console (image p477/gdi-93) : la ville de l'épisode 2 se fige au chargement, le son continue. Flycast ne montrait rien.
- Sans câble de débogage, il faut que le jeu dise lui-même où il s'arrête. Une photo de l'écran suffit.

## 2. Ce que fait l'image

- `ext/diag485/` écrit du texte dans l'image affichée, pendant l'interruption vidéo. Pas de code du jeu modifié : mots de données et
  traitants d'exception du SDK.
- Pendant un chargement : derniers fichiers ouverts, PC, PR, pile des appels. Le texte part 20 s après le dernier fichier.
- Exception : fond rouge, code, PC, PR, SP, adresse fautive, registres. Le jeu s'arrête là.
- Blocage sans exception : le compteur `B` monte et `PC` dit où tourne le programme.
- La couleur du bord change à chaque fichier.
- La fiche de lecture (`FICHE.md`) est livrée à côté de chaque image.

## 3. Les images

Branches jamais fusionnées ; images dans `scratch/p485/`, hors dépôt.

| Image | Branche | Base | Usage |
|---|---|---|---|
| diag2 | `phase485-diag` | 9eb4899 | avec le défaut de la phase 484 |
| diag-corrige | `phase485-diag-corrige` | phase 484, 617c9d6 | remplacée |
| diag-i2 | `phase485-diag-i2` | 3cdd41c | remplacée : i2 avait encore des fautes |
| diag-i3 | `phase485-diag-i3` | c240a9a | remplacée : plante au premier butin en jeu libre de l'épisode 2 (doc 633) |
| diag-i4 | `phase485-diag-i4` | master 4998b0c, phase 487 | remplacée : expérience fausse à la victoire sur Olga Flow (doc 634) |
| **diag-i5** | `phase485-diag-i5` | master 6c3a774, phase 488 | **celle à essayer** |

`scratch/p485/diag/` est périmée : les lignes de pile y étaient vides.

## 4. Contrôles

- diag2 en strict : exception 0E0, PC 8C3A49A8, PR 8C3CD8DC, adresse 8C7FECFE, dernier fichier `MAP_LABO00_00D.REL`. C'est le défaut
  corrigé par la phase 484 (doc 630).
- Instruction illégale et boucle sans fin provoquées : affichées comme prévu (boucle essayée sur diag2 seulement).
- diag-i3 : 75 854 matériaux, 0 mal aligné. En strict, sans exception : villes des deux épisodes, Fonds marins haut, arènes du Gal
  Gryphon, de Barba Ray, du Gol Dragon et d'Olga Flow. Combats non joués.
- diag-i4 : 75 854 matériaux, 0 mal aligné. En strict, sans faute : mêmes villes et arènes que diag-i3, plus des monstres tués et des caisses
  cassées aux étages 1, 3 et 6 de l'épisode 2. Exception provoquée affichée comme prévu.
- diag-i5 : 75 854 matériaux, 0 mal aligné. Mêmes essais en strict que diag-i4, sans faute. Exception provoquée affichée comme prévu.
  Le combat d'Olga Flow n'est pas rejoué sur cette image : il l'est sur l'image de jeu (doc 634).

## 5. Limites

- Rien n'a encore été vu sur une vraie console : ni le texte, ni la couleur du bord.
- Le coût en temps du texte n'est pas mesuré : ne pas juger la fluidité sur cette image.
- Jusqu'à diag-i3, la fin d'un ancien texte plus long restait à droite des noms de fichiers. Corrigé dans diag-i4.
- Dans un banc accéléré, Flycast peut garder l'écran de chargement sur les photos. À vitesse normale, ou avec `rend.EmulateFramebuffer`, le jeu
  s'affiche bien.
- Si l'interruption vidéo ne tourne plus, rien ne s'affiche.
