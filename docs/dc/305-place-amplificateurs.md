# 305 — Place pour les objets, derniers amplificateurs, trois CARD (phase 187)

_2026-12-20. Spec : `specs/187-place-amplificateurs/spec.md`. Suite de [304](304-objets-vaisseau.md)._

## 1. Deux limites levées

| Limite | Avant | Après | Comment |
|---|---|---|---|
| Table des objets (ItemPMT) | 0x6800 (26 624 octets) | 0x7800 (30 720) | mot 8C15840C, lu par `item_pmt_load` 8C1583D4, seul à connaître cette taille ; 4 Ko de tas en plus |
| Modèles d'objets | entrée 254 au plus | entrée 464 au plus | `item_texture_request` 8C19373C appelée avec le type 1, qui ajoute 0xD1 à son numéro d'un octet |

- Table : 26 688 octets avec ce lot, 4 032 libres. L'ancien tampon aurait débordé.
- Nos tables rangent les entrées sur 16 bits. Toutes nos entrées commencent à 228 : le type 1 les couvre toutes, sans cas à part.
- La texture est toujours donnée à part, sur 32 bits. Les objets d'origine gardent leur chemin.

## 2. Objets

| Objets | Code DC | Id |
|---|---|---|
| BLUEFULL, PINKAL, YELLOWBOZE CARD (GC 009303, 05, 08) | 00050B à 00050D | 283 à 285 |
| FLOWEN'S SWORD 3077 (GC 008F04), DB's SWORD 3064 (GC 009003) | 00020C, 00010B | 286, 287 |
| Amplifier of Deband, Gifoie, Rafoie, Red, Rabarta, Blue, Gizonde, Razonde, Yellow | 030E31 à 030E39 | 288 à 290 |
| DEBAND, GIFOIE, RAFOIE, RED, RABARTA, BLUE, GIZONDE, RAZONDE, YELLOW MERGE | 010246 à 01024E | 291 à 299 |

- Deband : portée × 2, par le curseur de visée. Gifoie, Rafoie, Rabarta, Gizonde, Razonde : + 30 %.
- RED, BLUE, YELLOW MERGE : + 20 % sur les trois techniques de leur élément. La table de `merge183.cpp` a donc une première technique
  et un nombre.
- Les seize MERGE du GC et leurs amplificateurs sont maintenant tous là.

Mots du jeu modifiés : 8C15840C ; détours de `init_params` 8C0B28BC (Gifoie), 8C0B89AC (Rafoie), 8C0B7AF0 (Rabarta), 8C0B32DC (Gizonde),
8C0B9054 (Razonde).

