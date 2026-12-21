# 307 — « Use » sur les armes : SANGE & YASHA, GULD MILLA (phase 189)

_2026-12-21. Spec : `specs/189-use-armes/`. Suite de [306](306-armes-ep2.md), même extension et même outil._

## 1. Objets

| Arme utilisée | Arme équipée | Résultat | Conditions (GC) |
|---|---|---|---|
| SANGE (001009) | YASHA (001007) | SANGE & YASHA | niveau 100 |
| YASHA | SANGE | SANGE & YASHA | niveau 100 |
| HANDGUN:GULD (004200) | HANDGUN:MILLA (004300) | GULD MILLA (004B00) | niveau 100, MILLA +9 au moins |
| HANDGUN:MILLA | HANDGUN:GULD | GULD MILLA | niveau 100, GULD +9 au moins |

- SANGE & YASHA (GC 008903) est neuve : code DC 00030B, id 0x2A4, groupe 0x03 comme MUSASHI (même classe sur GC).
  Un modèle et une texture de plus dans ItemModel.afs et ItemTexture.afs (268 et 275 entrées).
- GULD, MILLA et GULD MILLA existent déjà en Ver.2, sous les mêmes codes et les mêmes noms : seule la combinaison manquait.
- GULD ne s'équipe que par un homme, MILLA que par une femme. On peut donc « utiliser » une arme qu'on ne peut pas équiper.

## 2. Ce que fait le GC

- Même table que les outils (ItemPMT, racine +0x44) : 4 entrées sur 178 ont une arme comme objet utilisé.
  Deux autres ont un mag (CHU CHU FEVER, STRIKER OF CHAO) : objets absents, hors lot.
- Le menu propose « Use » si la table connaît l'objet ; grisé si la combinaison est impossible. Que le joueur puisse
  équiper l'arme utilisée ne compte pas.
- L'arme équipée est remplacée ; elle donne ses attributs au résultat et perd son grind. L'arme utilisée disparaît.

## 3. En Ver.2 (`ext/items176/combi189.cpp`)

- `item_test_usage_flags` (8C1C93B8, déjà recompilée en phase 179) : pour ces quatre armes, bit 2 (« Use » proposé) ;
  le bit 1 (grisé) ne vient que du test de combinaison.
- `player_send_use_item_6x27` (8C0240F0), recompilée : pour ces quatre armes, le joueur local fait le remplacement et
  rien n'est envoyé en 6x27. Le menu et la liste rapide (« Short list ») passent par elle.
- Sous-commandes du jeu, comme en phase 179 : déséquiper (6x26) et supprimer (6x29) l'arme équipée, supprimer l'arme
  utilisée, créer (6x2B), équiper (6x25). Aucune nouvelle commande réseau.
- `tools/dc/items176.py` compare la table de l'extension à celle du GC à chaque construction, noms DC compris.

## 4. Essais dans Flycast

Forêt 1, niveau 200. Codes relevés en mémoire après chaque geste ; inventaire relu sur la carte mémoire sauvée.

| Personnage | Geste | Résultat |
|---|---|---|
| HUmar | « Use » sur SANGE sans arme équipée | proposé, grisé ; rien ne change |
| HUmar | YASHA +5 (attribut 50 %) équipée, « Use » sur SANGE | SANGE & YASHA équipée ; SANGE et YASHA ôtées ; attribut gardé, grind 0 |
| HUmar | SANGE équipée, « Use » sur YASHA | seconde SANGE & YASHA équipée ; elle tue un Rappy |
| RAmar | GULD +8 équipée, « Use » sur MILLA | grisé (grind 8) |
| RAmar | GULD +9 (attribut 50 %) équipée, « Use » sur MILLA | GULD MILLA équipée, attribut gardé ; elle tue un Booma. MILLA, non équipable par un homme, sert quand même |
| RAcaseal | MILLA +9 équipée, « Use » sur GULD | GULD MILLA équipée ; elle tue un Booma |
| HUmar, RAmar | Quit Game, puis redémarrage à froid | SANGE & YASHA (deux) et GULD MILLA toujours là, équipées |

- GULD et GULD MILLA demandent 190 d'ATA. Le RAmar de niveau 200 n'en a que 186 : son ATA a été relevée sur la carte.
- Conditions de niveau, grind, pièce absente ou fausse, et drapeaux du menu : vérifiés sous qemu (`test_combinaisons_d_armes`).
- Pas vu : jeu en ligne, console, le raccourci « Short list ».

## 5. Contrôles

Base : `zone192` (master 6f19a63). Suite complète : 569 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1 `e52cc5a986a1d6d58b56ec97c0eb1eed4bbaff78`.
Extension : 214 688 octets libres (1 280 de moins).
