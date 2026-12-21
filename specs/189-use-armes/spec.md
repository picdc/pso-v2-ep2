# Spec: Phase 189 — « Use » sur les armes : SANGE & YASHA, GULD MILLA

Sur GC, on « utilise » une arme pendant qu'une autre est équipée : les deux donnent une troisième arme. La Ver.2 ne propose
« Use » que pour les outils. Suite de la phase 188.

## Objets
| Arme utilisée | Arme équipée | Résultat | Conditions (GC) |
|---|---|---|---|
| SANGE (001009) | YASHA (001007) | SANGE & YASHA (GC 008903, DC 00030B, neuve) | niveau 100 |
| YASHA | SANGE | SANGE & YASHA | niveau 100 |
| HANDGUN:GULD (004200) | HANDGUN:MILLA (004300) +9 | GULD MILLA (004B00, déjà en Ver.2) | niveau 100, grind 9 |
| HANDGUN:MILLA | HANDGUN:GULD +9 | GULD MILLA | niveau 100, grind 9 |

- SANGE & YASHA rejoint le groupe 0x03, comme MUSASHI (même classe sur GC).
- L'arme résultat garde les attributs de l'arme équipée et perd son grind, comme les outils de la phase 179.

## Hors lot
- Les deux combinaisons de mags du GC (CHU CHU FEVER, STRIKER OF CHAO) : objets absents.
- DARK FLOW, DARK METEOR : Parasitic gene "Flow", donc Olga Flow (Lieux).

## Critères
1. Table contrôlée contre celle du GC ; armes d'avant : codes et ids gardés.
2. « Use » proposé pour ces quatre armes seulement, grisé si la combinaison est impossible.
3. En jeu : les deux combinaisons donnent l'arme, qui frappe ; tout reste après redémarrage à froid.
