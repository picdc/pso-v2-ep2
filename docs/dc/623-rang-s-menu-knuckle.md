# 623 — Rang S : menu de prix à 30 types, KNUCKLE à mains nues (phase 476)

_2026-12-29. Suite du doc [622](622-rang-s-etude.md), options 1, 2 et 3. Code : `tools/dc/srank476.py`, `ext/srank476/`, `srank275.py`, `srank276.py`,
`srank279.py`. Tests : `test_srank476.py`. Image i476c, Flycast et Dolphin isolés, newserv local. Rien n'a été vu sur console._

## 1. Réponse

- **Le prix de rang S du Défi de l'épisode 1 propose maintenant les 30 types.** Étape 9 jouée jusqu'au prix, avec KNUCKLE puis AXE (§ 3).
- **Le KNUCKLE frappe à mains nues**, comme au GC : mêmes dégâts mesurés dans les deux jeux (§ 4).
- **newserv nomme les cinq armes** pour la V2.5 (§ 5).
- Client : +1 152 octets d'extension et +288 de bss par rapport à i449c, qui n'a pas le voile de la 449. La phase seule : +512 et +256. Marge : 19 104.

## 2. Menu de prix

- `award_item_text_ids` (8C291B88) passe de 26 à 31 entrées. Les cinq neuves sont les numéros de fiche 0x338 à 0x33C, qui sont aussi ceux des textes.
- Borne de la boucle de `TObjItemNameSelect_ctor` : 26 → 31 (8C1746CE).
- **Défaut du Ver.2 d'origine, trouvé à l'écran.** Le menu était créé avec 25 places pour 26 lignes (8C17466A). La dernière ligne était refusée sans bruit : le type
  0x88, **J-CUTTER**, n'était jamais proposé. La capacité passe à 31 : J-CUTTER apparaît aussi. Le doc 622 disait 25 types offerts ; c'était 24.
- Confirmation (F86C), « You received <award item> » et remise (F867) lisent la même table. Aucun code neuf.
- Écart voulu au GC : le GC réserve les cinq types ajoutés au Défi de l'épisode 2 (décision de l'utilisateur, doc 622 § 9).

## 3. Partie de Défi jusqu'au prix

Équipe « Challenge » en ligne, étape 9 en solo (`c8819`, script d'origine de newserv), un joueur.

| Forcé par le banc | Joué par le jeu |
|---|---|
| temps des étapes 1 à 8 (2 000 s chacune) | gabarit de personnage, chrono, script de l'étape |
| chrono avancé de 1 800 s | temps total 4:57, rang S |
| passage direct à l'étage de Dark Falz | retour en ville, guichet, « You have cleared Stage9 » |
| état « mort » de Dark Falz | menu, nom, confirmation, remise, retour au salon |

- KNUCKLE choisi : « You received A KNUCKLE. », objet `008C…` dans la fiche.
- AXE choisi : objet `008D…` ; au retour, le serveur lit « AXE (A) ». Console toujours en ligne.
- Étapes ouvertes dans un dossier de quêtes propre au banc (conditions des JSON retirées). Le newserv servi n'a pas changé.
- Photo : `photos/476-rang-s/menu-prix-knuckle.png`.

## 4. KNUCKLE

**Au GC** (fabrique 8036212C) : une arme de rang S sans modèle, avec trois méthodes propres.

| Méthode | Effet |
|---|---|
| équipement (80362048) | vitesse d'attaque × 1,2 |
| retrait (8036201C) | vitesse × 1 |
| coup (80362074) | étincelle 0x1D0 au poing ou au pied qui frappe |

**Au DC** : `ext476_knuckle_create` crée la même chose sur la base du rang S (`TItemWpnOriginalName`). Nom choisi et spéciaux restent donc ceux du rang S. Une
copie de sa table de méthodes reçoit ces trois méthodes et un dessin vide. L'étincelle suit la table de `TItemWpnHand`, la classe des mains nues du Ver.2.
- Genre 0 (poings), sons du groupe 0x0F. Au GC, KNUCKLE a aussi les sons du groupe 0x0F.
- Stats « ep » et prix de vente : toujours ceux d'une arme de rang S (0x84). La suite complète a attrapé un premier essai où l'ATP tombait à 500.
- Un KNUCKLE déjà sauvegardé reste valable : son code ne change pas.

Coups sur un monstre de la Forêt 1, 1 300 d'ATP forcés, 15 unités de distance, 900 trames, bouton pressé en continu :

| | GC, dégâts | DC, dégâts | GC, écart entre coups | DC, écart entre coups |
|---|---|---|---|---|
| Attaque normale | **280** | **280** | 49 à 57 trames | 36 à 60 trames, avec des trous |
| Attaque forte | **529** | **529** | 56 à 72 trames | 60 à 72 trames, avec des trous |

- Les trous du DC viennent des coups manqués ou coupés par le monstre ; le banc du DC ne presse que toutes les 12 trames. La cadence n'est donc comparée qu'à peu près.
- Un coup à 419 au DC (une fois et demie 280) : sans doute un coup critique. Aucun dans les 17 du GC.
- Gestes et étincelle : `photos/476-rang-s/knuckle-dc-gc.png` (DC en haut, GC en bas).

## 5. Noms au serveur

- Branche locale `phase476-srank-names`, commit 109ea4de0, partie de 2cf5e3355. **Jamais poussée.** `feature/dc-v25` n'a pas changé.
- Pour la V2 avec la table V2.5 chargée, les codes 0089 à 008D sont décrits avec les noms GC 00A5 à 00A9. Aucun objet d'origine du Ver.2 n'a ces codes. Seul le texte
  change, jamais l'objet.
- Vu dans le journal : « Jellen SWORDS (SPEC) », « Tempest LAUNCHER (SPEC) », « Berserk CARDS (SPEC) », « Hell KNUCKLE (SPEC) », « Gush AXE (SPEC) ».
- Limite : la commande `$item` par le nom ne les connaît pas ; par le code, oui.
- `ItemPMT-dc-v25.prs` change (genre du KNUCKLE). À livrer avec l'image : copie prête dans `../scratch/p476/export/`, hors dépôt.

## 6. Mémoire et TA

- q494, un joueur et trois PNJ, sept étages : 0 refus, creux au plus bas **124 480** octets, comme à la phase 449. Banc arrêté par sa limite de 40 minutes pendant les combats du
  dernier étage relevé. Image i476b : seules des données d'objets la séparent de i476c.
- q494 sur l'image i476c, un joueur et trois PNJ, étages 2 et 3 seulement : TA **0,619** au plus, 0 refus, quête finie et récompense reçue. Les autres étages
  n'ont pas été remesurés : cette phase n'ajoute rien au dessin (le KNUCKLE n'a pas de modèle).
- KNUCKLE en combat, un joueur, Forêt 1 : TA 0,075.

## 7. Pas vérifié

- Une partie de Défi réellement gagnée, sans rien forcer. Le prix à plusieurs joueurs.
- SWORDS, LAUNCHER et CARDS choisis au menu : vus dans la liste, pas remis.
- Les spéciaux du KNUCKLE en combat. La console réelle.

Brouillon : `../scratch/p476/` (`defi3.py`, `dcf.py`, `gcf.py`, `dcx.py`, `enligne476.py`).
