# 289 — L'arène du Gol Dragon (phase 174)

_2026-12-20. Suite de `287-arene-barba-ray.md` et `288-gol-dragon.md`. Outil : `tools/dc/zone174.py`, code `ext/arena174/`._

## 1. En jeu

Guilde, quête « Ep.II eastern jungle », garde en ville, « Gol Dragon ». La démo d'entrée part à l'arrivée. À la mort du boss,
le téléporteur apparaît et ramène en ville.

## 2. La zone

`map_boss08` est la **variante 8** de la zone 0x12, à l'étage 4. Lumière GC 0x21. Sol rond, plat (y = 2,07), de rayon 390.
Ses grands triangles sont recoupés à la conversion (`docs/09-cartes.md`, dernière section). Le ciel n'a pas de motion.

| Quoi | Variante 8 | GC |
|---|---|---|
| Sons | `SE_BOSS08.MLT` : `SE_BOSS01.MLT` + sons du boss | 802992E0 |
| Musique | `dragon2.adx`, mort `goldeath.adx` | pareil |
| Caméras de démo | `ZONE174_OPCAM.BML` (0x0C), `ZONE174_ENCAM.BML` (0x48, relative au boss) | 80488F60 |
| Décor | `ZONE174_ARENA.BML` : deux modèles d'écrans, une colonne, la salle de démo | trois BML |
| Placements | départs, événement et sortie du Dragon du DC (`MAP_BOSS01`), sans ses pièces 0x92 | pas de fichier à part sur le disque |

## 3. Les objets

- **Écrans** (`TObjLiveMonitor`, `TObjLiveMonitorSmall`) : un grand, cinq petits. Onze images, trois suites (0–2, 3–5, 6–10),
  changées toutes les 300 à 600 images. Sur GC, un écran peut aussi montrer le combat filmé en direct. **Écart** : le DC garde
  les images, comme le GC en écran partagé.
- **Colonnes** (`TObjBoss8PillerCtrl`, `TObjBoss8Piller`) : les hexagones du sol jaillissent autour de chaque choc du dragon.
  Quatre anneaux (1, 6, 12 et 18 colonnes) aux pas 0, 5, 10 et 15, trame 37,5 × 43,3. Rien au-delà de 373 du centre. Chaque
  colonne frappe dans un rayon de 25 avec la puissance du dragon, jusqu'à la fin de sa motion.
- **Salle de démo** (`TObjBoss8DemoRoom`) : décor lumineux de l'entrée, deux textures qui défilent. Retirée dès que la démo
  finit ; absente si le boss est déjà vaincu.
