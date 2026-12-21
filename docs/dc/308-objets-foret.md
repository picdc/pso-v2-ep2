# 308 — Objets de la Forêt (épisode 1) et morceaux de monstres (phase 200)

_2026-12-21. Spec : `specs/200-objets-foret/`. Suite de [307](307-use-armes.md), même extension et même outil._

## 1. Objets

| Objet | Code GC | Code DC | Id | Usage |
|---|---|---|---|---|
| FLOWEN'S SWORD | 008F01, 008F06, 008F08 | 00020E, 00020F, 000210 | 2A5 à 2A7 | arme |
| RAINBOW BATON | 009C00 | 000510 | 2A8 | arme (Slicer) |
| Gi Gue's body, Sinow Berill's Arms, Grass Assassin's Arms, Booma's, Gobooma's, Gigobooma's Right Arm, Gal Gryphon's Wing, Rappy's Wing | 030D0C à 030D13 | 030D09 à 030D10 | 2A9 à 2B0 | aucun |
| Magic Stone "Iritista" | 030E02 | 030E3B | 2B1 | « Use » |
| Syncesta | 030E04 | 030E3C | 2B2 | « Use » |
| Star Amplifier | 030E09 | 030E3D | 2B3 | « Use » |

- Avec ce lot, tous les objets de la Forêt du doc 17 sont repris.
- Les huit morceaux ferment le groupe GC 030D. Ceux de l'épisode 2 viennent avec ceux de la Forêt : même groupe, même travail.
  En Ver.2 ils suivent les trois Book of KATANA du groupe 030D ; pas de « Use », comme sur GC.
- RAINBOW BATON est du genre Slicer sur GC comme en Ver.2 : des données suffisent. Un modèle et une texture de plus
  (269 et 276 entrées).

## 2. Combinaisons (table du GC, `combi179.cpp`)

| Outil | Pièce équipée | Résultat | Conditions |
|---|---|---|---|
| Iritista | Slicer, Spinner, Cutter, Sawcer, Diska | RAINBOW BATON | grind 20, 20, 15, 15, 10 ; niveau 100 à 140 |
| Syncesta | LAVIS BLADE / DOUBLE CANNON / LAVIS CANNON | DOUBLE CANNON / LAVIS CANNON / LAVIS BLADE | niveau 100 |
| Star Amplifier | Wand, Staff, Baton, Scepter | TWINKLE STAR | grind 15, 15, 10, 10 ; niveau 100 à 130 |
| Star Amplifier | SPIRIT GARMENT | BRIGHTNESS CIRCLE | aucune |

- 13 entrées de plus : 40 en tout. Les résultats sauf RAINBOW BATON existent déjà en Ver.2.
- Nouveau contrôle de `tools/dc/items176.py` : une pièce ou un résultat d'origine Ver.2 doit y porter le même nom que sur GC.
- Boutique d'outils : les trois outils entrent dans le tour (25 outils). Les morceaux ne sont pas vendus : ils viendront du butin.

## 3. Essais dans Flycast

Forêt 1, niveau 200. Codes relevés en mémoire après chaque geste.

| Personnage | Geste | Résultat |
|---|---|---|
| HUmar | Slicer +20 équipé, « Use » sur Iritista | RAINBOW BATON équipée ; elle tue un Booma |
| HUmar | les trois FLOWEN'S SWORD | en main, chacune tue un Booma |
| HUmar | liste des objets | les huit morceaux avec leur nom |
| HUmar (ATP relevé) | LAVIS BLADE, « Use » sur Syncesta, deux fois | DOUBLE CANNON puis LAVIS CANNON ; toutes deux frappent |
| FOnewearl | Wand +15, « Use » sur Star Amplifier | TWINKLE STAR ; elle tue un Booma |
| HUmar | Quit Game, puis redémarrage à froid | armes et morceaux toujours là |

- LAVIS BLADE demande 1000 d'ATP : le HUmar d'essai a reçu un ATP relevé sur sa carte.
- Conditions de grind et de niveau : vérifiées sous qemu (`test_combinaisons`), pas en jeu.
- Pas vu : jeu en ligne, console, vente à la boutique.

## 4. Contrôles

Base : `zone192` (master 4e3fe8e). Suite complète : 569 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`ac272e3f6d4c41db90792dba82f447c75950db09`. Extension : 214 528 octets libres (160 de moins).
