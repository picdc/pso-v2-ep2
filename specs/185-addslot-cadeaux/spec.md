# Spec: Phase 185 — AddSlot et deux cadeaux

Fin du plan (`docs/16-butin-temple.md` §4, point 5). Suite de la phase 179, dont on garde la création et la méthode « use ».

## Faits GC
- AddSlot 030F00 : un emplacement d'unité de plus à l'armure équipée, quatre au plus.
- Cadeaux 031500 Christmas Present, 031501 Easter Egg, 031502 Jack-O'-Lantern : « Use » donne un objet tiré au sort.
- Table des cadeaux : ItemPMT, racine +0x50, couple (nombre, adresse) vers trois couples, puis quatre octets par objet
  (code sur trois octets, poids). Neuf, neuf et huit objets ; les poids font 100 à chaque fois.

## Faits Ver.2
- Emplacements d'une armure : `TItemProArmor` +0x1D8, recopié dans l'octet 5 des données (8C0E73B4).
- `use` est aussi appelée chez les autres joueurs (6x27, 8C0241D0) : chacun y met à jour sa copie de l'armure.
- Un même code n'a pas toujours le même sens : dans le groupe 030E, 0B à 15 sont des badges, cartes et pièces. On compare les noms.
- Easter Egg : 8 objets sur 9 existent (manque AMORE ROSE, poids 7). Jack-O'-Lantern : 6 sur 8 (manquent Heart of Chu Chu et Heart
  of KAPU KAPU, 13 chacun). Christmas Present : aucun sur 9, ce sont des Heart et des Kit pour des mags que la Ver.2 n'a pas.

## Choix
- Codes DC 030E2A (AddSlot), 030E2B Easter Egg, 030E2C Jack-O'-Lantern, comme les outils de la phase 179.
- Christmas Present n'est pas repris : il n'aurait rien à donner. À revoir si les mags du GC sont portés.
- Les objets absents sont retirés du tirage ; les autres gardent leurs poids.
- « Use » grisé : AddSlot sans armure ou avec quatre emplacements ; cadeau avec 30 objets en main.
- Tirage chez celui qui ouvre ; l'objet créé part aux autres par 6x2B.

## Critères
1. Trois outils, fiches et textes du GC ; objets d'origine et des phases 176 à 183 inchangés.
2. Table des cadeaux contrôlée contre le GC, absents compris.
3. En jeu : emplacement ajouté, utilisable, gardé après redémarrage à froid ; grisé à quatre.
4. En jeu : chaque cadeau donne un objet de sa table, et un seul cadeau est consommé.
