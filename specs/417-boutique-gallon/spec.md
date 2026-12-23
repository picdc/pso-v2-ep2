# Phase 417 — Gallon's Shop (q204) servie en ligne

Suite des phases 415 (pile de 99) et 416 (compteurs, quête servie). Étude : `docs/dc/513-boutique-gallon-etude.md`.
Quête 9204, hors de l'image, V2.5 seulement. Prix et conditions du GC gardés ; Photon Sphere au dernier palier seulement.

## À faire

1. **Fenêtre de choix d'un objet** (F92A, F92C). Modèle au DC : `TShopJudgmentItemWindow`, preuve
   `tests/mwshc/units/TShopJudgmentItemWindow.cpp` de decomp : liste du sac, filtre, annulation, rappels de fermeture.
   Le script doit attendre la fermeture ; annulation = FFFFFFFF.
2. **Objet par son id** : lire ses 12 octets (F93A), l'effacer (F939), dire s'il s'empile (F944), l'emballer (F93B : 6x29 puis 6x2B,
   bit 0x40 de l'octet 4 d'après newserv ; à confirmer au DC).
3. **Boutons des mini-jeux** (F8DE, deux emplois) : lire la manette. Le script teste le bit 4 ; ordre des bits du GC à relever.
4. Nombre de cartes de guilde (F91E). Mésètas (F87B) : existe au Ver.2, à déclarer au traducteur.
5. Position de départ dans un registre (r5).
6. Rangs S : le script teste 0x70 à 0x88 et 0xA5 à 0xA9 ; les cinq derniers sont 0x89 à 0x8D chez nous. Lots : codes GC -> DC, un par un.
7. PNJ : (0x0B, 80), trois (0xFD, 40), et ceux de la phase 416.

## Conditions

Quêtes de l'image identiques à l'octet ; suite verte ; ligne dans TODO-essais ; essai en ligne de chaque service, sur une copie de carte.
