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

## 3. Essais dans Flycast

Écran virtuel, FOnewearl de niveau 200, forêt 1, Boomas. Un seul MERGE porté à la fois.

| Technique | Sans | MERGE | Avec | Rapport |
|---|---|---|---|---|
| Deband (portée) | 221 | DEBAND | 442 | 2 |
| Gifoie | 183 | GIFOIE | 238 | 1,3 |
| Rafoie | 222 | RAFOIE | 289 | 1,3 |
| Rabarta | 233 | RABARTA | 303 | 1,3 |
| Gizonde | 191 | GIZONDE | 249 | 1,3 |
| Razonde | 227 | RAZONDE | 295 | 1,3 |
| Gifoie | 183 | RED | 219 | 1,2 |
| Gibarta, Rabarta | 225, 274 | BLUE | 270, 329 | 1,2 |
| Zonde, Gizonde, Razonde | 199, 191, 227 | YELLOW | 239, 229, 273 | 1,2 |

- Les neuf outils ont été utilisés sur leur BARRIER : chacun a donné son MERGE. Shifta garde sa portée avec DEBAND.
- Dégâts sous un autre MERGE : inchangés dans tous les cas mesurés (Barta, Gibarta, Zonde, Gizonde, Rafoie, Razonde).
- Rabarta vaut 233 ou 274 au départ selon la partie (monstres différents : Booma ou Rappy) ; le rapport seul compte.
- BLUEFULL, PINKAL et YELLOWBOZE CARD (entrées 256 à 258) : bleue, rose, jaune, bien en main. YELLOWBOZE touche.
- Au sol, le jeu montre une boîte générique, pas le modèle de l'arme. YELLOWBOZE CARD posée puis reprise : nom, étoiles, modèle gardés.
- FLOWEN'S SWORD et DB's SWORD (HUmar) : chacune tue un Booma de Forêt 1. Essai fait sur l'image de la phase 190 avec ces objets.
- Quit Game puis redémarrage à froid : les 23 objets du lot sont là, FLOWEN'S SWORD toujours équipée.

Pièges de mesure, pour les prochaines phases :
- Un Booma au contact coupe l'incantation. Lancer à 130 unités ; vérifier que les TP baissent.
- Après une combinaison, les lignes du menu bougent : relire le code de l'objet vraiment porté.
- Une palette écrite en mémoire empêche de ramasser : la remettre d'abord.

## 4. Image et place

- Les mesures du §3 viennent de l'image `items176.py` seule (phases 184 à 187). La branche a ensuite été rebasée sur la phase 190, puis la 191.
- Image à jouer : `tools/dc/zone190.py build`, contrôle bon. Extension, avec la phase 191 : 472 800 octets sur 523 264, **50 464 libres**.
- Ce lot prend 1 280 octets d'extension et n'ajoute aucun fichier : les modèles vont dans les archives du jeu.
- Contrôle court sur l'image de la base 191 : RAFOIE MERGE (289), YELLOWBOZE CARD et les deux épées touchent. GIZONDE MERGE n'a pas touché
  en dix tirs (placement) : sa valeur vient de l'image précédente.
- Non vérifié : à deux joueurs, en ligne, achat en boutique, console.
