# 517 — Gallon's Shop en ligne (phase 417)

_2026-12-24. Étude : [513](513-boutique-gallon-etude.md) ; pile de 99 : [515](515-pile-photon-drop.md) ; compteurs et quête servie : [516](516-compteurs-east-tower.md)._

Deuxième quête servie par newserv à la V2.5 (q204, servie sous le numéro **9204**). L'image ne reçoit que six opcodes.
Prix, paliers et conditions du GC gardés ; la Photon Sphere n'est offerte qu'au dernier palier, comme au GC.

## 1. Opcodes neufs (`ext/quest417`)

| Opcode | GC | Effet |
|---|---|---|
| F8E9 `item_open` | F92A | ouvre la liste du sac |
| F8E3 `item_pick o` | F92C | attend le choix ; R[o] = id de l'objet, -1 si annulé ou sac vide |
| F8E4 `item_info i o` | F93A | R[o..o+11] = les 12 octets de l'objet d'id R[i] |
| F8E5 `item_remove i` | F939 | retire l'objet, déséquipé d'abord |
| F8E6 `pad_held j o` | F8DE | boutons tenus (mini-jeux) |
| F8E7 `guildcards o` | F91E | nombre de cartes de guilde |

F8E3 attend sans état de plus : tant que la liste est ouverte, l'opcode recule sur lui-même et rend la main. F8E9 est à part, car
un fil neuf peut hériter d'une fenêtre périmée ; ouvrir écrase ce champ, comme l'opcode de liste du jeu.

## 2. Retouches du script (`tools/dc/quest417.py`)

- **Lots** : codes GC vers codes DC. Disques de musique 0316xx : 030E50 et suivants.
- **Armes de rang S** : les groupes 0xA5 à 0xA9 du GC sont 0x89 à 0x8D ici.
- **Emballage retiré** des deux menus : le Ver.2 n'a pas d'objet emballé (ni bit, ni texte). Décision à prendre par l'utilisateur.
- **Échange de tous les Photon Drops** : le GC supprime en boucle jusqu'à -1, sans pause. Au DC, `item_delete2` ne fait qu'envoyer la
  demande (6x29), et l'objet reste dans le sac pendant l'image. La boucle ne finissait pas : un paquet de 9910 octets, client déconnecté.
  Remplacée par une boucle comptée (r141), une suppression par image, environ 3 secondes pour 99 pièces. Depuis la phase 428b, tout part en une image ([538](538-coupure-gallon.md) §6).
- Décor du GC absent au DC : meubles de la boutique (0x2B1 à 0x2B5) et lumières (0x24) retirés, comme aux autres quêtes du Labo.

## 3. Servir la quête

Comme la 9223 ([516](516-compteurs-east-tower.md) §3) : `tools/dc/quest416.py` écrit `shops/q9204-dc-e.bind`, `q9204-dc.datd`, `q9204.json`,
**hors du dépôt**. Au jeu : partie « Ver.2 Episode 2 », guichet du Labo, « Shops », « Gallon's Shop ».

**Au déploiement** : image 23 et quête 9204 ensemble. L'image 22 n'a pas F8E9.

## 4. Vérifié

Flycast en ligne, serveur local, image 23, un joueur, sac préparé par l'essai (`tests/jeu/boutique417.py`).

| Service | Résultat |
|---|---|
| Guichet Transport, arrivée ; sortie | boutique, puis retour au Labo |
| Disque contre mésètas | -10000, disque 3 reçu |
| Disque contre points | 40 puis 10 points, disque 6 reçu (points posés par l'essai) |
| Mitraillage du bouton | record et points écrits au compteur 0 ; 30 mésètas par partie |
| Chronomètre | parties jouées, perdues ; aucune gagnée |
| Cartes de guilde | « 0 », avec un fichier de cartes vide |
| Hopkins, son père | menu entier avec le bit 0x20 du compteur 2 |
| +5 % | 50 puis 55 ; 99 puis 79 Photon Drops |
| +30 % | 20 puis 50 ; Photon Sphere prise |
| Arme ES, rang B, Berserk | 99 puis 59 ; octet 2 = 0C ; le jeu ajoute son code 0E à l'octet 4 |
| Arme ES, rang A, Hell | 99 puis 49 ; octet 2 = 0A ; octet 4 = 22 |
| Échange | 99 puis 0 ; lot reçu ; aucune erreur du serveur |
| Objet qui n'est pas une arme | refusé, comme au GC |
| B dans la liste du sac | rien de pris, retour au menu, puis au Labo |
| Tas libre | 1,24 Mo |

Quêtes de l'image : 267 fichiers identiques entre les images 21, 22 et 23.

## 5. Pas vérifié

- Console. TA. Son. Langues autres que l'anglais.
- Sac plein. Service refusé faute de Photon Drops.
- Chaque lot un par un : seul le Monomate a été reçu. Les codes viennent des tables du projet.
- Effet en combat des armes modifiées. Points gardés d'une partie à l'autre.
- Rang C, cartes de guilde non vides, victoire au chronomètre.
