# 516 — Compteurs de quête et The East Tower en ligne (phase 416)

_2026-12-23. Étude : [513](513-boutique-gallon-etude.md) §9 ; sauvegarde : [411](411-sauvegarde-socle.md) ; épisode 2 en ligne : [316](316-ep2-en-ligne.md)._

Première quête servie par newserv à la V2.5. Elle n'est pas dans l'image : l'image ne reçoit que deux opcodes.

## 1. Les compteurs

- Au GC, chaque personnage a 16 compteurs de quête de 32 bits. Ici, ils sont dans le bloc d'extension de `PSO_V25__SYS`, à +0xD3C.
- Place prise sur la réserve : taille et version du bloc inchangées. Les blocs d'avant ont des zéros, comme un personnage neuf.
- Ils partent sur la carte mémoire à la sauvegarde suivante, comme le reste. newserv ne les connaît pas : rien à faire côté serveur.

| Opcode | GC | Effet |
|---|---|---|
| F8E1 `counter_get i o` | F925 | R[o] = compteur R[i] ; 0 hors de 0 à 15 |
| F8E2 `counter_set i v` | F926 | compteur R[i] = R[v] ; rien hors de 0 à 15 |

Code : `ext/quest416`. Traduction : `tools/dc/quest216.py`, seulement pour les quêtes nommées dans `COUNTERS`. Les autres gardent
l'ancienne traduction (lecture 0, écriture retirée) : leurs fichiers ne changent pas.

Emploi connu : compteur 2, bit 0x20, posé quand Paganini reçoit les données de la tour de l'Est. Gallon's Shop le lit.

## 2. The East Tower (q223)

- Étages : Labo, 5 (carte de la Jungle), 17 (Tour, variante 17).
- Hopkins (type 0x31) : même classe et même modèle au DC. Paganini (0xF5) : modèle du GC seul, remplacé par un vieil homme (0x0D).
- Fin : la salle 0x1E de la Tour vidée (l'Epsilon seul). Récompense : 5000, 10000, 20000 ou 40000 mésètas, comme au GC.

## 3. Servir la quête

`tools/dc/quest416.py` écrit trois fichiers pour newserv, **hors du dépôt** : `tower/q9223-dc-e.bind`, `q9223-dc.datd`, `q9223.json`.

    python3 -I tools/dc/quest416.py --gc-files disc/extract/files --map IMAGE/work/map --work TRAVAIL --out newserv/system/quests

- Numéro 9223, car 223 désigne déjà la version GC, d'un autre épisode.
- `ClientCustomizationOnly` : cachée aux disques d'origine. `AvailableIf: V_NumPlayers == 1` : un seul joueur. Condition levée par la phase 348 ([547](547-tours-a-deux.md)).
- Au jeu : partie « Ver.2 Episode 2 », guichet du Labo, « Control Tower », « The East Tower ».
- **Au déploiement** : il faut l'image 21 ou une suivante. Une image plus ancienne n'a pas les deux opcodes : la quête se lance, mais
  parler à Hopkins ferait exécuter un opcode vide.
- Texte en anglais seulement.

## 4. Vérifié

Flycast en ligne, serveur local, image 21, un joueur, difficulté Hard (`tests/jeu/tour416.py`).

| Quoi | Résultat |
|---|---|
| Opcodes, bornes, reste du bloc | qemu, `tests/test_quest416.py` : conformes |
| Guichet du Labo | « Control Tower », « The East Tower », lancement |
| Hopkins, Paganini | scène entière, demande acceptée |
| Étages 5 et 17 | chargés ; tas libre 821 Ko et 1005 Ko |
| Epsilon (PV mis à 1, tué à l'arme) | salle vidée, message de fin |
| Données de recherche, retour au Chef | reçues ; discours |
| Paganini, données en main | compteur 2 : 0 puis 0x20 |
| Récompense | 10000 mésètas, puis retour au salon, sans erreur du serveur |
| Sauvegarde | compteur 2 = 0x20 relu sur la carte. **Autre partie** : bit posé par l'essai, sauvegarde demandée par l'essai |
| Quêtes de l'image | image 21 contre image 20 : 267 fichiers identiques, 2 fichiers différents (exécutable, code de zone) |

- Après la mort de l'Epsilon, le script attend un joueur **qui court** (F88A rend 3). Rester immobile ne déclenche rien : c'est le script du GC.
- Resté 20 secondes au salon, le jeu n'a pas sauvegardé seul. Couper la console à ce moment perd le compteur, comme le reste.

## 5. Pas vérifié

- Hopkins à la partie suivante, une fois le compteur relu.
- TA. Console. Son. Langues autres que l'anglais.
- La Tour niveau par niveau : l'essai a posé le joueur au sommet. Les 51 autres monstres ne comptent pas pour la fin.
- Mort du joueur dans la quête. Deuxième joueur refusé (`AvailableIf`) : non essayé.
