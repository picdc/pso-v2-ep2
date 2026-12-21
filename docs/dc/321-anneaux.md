# 321 — Anneaux de couleur (phase 203)

Spec : `specs/203-anneaux/`. Outil : `tools/dc/items176.py` (`RINGS`). Code : `ext/items176/ring203.cpp`, trois retouches de
fonctions (`ext/items176/core.json`). Tests : `tests/test_items176.py` (`test_anneaux`, et les contrôles d'ItemPMT).

## 1. Ce que le GC a fait
- Le DC a déjà BLUE, YELLOW, PURPLE, GREEN, BLACK et WHITE RING en boucliers 0x33 à 0x39, avec un modèle sur le bras.
- Le GC garde BLUE RING en 0x33 mais met des « Barrier » vides en 0x34, 0x36 à 0x39. Il ajoute 48 codes, 010253 à
  010282 : 8 par couleur, dans l'ordre BLUE, GREEN, YELLOW, PURPLE, WHITE, BLACK. Même fiche partout (DFP 35, EVP 130,
  effet de garde 6), plus faible que celle des anneaux du DC. Le champ modèle (12 à 18) désigne le modèle de bouclier
  du DC 39 + n : celui de l'anneau de même couleur.
- Sources sur GC : trois quêtes (doc 17 §3). Aucune table de butin.

## 2. Portage
- 48 boucliers DC 01024F à 01027E (variante GC − 4), ids 0x2C6 à 0x2F5, à la suite des MERGE (phase 183).
  Les anneaux du DC (0x33 à 0x39) ne changent pas.
- Noms et descriptions : ceux du GC, cinq langues.
- Modèle : le jeu ne montre un modèle qu'aux boucliers 39 à 57 (`TItemProShield_create`, 8C0E85D8), pris à l'entrée
  « type − 39 » (`TItemProShieldModel`). `ext203_shield_look` rend, pour un anneau, le type de l'anneau DC de même couleur.
  Elle est appelée par :
  - `TItemProShield_create` (déjà recompilée par la phase 183 : la retouche s'ajoute à la sienne) ;
  - le constructeur de `TItemProShieldModel` (8C260724 : nœud du bras, mélange additif) ;
  - `TItemProShieldModel::activate` (8C2607E0 : entrée de modèle).
- L'outil contrôle la table de `ring203.cpp` contre les fiches GC (8 anneaux par couleur, même modèle).
- Mot : dernier id 0x2F5 (8C15894C).

## 3. Vérifications
Voir `docs/journal.md` (phase 203).
