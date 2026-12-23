# 466 — Image témoin et fiche de parcours pour la console (phase 356)

_2026-12-23. Master 6828eee, construite avec `--temoin-ta` (doc 436 §7), réglage `gc`. Aucun code de jeu nouveau.
Image : `../scratch/p356/gdi/disc.gdi/disc.gdi`.
Photos des endroits : `../scratch/p356/fiche/`._

## Fiche de parcours

**Avant.** Garde une copie de la VMU. L'image est au format GDI : il faut un lecteur qui le lit.

**À l'écran.** En haut à droite : `TA n o TAILLE`. En ville, tu dois lire `TA 0 0 10F700`, en vert.
- `n` et `o` sont des compteurs de débordements depuis l'allumage. Ils ne redescendent pas.
- Rouge : la puce a manqué de place au moins une fois.
- Si `TAILLE` arrive à `14F700` et que `n` monte encore, il manque des morceaux d'image à chaque affichage.

**Accès rapide.** Pas besoin d'avoir battu les boss. Hors ligne, Episode 2, guichet de la guilde. Prends la quête du tableau. En ville, parle
à la scientifique en blouse blanche, près de la porte du téléporteur. Choisis la zone, puis « Route 1 » : tu y es envoyé tout de suite.

| Ordre | Quête | Choix | Où aller | Charge estimée |
|---|---|---|---|---|
| 1 | — | ville | rester sur place, noter la ligne | — |
| 2 | Ep.II foes of zone 0x12 | Jungle North | salle ronde et fermée, avec des fumées bleues (photo 1) ; faire un tour complet de caméra | **0,92** |
| 3 | Ep.II eastern jungle | Jungle East | chemin entre les fougères, vers la sortie lumineuse (photo 2) | 0,84 |
| 4 | Ep.II eastern jungle | Gol Dragon | l'arrivée ; regarder vers le centre, puis combattre (photo 3) | 0,86 |
| 5 | Ep.II VR Spaceship | Spaceship Alpha | passerelle au-dessus du vide, avec une rampe orange (photo 4) | 0,78 |
| 6 | Dream Messenger | — | Côte de nuit : parler au garçon et à son père, puis téléporteur du bureau du Chef | 0,69 |

Charge : part de la zone de la puce, 1 = pleine. Pour changer d'étage, quitte la quête et reprends-en une. Les compteurs restent.

**À noter pour chaque étage**
1. La ligne `TA` en entier, et sa couleur.
2. Des trous : sol, arbres, eau, murs ou décor qui manquent ou clignotent. Dire où.
3. Des ralentissements : nulle part, un peu, beaucoup. Dire si c'est pendant un combat.
4. Au Gol Dragon : le sol est-il entier, sans plaque noire ? (doc 467 : la console ne devrait pas en avoir.)

Une photo de l'écran suffit. En cas de plantage : l'étage, la difficulté et la dernière chose vue.

## Vérifié dans Flycast

- Construction : « contrôle : OK ». Extension : fin de la bss à 8CFE9140. Le témoin prend un mot du jeu (8C280B70).
- Ligne verte en ville et sur les quatre étages des lignes 2 à 5, atteints par ces quêtes. Flycast ne déborde jamais : le vert n'y prouve rien.
- Suite : 1116 tests, 0 échec, 17 sautés.
- **Pas vérifié** : le départ vers la Côte de nuit par « Dream Messenger ». La scène et les dialogues marchent ; le banc n'a pas réussi à
  prendre le téléporteur. Si ça bloque sur console, le noter et passer.

## Trouvé en préparant la fiche : Jungle Nord à 0,92

- La sonde des phases 316 à 355 posait le joueur à la hauteur de la salle, pas sur le sol. À la Jungle Nord, un des points les plus chargés,
  (100, 0, −690), a été cru sous le sol. C'était faux : son sol est bien à 0 (doc 468).
- Remesuré posé au sol, à l'arrivée et dans 14 salles sur 15 (une sans sol au centre), 8 directions : 0,924 au plus, en (80, 0, −870), salle atteignable. Le doc 464 disait 0,90.
- Cela tient dans la zone (moins de 1), mais **la limite de 0,9 est dépassée** ici, déjà sur master.
- Remède possible : distance de vue de cette carte un peu sous 700 (`zone152.VIEW_MAX`). Non fait : cette phase ne change pas le jeu.
  _Fait en phase 358 (doc 468)._
- Les autres cartes n'ont pas été remesurées posées au sol.
