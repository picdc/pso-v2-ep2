# Phase 170 : PNJ équipiers et patchs de PSO solo enhancement

Demande de l'utilisateur (2026-12-20) : réappliquer les patchs faits pour PSO solo enhancement, et en ajouter d'autres.

## Exigences

- FR-001 : les patchs du fork (ExpShare, NoWeaponDrop, NpcRevive, NpcInfiniteItems) s'appliquent à l'exécutable, au choix.
- FR-002 : un PNJ retrouve ses objets du départ en revenant sur Pioneer 2.
- FR-003 : un PNJ ranime le joueur, avec un objet et la commande du jeu.
- FR-004 : empoisonné, paralysé ou confus, un PNJ prend quand même ses mates.
- FR-005 : le même code existe en patch newserv, pour un disque d'origine.
- FR-006 : chaque comportement a un test, et l'original sert de témoin.

## Hors périmètre

Contenu d'Ep1&2. Commandes `$restock` et `$revive` du serveur : elles restent dans le fork.
