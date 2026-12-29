# 615 — PNJ à modèle de q207 et q127, chiffrage de F92D (phase 448)

_2026-12-29. Suite du doc [612](612-opcodes-gc.md) §6. Code : `ext/npc448/`, outil : `tools/dc/npc448.py`._

## 1. q207 « Pioneer Halloween » : les pâtissières

- Type GC 0xFD (`TObjNpcNgcBase`), modèle `bm_n_trunk_i_body.bml`. Placées : 1 au Labo, 3 à l'étage 7, 3 à l'étage 9.
- Le DC a déjà la classe : `TObjNpcCloakroomBase` (0x1D de la ville). Au Labo, on emploie ce type. Dans la jungle (zone 0x12), le
  numéro 0xFD entre dans la table de création et fabrique cette classe.
- Modèle chargé seulement si l'étage de la quête place une pâtissière (`ext167_quest_uses`).
- Le modèle n'est que dans les archives de la ville et des Caves : il est posé seul sur le disque,
  `/PSO/EP2/BM_N_TRUNK_I_BODY.BML` (36 064 octets).
- Trois autres PNJ du Labo manquaient dans la table de correspondance (0x1F salle 50, 0x09 et 0xF9 salle 10) : mêmes équivalents
  qu'aux autres salles.
- Clé 0xC0 (`TOKeyCave01`) : quatre à l'étage 8, gardées.

## 2. q127 « Sugoroku » : le PNJ à modèle d'ennemi

- Type GC 0x33 (`TObjNpcEnemy`), 25 fiches à l'étage 2. La rotation x désigne un rang dans la liste des ennemis chargés, triée par numéro.
- Le DC a le PNJ Rappy de la Forêt (0x45, `TObjNpcLappy`). Le traducteur écrit un 0x45 marqué : paramètre 7 = 0x4480 + modèle.
- Un seul mot du jeu change : la fabrique de 0x45 dans la table de la Forêt 2 (`8C2F9D1C`). La nôtre crée le PNJ du DC, puis change
  modèle, textures et mouvements. Une fiche sans marque donne le Rappy du DC, inchangé.
- Aucun modèle de plus : ce sont ceux des ennemis déjà chargés à cet étage.

| Rang | Apparence | Fiches |
|---|---|---|
| 1, 3 | Booma, Gobooma (premier et troisième modèles de l'archive) | 3, 1 |
| 4, 5 | Rappy, Rappy rare | 14, 2 |
| 8 | chef des loups | 3 |
| 12 | troisième modèle de Hildebear | 1 |
| 13 | hors de la table : PNJ sans dessin, on peut lui parler | 1 |

## 3. F92D, voiles de couleur : chiffrage (non livré)

_Porté depuis par la phase 449 : doc [621](621-voiles-de-couleur.md)._

Au GC (`801E7C2C`, objet `800F85B8`) : cinq valeurs, rouge, vert, bleu, alpha, durée en images (ordre corrigé, phase 449). La couleur va de l'actuelle à la nouvelle,
puis reste jusqu'au voile suivant. Joueur local seulement.

| Coût | Valeur | Source |
|---|---|---|
| Code d'extension | 608 octets au plus (talon et en-tête du paquet compris) | prototype compilé, hors dépôt |
| bss | 64 octets | idem |
| Tas | 32 octets et l'en-tête du bloc, tant que le voile existe | idem |
| TA | 1 rectangle translucide de 4 sommets, soit 160 octets, plus son inscription dans chaque tuile de l'écran | calcul, **pas mesuré** |
| Remplissage | une couche plein écran de plus pendant le voile | calcul, **pas mesuré** |
| Opcode | un, F8F3 (libre) | |

- Le DC dessine déjà ses fondus ainsi (`TScreenFadeCtrl_render`, `8C0C5194`).
- Le prototype n'a pas tourné en jeu. À régler si on le livre : la couche (sous les fenêtres au GC) et la remise à zéro au changement d'étage.
- Quêtes servies qui y gagneraient le plus : q232 (37 appels), q494 (30), q230 (17), q236 et q237 (10), q207, q220 et q222 (8), q203 (6).
- Livrer F92D demande une image neuve, et de refaire les scripts de ces quêtes.

## 4. Essais (image i448a, hors dépôt)

- Client : 454 624 octets d'extension (+544), 48 064 de bss (+832), marge 20 576.
- q127, étage 2 : les 25 PNJ existent, avec le modèle, les textures et les mouvements attendus (lus en mémoire). Vus en photo : Rappy, Rappy
  rare, Booma, Gobooma, chefs loups, Hildebear. Le rang 13 ne dessine rien.
- q207, étage 7 : les trois pâtissières sont là, vues en photo.
- Banc corrigé : `temple359.sans_vague` lisait une table de vagues absente quand l'étage n'a que des PNJ (q127).

Parcours : q127 et q207 réussies à une et à deux consoles, récompense et fin comprises (q207 : étages 6 à 9).

Mesures avec 1 joueur et 3 PNJ, 0 refus partout :

| Étage | Monstres vaincus | Creux du tas | TA au plus (limite 0,9) |
|---|---|---|---|
| q127, étage 2 | aucun monstre | 1 269 504 | 0,316 (25 endroits, 8 directions) |
| q207, étage 7 | 33 sur 33 | 142 272 | 0,76 (0,744 dans la mesure menée au bout) |
| q207, étage 9 | 53 sur 53 | 428 864 | 0,684 (deux mesures : 0,684 et 0,681) |

- Étages 6 et 8 de q207 : pas mesurés avec les 3 PNJ. Creux le plus bas des parcours, tous étages : 146 368 à une console, 143 808 à deux.
- q207, étage 9, salle 3 : neuf vagues, chacune sur son déclencheur au sol, activé par la mort de la précédente. Le banc doit donc refaire
  le tour de l'étage ; avec une part de monstres réduite, il s'arrêtait avant les vagues 7 à 9. Joué en entier, tout sort et tout meurt.
- Pâtissières de l'étage 9 : pas photographiées ; celles de l'étage 7 le sont, avec le même modèle.
- Suite complète sur 630e144 (code final, seul ce doc change ensuite) : 1 493 tests, 0 échec, 17 sautés.
