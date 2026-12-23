# 467 — Plaques noires du sol de l'arène du Gol Dragon (phase 357)

_2026-12-23. Suite du doc 464 §4. Étude seule : aucun code changé. Brouillon : `../scratch/p357/`._

## En bref

- **Cause : le tri de Flycast dans son réglage par défaut.** Il range les transparences par triangle. Il dessine parfois une couche du
  dessous après celles du dessus, et la première les cache.
- **Pas nos données** : mêmes couches, mêmes hauteurs et mêmes mélanges que dans le fichier du GC.
- **La console ne devrait pas l'avoir** : le jeu lui demande de trier par pixel. Reste à voir sur une vraie console.
- Pour jouer dans Flycast : « Per Pixel » dans les réglages vidéo.

## 1. Les couches du sol

Lues dans `map_boss08n.rel`, de bas en haut :

| Hauteur | Texture | Mélange |
|---|---|---|
| −13 à −10 | 41, qui défile | opaque |
| −10 | 42 | **par l'alpha : elle recouvre ce qui est déjà dessiné** |
| −4 ; −1,9 ; 0,1 | 40, trois couches | additif |
| −2,6 à 2,1 | 1 | additif |

Les quatre couches additives éclairent le sol. Entre elles, l'ordre ne compte pas. Dessinée après elles, la couche 42 les efface : le sol
redevient sombre à cet endroit.

## 2. Preuve

États sauvegardés dans l'arène, relus dans les deux rendus de Flycast, photo à la même image du jeu. Le haut de l'écran est identique.
Part de la zone du sol plus sombre dans le rendu par défaut que dans le tri par pixel (écart de plus de 10 sur 255) :

| Vue | Tout affiché | Sans la couche 42 |
|---|---|---|
| 3 | 7,0 % | 1,1 % |
| 6 | 10,2 % | 1,0 % |
| 21 | 5,7 % | 1,7 % |
| 22 | 7,6 % | 1,7 % |

- Éteindre l'une des neuf autres couches translucides fixes de l'arène ne fait pas disparaître les plaques.
- Le reste, 1 à 2 %, n'est pas expliqué.
- Sur 30 vues, 9 ont plus de 1 % de sol assombri (seuil 18). Aucune plaque équivalente dans l'autre sens, sauf 2,4 % plus clair sur une vue.

## 3. Ce que le jeu demande à la puce

Lu en marche, dans l'arène :
- `FPU_PARAM_CFG` (005F807C) = 27DF77, bit 21 mis : le mode de tri est lu dans le tableau des régions.
- Tableau des régions : bit 29 à 0 sur les tuiles lues, donc tri automatique, par pixel. `ISP_FEED_CFG` (005F8098) : bit 0 à 0.
- `kmi_autosort_state` (8C5B8F30) = 0. Le code décompilé du jeu n'appelle jamais `kmSetAutoSortMode` (8C3C4464).

## 4. Pas de correction

- Sol recoupé plus fin : moins de plaques (doc 464 §4), mais l'arène repasse au-dessus de la place de la puce (1,14).
- Couche 42 rendue opaque : la couche 41, qui défile dessous, ne se verrait plus.
- Rien à corriger pour la console. Le jeu reste tel quel.

Méthode réutilisable : `saveState` et `loadState` de Flycast bloquent s'ils sont appelés dans le rappel `vblank` du Lua ; ils marchent dans
`overlay`. L'émulation peut ensuite être figée à une image donnée pour comparer deux rendus.
