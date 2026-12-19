# 274 — Invariants du moteur : tas, tâches, ennemis, cartes (phase 160, lot 7)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

21 règles de plus (`tests/invariants_moteur.py`), environ 2 secondes sur un cœur. Elles n'ont pas besoin du disque.

| Règles | Sujet |
|---|---|
| TAS-1 à 3 | tas : blocs alignés, disjoints, fusionnés, contenu intact ; tas plein ; bloc mis à zéro |
| TAS-4 | 300 images en ville : pas de fuite ; mémoire basse 8C004000 à 8C008000 toujours à zéro |
| TACHE-1 | naître, changer de parent, mourir au hasard : listes sans cycle, un destructeur par tâche |
| TACHE-2 | ordre d'exécution et de dessin ; une tâche gelée arrête sa branche |
| TACHE-3, 4 | destruction à l'image suivante, avec les enfants ; tâche qui se détruit pendant son tour |
| TACHE-5 | gel d'une couche entière (`tl_flags`) |
| ENN-1 | états des ennemis : 0xB50 cases, rien hors bornes |
| ENN-2, 3 | expérience et butin : à qui, combien, une fois par appel |
| ENN-4, 5 | liste des entités, recherche par identifiant, mort reçue du réseau (6x09) |
| CARTE-1, 2 | lecteurs de placements sur des fichiers fabriqués : identifiants, enfants, plafonds |
| CARTE-3 | vagues et événements : une fois, dans l'ordre, la suivante attend la fin de la précédente |
| CARTE-4, 5 | 256 interrupteurs × 18 étages ; portes |
| CARTE-6 | sol sous un point |
| CARTE-7 | drapeaux d'un placement reçus du réseau (6x76) |

ENN-2 accepte un multiplicateur entier, le même partout : l'extension demo142 donne dix fois l'expérience.

## 2. Toutes les classes créables

`tests/classes.py` fait charger chaque zone **par le jeu** : `tests/jeu_charge.py` remplace seulement la bibliothèque de
fichiers et sert les octets du disque. Puis chaque fabrique des tables de création (objets 8C2F7920, ennemis 8C2FA308)
donne un objet, qui vit 60 images complètes et meurt. Résultat : `tests/classes.csv`. `tests/test_classes.py` le rejoue ;
il est sauté sans le disque. La tournée prend environ 70 secondes de calcul.

| | Fabriques | Nées, vécues, mortes sans faute | Fuite du tas |
|---|---:|---:|---:|
| Objets de carte | 189 | 189 | 0 |
| Ennemis et boss | 35 | 35 | 0 |
| PNJ (table des ennemis) | 40 | 40 | 0 |

Aucune classe n'est donc classée « impossible ». Chaque fabrique est jouée une fois, dans la première zone qui la cite.

Les 35 ennemis et boss sont aussi **tués** (PV à 0, drapeau « mort ») :

- 27 disparaissent, en 10 à 390 images. L'expérience reçue est celle de la fiche, une seule fois.
- Aucun ennemi ne demande deux fois son butin. Pan Arms en fait trois demandes et le chef des Canadin neuf : ce sont
  autant d'ennemis différents.
- 8 restent après 450 images. Le Rag Rappy donne son expérience mais ne disparaît pas. Les sept autres sont le Dragon,
  De Rol Le, Dark Falz et quatre parties de Vol Opt : leur mort passe sans doute par leur propre combat (non vérifié).
- `TOCtrlDubchik` (8C1A0E64) marque son entrée vaincue sans message 6x76.

Changer d'étage avec les vrais placements, aller et retour (1-2, 3-11, 6-8), rend les deux tas à l'octet près.

## 3. Bogues d'origine

Les règles les connaissent et ne les corrigent pas.

- **Sol sous un point : le dernier gagne, pas le plus proche** (8C011B94, test en 8C011D4C). `csnVecterUnder` compare bien
  les distances, mais écrit la réponse dans tous les cas. Entre deux sols superposés, il rend le dernier de la liste.
  `csnVector` (8C011960) n'a pas ce défaut. Mesuré sur les cartes des zones 1 à 10 (une variante, 400 points au plus
  par zone) : 2 points faux, en Forêt 1, de moins de 4 unités. **À savoir pour toute carte nouvelle avec un pont ou
  deux niveaux.** Notre commentaire « garde le sol le plus proche » est faux.
- **Rendre un bloc quand la fin du tas est prise** (8C122B3C, boucle 8C122B4A). La recherche ne voit pas la fin de la
  liste libre et lit l'adresse 0. Dans le banc, elle ne finit pas. Il faut que le dernier bloc libre ait été pris au
  juste : le tas doit être presque plein.
- **6x09 écrit hors de sa table** (8C0C6894). `enemy_kill_sent_flags` (8C480240) a 0x80 cases, mais l'indice est
  l'identifiant (0x1000 et plus). Un 1 est écrit en 8C480240 + 4 × identifiant si la case est nulle. Le jeu n'envoie
  jamais 6x09 : `TEnemyKiller` (8C0C68D0) cherche les identifiants 0 à 0x7F et s'arrête au premier. Seul un autre
  programme peut l'envoyer.
- **Doublon du dernier identifiant** (8C054178). `entity_list_insert` refuse un identifiant déjà présent, sauf si c'est
  le plus grand de la liste.
- **Fichier de placements trop gros** (8C186E1C, 8C186EBC). La taille est contrôlée après la lecture : le tampon de
  0x8000 octets a déjà débordé. Vu dans le code et par un tas cassé pendant l'essai ; pas de règle.

**Faits à connaître.**

- Un événement fini perd son drapeau « en cours » : il peut être redemandé. Il ne refait rien, grâce aux bits 8 et 0x10.
- Un ennemi retiré vivant (changement d'étage) peut renaître ; un vaincu, jamais.
- Un sol en pente est trouvé même s'il passe au-dessus du point, si un de ses sommets est plus bas.
- L'interrupteur 255 reste bien dans les 32 octets de son étage.

## 4. Force des règles

Mutations vues (`python3 tests/temoins.py`) : **1 105 sur 1 424**.

| Règle | Vues | Règle | Vues | Règle | Vues |
|---|---:|---|---:|---|---:|
| TAS-1 | 37 / 42 | TACHE-4 | 4 / 5 | CARTE-1 | 137 / 179 |
| TAS-2 | 30 / 33 | TACHE-5 | 10 / 10 | CARTE-2 | 63 / 99 |
| TAS-3 | 2 / 2 | ENN-1 | 37 / 39 | CARTE-3 | 155 / 217 |
| TAS-4 | 27 / 54 | ENN-2 | 16 / 23 | CARTE-4 | 69 / 70 |
| TACHE-1 | 62 / 70 | ENN-3 | 49 / 66 | CARTE-5 | 75 / 128 |
| TACHE-2 | 11 / 23 | ENN-4 | 87 / 98 | CARTE-6 | 151 / 166 |
| TACHE-3 | 37 / 46 | ENN-5 | 6 / 6 | CARTE-7 | 40 / 48 |

Une première passe en voyait moins ; des essais ont été ajoutés (étages voisins, genres de sol, scène des portes, états
9 à 12, mode Challenge). Parmi les mutations restantes relues : positions des sons et de la caméra, animation des
portes, noms de fichiers du combat et du défi, étage hors de 0 à 17, et calculs de borne sans effet.

## 5. Limites

- Les classes sont jouées en Normal, hors ligne, un joueur, variante 0. Pas d'attaque, pas d'affichage.
- Textures, puce graphique, son et attente d'image sont des talons.
- La mort des boss n'est pas jouée.
- Les vagues utilisent un ennemi simple (`TObjEnemy`), pas une vraie espèce.
- Le contenu importé d'Episode 1&2 n'est pas concerné.
