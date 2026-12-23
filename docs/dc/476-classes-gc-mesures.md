# 476 — Classes GC : mesures et fin du lot (phase 376)

_2026-12-23. Suite du doc [475](475-classes-gc-reseau.md). Flycast, image complète `gc`. Vrai joueur de la classe : le numéro est relu
dans l'objet du joueur (9, 10 ou 11)._

## 1. Défaut trouvé : des équipiers invisibles dans la q216

Équipe : HUcaseal, FOmar, RAmarl, FOmar. Quête q216, Jungle Est (7:4). **Trois équipiers n'apparaissaient pas**, sans erreur.

- Le jeu lit six petits modèles par personnage (proportions), puis **en fait une copie** pour les reloger (8C1409A0).
- Pour FOmar : 98 Ko lus au plus, puis presque autant de copie. Il restait 87 840 octets. L'allocation échoue, et le jeu réessaie à chaque trame.
- Un seul personnage se charge à la fois : les suivants attendent aussi. État inchangé pendant 4 000 trames de suivi.
- Les classes d'origine passaient de justesse : 100 128 octets libres avant une copie d'environ 83 Ko pour FOnewm. RAcaseal
  demande 94 Ko à chaque fois : le blocage est possible sans les classes GC. Calculé, pas essayé.

**Remède**, `ext/petits376`, dans toutes les images de `image260` : les modèles sont relogés **dans le fichier lu**, sans copie.
Le jeu les libère de toute façon à la fin. Un fichier abîmé met fin à la requête, car on ne reloge jamais deux fois.

| q216, 7:4, quatre joueurs | Avant | Après |
|---|---|---|
| Équipiers GC chargés | non | oui |
| Tas, équipe chargée (GC, et classes d'origine) | bloqué à 87 840 | 192 480 pour les deux |
| Tas au plus bas, pendant le chargement | ~17 Ko avec FOnewm (calculé) | 87 840 en GC, 100 128 en classes d'origine |

- **Une fois l'équipe chargée, le tas reste au-dessus de 150 Ko.** Pendant le chargement d'un équipier, il passe dessous quelques
  trames. C'était déjà le cas, en pire, avec les classes d'origine.
- **Aucune allocation n'échoue pendant ce creux.** Compteur posé sur `syMalloc` (essai seulement), quatre joueurs, q216 : 0 refus sur
  quatre arrivées (7:4, 9:5, 6:2, puis 7:4), équipiers tous chargés. Le même compteur donne 627 refus sur l'image d'avant.
- Le tas change d'un essai à l'autre au même endroit (192 480 ou 403 104). La cause n'est pas cherchée ; on garde le plus petit.
- q216, 9:5 et 6:2 : 529 344 et 487 424 au plus bas. Tas des objets : 256 856 au plus bas.

## 2. TA

Limite demandée : 0,9 (volume estimé / 0x10F700).

| Jungle Nord (6:2), jeu libre, quatre joueurs | Pire vue |
|---|---|
| HUcaseal, FOmar, RAmarl, FOmar | **0,997** (0,948 à 0,997 selon le point d'arrivée) |
| Quatre FOmar | 0,961 |
| Classes d'origine de même type | 0,979 (0,925 à 0,979) |

**La limite de 0,9 est dépassée**, avec ou sans les classes GC, sans débordement. Elles ajoutent 0,02 à 0,04. La Jungle Nord est
confiée à Lieux (phase 358). Dans q216, 7:4 : 0,87 (GC) et 0,85 (classes d'origine), avec peu de vues.

## 3. Autres contrôles

| Point | Résultat |
|---|---|
| Quêtes | 2 490 fichiers, dont deux seulement diffèrent de l'image 374 : le code de l'extension et `DP_ADDRESS.JPN` |
| Fin de Dark Falz | bon personnage, bonne place, bon mouvement pour les trois classes. Scène lancée par appel de 8C23BA54 après une vraie victoire : seul hors ligne, le jeu ne la joue pas |
| Vestiaire (« DRESSING ROOM ») | RAmarl : dix coiffures, 18 costumes, validation. Les deux autres classes : pas essayées |
| Matériaux (`ext296_limite`) | 250 pour FOmar et RAmarl, 150 pour HUcaseal : déjà fait en 372 |
| `--sauvegarde v2`, `--equilibrage ep` | classes absentes : `tests/test_classes372.py` (`test_choix`). Pas d'image construite |
| Fiche recopiée du GC | `tools/fiche_gc_dc.py convertir … --classes-gc` accepte les classes 9 à 11. Sans l'option, refus comme avant |

Marge de l'extension : 39 488 octets (39 872 avant ; phase 378 comprise).

## 4. Pas vérifié

- PNJ équipiers en combat à côté d'une classe GC. Les équipiers des mesures sont créés par le message 0x69, comme les PNJ.
- Modes Battle et Challenge avec ces classes.
- Quatre vraies consoles en ligne : les équipiers sont créés en mémoire.
- La console.

Tests : `tests/test_petits376.py`, `tests/test_fiche220.py`. Mesures hors dépôt : `../scratch/p372/mesure376.py`, `../scratch/p374/`.
