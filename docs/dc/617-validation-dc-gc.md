# 617 — Validation globale de l'image, Dreamcast contre GameCube (phase 382)

_2026-12-28. Spec : `specs/382-validation-dc-gc/`. Image `../scratch/p470/gdi` (master 77f6b28), serveur copié de `p470/ns`.
Flycast et Dolphin seulement, horloge d'origine : pas d'essai sur console. Aucun code de jeu changé._

## 1. Résultat

- 38 arrêts de chaque côté (deux villes, toutes les zones, les quatre boss de chaque épisode, sept vues en plus) :
  aucune panne.
- Six essais du DC seul, tous réussis (§3).
- **Aucun défaut bloquant, aucune régression trouvée** face à l'image de la phase 392. Trois petits défauts (§2).
- Les huit boss sont menés jusqu'à leur drapeau de victoire, en Normal et en Ultimate (§3 bis).
- Suite complète des tests : 1 479, 0 échec, 17 sautés (essais lents, sur demande).

## 2. Défauts (rapportés, pas corrigés)

| N° | Où | Défaut | Gravité |
|---|---|---|---|
| 1 | Montagne, Ultimate, vue du pont | trouée dans la falaise lointaine : on voit le ciel. Quatre essais sur quatre ; l'image de la 392 a la même | mineur, visuel, déjà là |
| 2 | Dark Falz, à l'arrivée | un tampon de 256 Ko déborde : au moins 384 octets de 0x0FFF écrasent l'en-tête du bloc suivant (8CF0C2E0 chez nous, 8CF8C2E0 dans le jeu d'origine) | **défaut du jeu d'origine**, sans effet vu : ville, Falz, ville, Falz, Forêt 1 sans blocage |
| 3 | Jungle Est, première salle | brouillard vert menthe au lieu de bleu foncé, et plus léger : on voit les monstres de plus loin qu'au GC. Voir ci-dessous | visuel, retrait connu du doc 427. **Corrigé par la phase 383** (doc 620) |

Le n° 2 fait dire « ROMPU » à notre lecture du tas (`LUA_TAS`) après une visite de Dark Falz. À savoir pour les prochaines mesures. Le débordement
n'a pas été mesuré au-delà de 384 octets.

**Le n° 3 vient du jeu, pas du banc.** Trois parties neuves au GC, carte tirée par le jeu (0, 0), entrée directe : à chaque fois l'entrée de
brouillard 69 (couleur 0x152935) est active par-dessus celle de l'étage (26). Au DC, l'entrée 57 de l'étage (0x80FFCF) reste seule. C'est l'une des
collisions de brouillard 68 à 107 retirées au portage : la table du DC n'a que 64 entrées (doc 427 §3). Les autres cartes à zones de ce type
n'ont pas été comparées une à une. Les interrupteurs 100 et 102 n'y changent rien.

## 3. Points du parcours

| Point | Résultat |
|---|---|
| Titre, menus | OK ; mention « Dreamcast Edition », menus propres au DC (NEW GAME, CONTINUE) |
| Choix de l'épisode | OK ; cadres et bouton du DC, écart attendu (doc 532) |
| Création de personnage | OK jusqu'en ville : apparence, AUTO, nom, validation. « AJ » donne HUmar WHITILL des deux côtés. Écarts attendus : bandes du choix de la classe (lot E abandonné, doc 532), clavier du DC (autre ordre des touches). « Exit » efface le nom et reste au clavier : pareil dans le jeu d'origine |
| Pioneer 2 et Labo | OK ; dialogues d'arrivée selon la fiche |
| Zones de l'épisode 1 (Forêt 1-2, Caves 1-3, Mines 1-2, Ruines 1-3) | OK |
| Boss de l'épisode 1 | OK (Dark Falz : arrivée refaite à part, voir §4) |
| Zones de l'épisode 2 | OK, avec les écarts attendus ci-dessous |
| Boss de l'épisode 2 | OK |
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

## 3 bis. Boss battus

| Boss | Un joueur, Normal | Un joueur, Ultimate | À deux, un joueur meurt ou repart |
|---|---|---|---|
| Dragon, De Rol Le, Vol Opt, Dark Falz | oui | oui | pas essayé ici |
| Barba Ray | oui | oui | oui : 15 actions pareilles avant le retour en ville, 20 après |
| Gal Gryphon | oui | oui | oui |
| Olga Flow | oui | oui | oui (attaque 650) : 31 actions pareilles avant la ville, 24 après |
| Gol Dragon | oui | oui | oui : 11 actions pareilles au retour |

- Épisode 1 (`boss.py`) : le banc met les points de vie à 0 dès que le boss est touchable. Les phases, les formes, la mort et le drapeau sont ceux du
  jeu, mais les coups ne sont pas essayés.
- Épisode 2 : le joueur frappe vraiment, avec une attaque forcée et des soins. À deux, B n'est plus soigné : le boss le tue, A le ranime ; tué encore,
  il rentre au Labo et revient. Gol Dragon : A, le chef, rentre en ville et revient.
- Gol Dragon : le banc dit « RATÉ » pour 431 points rendus au boss chez A à son retour. C'est l'affichage passager déjà connu (3 540, doc 564 §8) :
  recalé à la première action, rien de rendu chez B, boss vaincu et drapeau posé sur les deux consoles.
- Olga Flow : avec une attaque de 1 300, le boss meurt avant de pouvoir tuer B une seconde fois. Prendre 650, comme au doc 566.
- Barba Ray était d'abord noté « RATÉ » : le banc comptait une action de trop pour A quand B en a vu une très brève de plus. Coupe corrigée dans
  `barba366.py`, mêmes relevés rejugés.

## 4. Pièges du banc

- Salle noire du Vaisseau Beta : pas un défaut (543 §1).
- Dark Falz noir dans la tournée : le banc recopie la position (0, 0, 0) du GC, hors du décor au DC. Par `visite.py`, l'arrivée est pareille à celle
  du jeu d'origine.
- 31 PV sur les photos du DC, 999 sur celles du GC : posés par le banc.

## 5. Outils et photos

- `tests/jeu/tour382.py` (tournée, épisode 1 complet), `tests/jeu/creation382.py` (création de personnage, une photo par bouton).
- Mesure du brouillard : `../scratch/p382/jungle.py` ; combats : `../scratch/p382/boss.sh`.
- Photos et vidéos, hors dépôt : `photos/validation-382/`.

## 6. Reste

- Refaire les points touchés par la phase 447 (Morfos et Gi Gue) après sa fusion.
- Zones de brouillard de l'épisode 2 : Jungle Est, Tour et Fonds marins portées par la phase 383 (doc 620). Console et modem réels : pas faits.
