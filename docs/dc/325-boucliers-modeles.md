# 325 — Boucliers hors zone à modèle GC (phase 207)

_2026-12-21. Spec : `specs/207-boucliers-modeles/`. Suite de [324](324-objets-collection.md) ; même mécanisme que les MERGE
([297](297-merge.md))._

## 1. Objets

| Objet | Code GC | Code DC | Id | Modèle GC | Entrées DC (modèle, texture) | Pose |
|---|---|---|---|---|---|---|
| WEAPONS GOLD SHIELD | 01024F | 01027F | 319 | 19 | 0x119, 0x120 | nœud 36 |
| BLACK GEAR | 010250 | 010280 | 31A | 20 | 0x11A, 0x121 | nœud 36 |
| WORKS GUARD | 010251 | 010281 | 31B | 21 | 0x11B, 0x122 | nœud 36 |
| RAGOL RING | 010252 | 010282 | 31C | 27 | 0x11C, 0x123 | nœud 34, additif |
| WEAPONS SILVER SHIELD | 010283 | 010283 | 31D | 28 | 0x11D, 0x124 | nœud 36 |
| WEAPONS COPPER SHIELD | 010284 | 010284 | 31E | 29 | 0x11E, 0x125 | nœud 36 |

- Sur GC : WORKS GUARD et RAGOL RING viennent de quêtes, les autres de nulle part (doc 17 §3). Ici, aucune source.
- Fiches du GC (DFP, EVP, résistances, niveau). Noms et descriptions du GC, cinq langues.

## 2. Modèle et pose
- Le GC crée ces boucliers avec le même constructeur que les MERGE et les anneaux (801188C4). La pose vient de 801181C4 :
  variantes 0x27, 0x33 à 0x39, 0x52 à 0x82 au nœud 0x22 (34) avec mélange additif ; les autres gardent le nœud 36 sans mélange.
  Seul RAGOL RING (0x52) a donc la pose des anneaux.
- Les six modèles et textures GC s'ajoutent à la fin des archives (après les armes) : ItemModel.afs 287 fichiers,
  ItemTexture.afs 294. Les entrées d'avant ne bougent pas.
- `TItemProShield_create` (déjà recompilée par les phases 183 et 203) crée un `TItemProShieldModel` pour ces variantes,
  puis `ext207_setup` (`shield207.cpp`) : vtable copiée où « activate » demande nos entrées, nœud et mélange du GC.
- L'outil contrôle la table de `shield207.cpp` contre les fiches GC et l'ordre des archives.

## 3. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_boucliers_a_modele`) | variantes 0x27 à 0x17F | vrai pour 0x7F à 0x84 (octet bas) seulement |
| Flycast, Forêt 1, HUmar | armure, puis chaque bouclier équipé | `TItemProShieldModel` ; nœud 36 sans mélange, RAGOL RING nœud 34 additif ; les six modèles vus |
| Flycast | Quit Game, redémarrage à froid | les six toujours là, le dernier équipé |

Pas vu : défense en combat, jeu en ligne.

## 4. Contrôles
Image `zone193.py` (master 753f955) : « contrôle : OK », piste 3 sha1 `334d708744a5a907f1084de768d32024b23a8953`.
Extension : 209 920 octets libres (672 de moins pour cette phase). ItemPMT : 30 112 octets sur 38 912.
