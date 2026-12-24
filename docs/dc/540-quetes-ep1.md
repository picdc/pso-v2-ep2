# 540 — Les quatre quêtes hors ligne de l'épisode 1 propres au GC (phase 341)

Le GC a 25 quêtes hors ligne, la Ver.2 en a 21. Les quatre autres sont maintenant dans le menu de la guilde.
Outil : `tools/dc/quest341.py`. Extension : `ext/quest341/`. Tests : `tests/test_quest341.py`, essai en jeu `tests/jeu/quete341.py`.

## 1. Les quêtes

| N° | Nom | Étages | Drapeaux (visible, finie) | S'ouvre quand |
|---|---|---|---|---|
| 15 | Soul of a Blacksmith | Forêts, Cavernes, Dragon | 0x80, 0x81 | 10, 11, 14 et 17 finies |
| 16 | Letter from Lionel | Forêts 1-2, Cavernes 1-2 | 0x82, 0x83 | 1, 2 et 4 finies, Mines ouvertes (0x21) |
| 19 | The Retired Hunter | Ruines 3 | 0x88, 0x89 | 1, 2 et 4 finies, Ruines atteintes (0x30) |
| 22 | Soul of Steel | Mines 2, Ruines 3 | 0x8E, 0x8F | 21 et 23 finies, Ruines atteintes |

Le disque de la Ver.2 a déjà dans son menu les entrées 15, 16 et 19, avec leurs drapeaux, mais ni fichier ni règle pour les ouvrir.
L'entrée 22 n'y est pas du tout.

## 2. Ce qui est fait

- **Scripts** : traduits par `quest216`, chaque langue depuis son propre fichier du GC (japonais, anglais, allemand, français, espagnol).
- **Placements** : fichiers du GC pris à l'octet. Le format est le même (17 des 21 fichiers communs aux deux jeux sont identiques), et toutes
  les classes d'objets et de monstres existent dans les tables du DC pour leur étage. L'outil le revérifie à chaque image.
- **Menu** : 54 entrées sur 64. La 15, que la phase 144 avait remplacée, revient après la 14. La 22 va après la 21, comme au GC.
- **Déblocage** : les règles du jeu (8C22F250) sont refaites depuis leur preuve, avec les quatre règles du GC (802199D8) en plus.
- **Objet** : la Mag Cell de la quête 22 est 030E23 au GC, 030E34 chez nous (« Amplifier of Red » dans la table du GC, phase 187). Le traducteur
  change maintenant aussi le code quand un script **cherche** ou **retire** un objet, plus seulement quand il en donne un.

## 3. Un défaut du traducteur, trouvé en chemin

Un bloc qui contenait un opcode inconnu était pris pour des données et recopié tel quel, sans erreur. Le jeu aurait lu du code GC brut.
Désormais un bloc illisible doit avoir la forme d'une donnée connue (fiche de personnage, texte, tableau de flottants), sinon la quête est refusée.

- Les 26 quêtes de l'épisode 2 déjà traduites passent, et leur traduction n'a pas changé d'un octet : aucune n'était touchée.
- Les 25 quêtes de l'épisode 1 du GC passent aussi, sauf la 6 (opcodes F936, F937 et F93D, propres au GC). Elle est refusée à raison ; le disque
  de la Ver.2 a déjà la sienne.
- Témoin : la quête 3 japonaise du GC, traduite, redonne le fichier du disque de la Ver.2.

## 4. Mesures

Flycast, hors ligne, un joueur. Les conditions sont posées en mémoire ; le reste est fait par le jeu.

| Quête | Au menu après les conditions | Lancée | Récompense, drapeau « finie » | Plus petit tas (étage) |
|---|---|---|---|---|
| 15 | oui | oui | oui | 397 Ko (Cavernes 3) |
| 16 | oui | oui | oui | 1036 Ko (Cavernes 1) |
| 19 | oui | oui | oui | 616 Ko (Ruines 3) |
| 22 | oui | oui | oui | 395 Ko (Ruines 3) |

- Dans la 22, Montague et Elenor accompagnent le joueur, et le chronomètre tourne.
- Image contrôlée : 25 quêtes de l'épisode 1 au menu avec leurs drapeaux, dans les cinq langues ; scripts et placements relus conformes.
- Comparée à l'image de la phase 340 : 701 fichiers de données et de quêtes identiques. Changent : les cinq menus, le programme et
  `ZONE168_CODE.BIN` (même taille). L'image contient aussi la phase 419, qui n'était pas dans celle de la 340.
- Fin de l'extension : 8CFFA740, phase 419 comprise.

## 5. Limites

- **Suite (phase 342, doc 541)** : la 16 a été jouée jusqu'à la récompense. Les 15, 19 et 22 non.
- Dans cette phase, les quêtes n'ont pas été jouées de bout en bout. L'essai prend chaque quête au guichet, passe l'introduction, charge chaque étage, puis pose
  le registre 255 (quête réussie) et va chercher la récompense. Le parcours complet reste à faire à la main.
- La charge du TA n'a pas été mesurée : ce sont les cartes d'origine, à un seul joueur.
- Le jeu a une fonction qui efface les drapeaux des 21 quêtes (8C22F434) et une qui teste si elles sont toutes finies (8C22F460). Elles restent telles
  quelles : elles ignorent les quatre nouvelles.
- Au GC, la 25 demande aussi que la 23 soit finie. La règle de la Ver.2 est gardée.

Mots du jeu modifiés : le détour de 8C22F250.
