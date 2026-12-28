# 617 — Validation globale de l'image, Dreamcast contre GameCube (phase 382)

_2026-12-28. Spec : `specs/382-validation-dc-gc/`. Image `../scratch/p470/gdi` (master 77f6b28), serveur copié de `p470/ns`.
Flycast et Dolphin seulement, horloge d'origine : pas d'essai sur console. Aucun code de jeu changé._

## 1. Résultat

- 38 arrêts de chaque côté (deux villes, toutes les zones, les quatre boss de chaque épisode, sept vues en plus) :
  aucune panne.
- Six essais du DC seul, tous réussis (§3).
- **Aucun défaut bloquant, aucune régression trouvée** face à l'image de la phase 392. Deux petits défauts (§2).
- Les boss sont vus à l'arrivée et sur 16 s ; ils n'ont pas été battus dans cette phase.

## 2. Défauts (rapportés, pas corrigés)

| N° | Où | Défaut | Gravité |
|---|---|---|---|
| 1 | Montagne, Ultimate, vue du pont | trouée dans la falaise lointaine : on voit le ciel. Quatre essais sur quatre ; l'image de la 392 a la même | mineur, visuel, déjà là |
| 2 | Dark Falz, à l'arrivée | un tampon de 256 Ko déborde : au moins 384 octets de 0x0FFF écrasent l'en-tête du bloc suivant (8CF0C2E0 chez nous, 8CF8C2E0 dans le jeu d'origine) | **défaut du jeu d'origine**, sans effet vu : ville, Falz, ville, Falz, Forêt 1 sans blocage |

Le n° 2 fait dire « ROMPU » à notre lecture du tas (`LUA_TAS`) après une visite de Dark Falz. À savoir pour les prochaines mesures. Le débordement
n'a pas été mesuré au-delà de 384 octets.

**À trancher** : Jungle Est, première salle. Fond vert au DC, bleu au GC. Deux causes possibles : les zones de brouillard 68 à 107, retirées faute de
place dans la table du DC (doc 427), ou le banc GC, qui garde les objets d'une autre carte (doc 543 §1). Il faut une carte tirée par le jeu.

## 3. Points du parcours

| Point | Résultat |
|---|---|
| Titre, menus | OK ; mention « Dreamcast Edition », menus propres au DC (NEW GAME, CONTINUE) |
| Choix de l'épisode | OK ; cadres et bouton du DC, écart attendu (doc 532) |
| Création de personnage | OK jusqu'au visage ; le choix de la classe garde les bandes du DC, écart attendu (lot E abandonné, doc 532). Nom et validation pas essayés |
| Pioneer 2 et Labo | OK ; dialogues d'arrivée selon la fiche |
| Zones de l'épisode 1 (Forêt 1-2, Caves 1-3, Mines 1-2, Ruines 1-3) | OK |
| Boss de l'épisode 1 | OK (Dark Falz : arrivée refaite à part, voir §4) |
| Zones de l'épisode 2 | OK, avec les écarts attendus ci-dessous |
| Boss de l'épisode 2 | OK à l'arrivée |
| À deux, Temple Alpha, le second en cours de partie | réussi : 88 monstres sur 88, consoles d'accord |
| À deux, Forêt 1 | réussi : 59 sur 59 |
| Quête de l'épisode 1 (q186) | finie, récompense ; creux du tas 508 544, 0 refus |
| Quête de l'épisode 2 (q498) | finie, récompense |
| Un joueur et trois PNJ (q502, étage 5) | réussi ; creux 406 560, 0 refus |
| Sauvegarde | conversion, écriture, rechargement : 0 faute, ancien fichier intact |

0 « Ignored error » dans les essais en ligne. TA à un joueur, au plus : 0,368 dans l'épisode 1 (De Rol Le), 0,788 dans l'épisode 2 (Jungle Est, pire vue).

**Écarts attendus** (choix déjà faits) : brouillard court de la Montagne (464), lointain vert menthe de la Jungle Est (520), eau opaque des
Fonds marins, brume du CCA (543), ombre ronde du DC, capsules de message du mode solo absentes au Temple et au Vaisseau (282 ; objet reconnu à la
photo, pas à son numéro), placement des actions dans la palette.

## 4. Pièges du banc

- Salle noire du Vaisseau Beta : pas un défaut (543 §1).
- Dark Falz noir dans la tournée : le banc recopie la position (0, 0, 0) du GC, hors du décor au DC. Par `visite.py`, l'arrivée est pareille à celle
  du jeu d'origine.
- 31 PV sur les photos du DC, 999 sur celles du GC : posés par le banc.

## 5. Outils et photos

- `tests/jeu/tour382.py` (tournée, épisode 1 complet), `tests/jeu/creation382.py` (création de personnage, une photo par bouton).
- Photos et vidéos, hors dépôt : `photos/validation-382/`.

## 6. Reste

- Refaire les points touchés par la phase 447 (Morfos et Gi Gue) après sa fusion.
- Trancher la teinte de la Jungle Est. Console et modem réels.
