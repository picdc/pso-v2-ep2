# Spec: Phase 187 — Place pour les objets, derniers amplificateurs, trois CARD

Deux limites à lever avant les zones suivantes, et un lot qui les dépasse vraiment.

## Limites
- **ItemPMT** : `item_pmt_load` (8C1583D4) alloue 0x6800 octets (mot 8C15840C). Seul à connaître cette taille. Pris : 26 112 sur 26 624.
  → 0x7800, soit 4 Ko de tas en plus.
- **Numéros de modèles** : `item_texture_request` (8C19373C) prend un octet. Type 0 : entrée n − 1 (255 au plus). Type 1 : entrée
  n + 0xD1, soit 209 à 464. Toutes nos entrées commencent à 228 : on passe toujours par le type 1, texture donnée à part.

## Faits GC
- Amplificateurs : Deband 030E19 (ASSIST BARRIER), Gifoie 030E1B, Rafoie 030E1C et Red 030E23 (RED BARRIER), Rabarta 030E1F et Blue
  030E24 (BLUE BARRIER), Gizonde 030E21, Razonde 030E22 et Yellow 030E25 (YELLOW BARRIER).
- Deband : portée +100 %. Les cinq autres d'attaque : +30 %. RED, BLUE, YELLOW MERGE : +20 % sur les trois techniques de l'élément.
- BLUEFULL 009303, PINKAL 009305, YELLOWBOZE CARD 009308 : comme les cartes de la phase 186. FLOWEN'S SWORD 008F04, DB's SWORD 009003 :
  modèles déjà là.

## Choix
- Codes DC : 00050B à 00050D, 00020C, 00010B ; outils 030E31 à 030E39 ; MERGE 010246 à 01024E. Ids à la suite, 283 à 299.
- Dans les archives, les MERGE passent devant les armes : les trois nouvelles cartes ont les entrées 256 à 258.

## Critères
1. Objets d'avant : mêmes codes, mêmes ids ; tables contrôlées contre le GC.
2. En jeu, une carte d'entrée supérieure à 255 : bon modèle et bonne couleur, en main ; posée au sol puis reprise sans défaut.
3. Mesuré : portée de Deband × 2 ; techniques d'attaque × 1,3 ou × 1,2 ; rien sur les autres.
