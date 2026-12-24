# 518 — The West Tower en ligne (phase 418)

_2026-12-24. Compteurs et tour de l'Est : [516](516-compteurs-east-tower.md) ; carte : [499](499-seabed-02.md) ; Gallon's Shop : [517](517-boutique-gallon.md)._

Troisième quête servie par newserv à la V2.5 (q224, servie sous le numéro **9224**). Aucun opcode neuf, rien de plus dans l'image.

## 1. La quête

- Étages : Labo, 10 (`map_seabed01_02`, variante 28), 17 (Tour, variante 17).
- 55 monstres aux Fonds marins, 66 à la Tour. Fin : salle 0x1E de la Tour, l'Epsilon seul, comme q223.
- Récompense : 5000, 10000, 20000 ou 40000 mésètas selon la difficulté.
- **Hopkins ne demande de l'aide que si The East Tower est finie** (compteur 2, bit 0x20) et si le bit 0x40 est absent. Données à prendre
  sur l'un des trois ordinateurs des Fonds marins, avant la fin de la Tour. La remise à son père pose le bit 0x40.
- Avec les deux bits, son père propose tous ses services dans Gallon's Shop.

## 2. L'outil (`tools/dc/quest416.py`)

- q224 (numéro interne 480) entre dans `COUNTERS`.
- `seabed()` : pour q224 seulement, variante 28 connue et clé 0xC0 gardée à l'étage 10 (le jeu libre la retire).
- Le téléporteur vers l'étage 17 était déjà admis par la chaîne de q494.

Servir : comme la 9223 ([516](516-compteurs-east-tower.md) §3), fichiers `tower/q9224-*` hors du dépôt.
**Au déploiement** : image 24 ou suivante. Une image plus ancienne n'a pas la carte.

## 3. Vérifié

Flycast en ligne, serveur local, image 24, un joueur, difficulté Hard (`tests/jeu/tour416.py --quete 224`).

| Quoi | Résultat |
|---|---|
| Guichet du Labo | « Control Tower », « The West Tower », lancement |
| Téléporteur du Labo | « Seabed Upper », arrivée à l'étage 10 |
| Les trois téléporteurs de l'étage 10 | « Tower », arrivée à l'étage 17 |
| Hopkins et son père | scène entière, demande acceptée (bit 0x20 posé par l'essai) |
| Données | prises au premier ordinateur |
| Epsilon (PV mis à 1, tué à l'arme) | message de fin, retour au Labo |
| Remise au père | compteur 2 : 0x20 puis 0x60, relu sur la carte mémoire (sauvegarde demandée par l'essai) |
| Récompense | 10000 mésètas, retour au salon, aucune erreur du serveur |
| Tas libre | 341 Ko à l'étage 10, 1002 Ko à la Tour |
| Quêtes de l'image | image 24 contre image 23 : 267 fichiers identiques |

La TA de la carte avec ces placements, à quatre : 0,704 ([499](499-seabed-02.md) §3).

## 4. Pas vérifié

- Le trajet à pied : l'essai a posé le joueur près de chaque objet. Portes à clé, vagues et salles de la Tour non parcourues.
- Les deux autres ordinateurs. Les deux tours enchaînées dans une même sauvegarde sans bit posé par l'essai.
- Console. Son. Langues autres que l'anglais. Mort du joueur.
