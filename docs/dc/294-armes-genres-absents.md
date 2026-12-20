# 294 — YAMATO, ASUKA, RED SCORPIO, MAHU (phase 178)

_2026-12-20. Spec : `specs/178-armes-genres-absents/`. Suite de [292](292-objets-temple.md), même extension et même outil._

## 1. Objets

| Arme | Code GC | Code DC | Id | Genre GC | Classe prise en Ver.2 |
|---|---|---|---|---:|---|
| YAMATO | 008901 | 000308 | 268 | 15 (double sabre) | Dagger |
| ASUKA | 008902 | 000309 | 269 | 15 (double sabre) | Dagger |
| RED SCORPIO | 008B02 | 000708 | 26A | 17 (lanceur) | Rifle |
| MAHU | 008C01 | 000508 | 26B | 18 (cartes) | Slicer |

Fiches, noms, descriptions et modèles sont ceux du GC. Les ids des phases 176 et 177 ne bougent pas.

## 2. Écarts avec le GC

- Les animations sont celles de la classe prise, pas celles du genre GC.
- RED SCORPIO : portée 210 (170 sur GC), tir de la Rifle ; le projectile GC n'est pas repris.
- MAHU : portée 95 (150 sur GC) ; le GC lance trois cartes sur l'attaque forte, ici une seule.

## 3. Défaut trouvé en jeu : MAHU noire

Le rendu des armes repeint un « nœud photon » avec la couleur de photon (8C07614C). Sans photon (fiche à 255), 8C076028 rend
une couleur par défaut : noir opaque. MAHU (nœud 0, la carte entière) et RED SCORPIO (nœud 2) n'ont pas de photon.
Remède : pas de nœud photon (-1) pour une arme sans photon, règle mise dans `weapon_table` (`tools/dc/items176.py`).
Le GC a la même logique dans sa classe de base ; on n'a pas vérifié ce que ses classes 17 et 18 affichent.

## 4. Essais dans Flycast

Forêt 1, personnages de niveau 200. Le scénario lit en mémoire le code de l'arme en main avant chaque coup.

| Arme | Classe | En main | Monstre tué |
|---|---|---|---|
| YAMATO | chasseur | lame vers l'avant, traînée bleue | Rappy |
| ASUKA | chasseur | lame vers l'avant, traînée rouge | Rappy |
| RED SCORPIO | ranger | trait rouge visible ; le tir part de l'avant du canon | Rappy, puis Booma |
| MAHU | force | carte rouge à l'œil, après le remède du §3 | Rappy, puis Booma |

- YAMATO et ASUKA vues sur l'image d'avant le remède du §3 (piste 3 `c739892b…`) : leurs lignes de table n'ont pas changé.
- Pas vu : la carte de MAHU en vol, l'achat en boutique de ces quatre armes, la console, le jeu en ligne.

## 5. Contrôles

Suite complète : 475 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`34ff01202942346824ae1bcdde316d33bcfb60fc`.
