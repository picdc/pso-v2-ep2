# 309 — Armes des Grottes, Mines, Ruines et de Vol Opt (phase 201)

_2026-12-21. Spec : `specs/201-armes-ep1/`. Suite de [308](308-objets-foret.md), même extension et même outil._

## 1. Objets

18 armes, ids 0x2B4 à 0x2C5. Données seules : même méthode que les phases 186 à 188.

| Arme | Code GC | Code DC | Classes (GC) |
|---|---|---|---|
| FLOWEN'S SWORD | 008F03 | 000211 | chasseurs |
| DB's SWORD (5) | 009000, 02, 04, 05, 07 | 00010C à 000110 | toutes |
| TALIS, GUARDIANNA | 008C00, 009200 | 000511, 000512 | forces |
| VIRIDIA, SKYLY, PURPLENUM, ORAN, WHITILL CARD | 009300, 02, 04, 07, 09 | 000513 à 000517 | forces |
| PHOTON LAUNCHER, NUG2000-BAZOOKA | 008B00, 008D00 | 00070B, 00070C | rangers |
| MORNING GLORY | 009400 | 000D05 | toutes |
| DEMOLITION COMET | 009A00 | 000E04 | chasseurs |
| RUBY BULLET | 00A300 | 000608 | rangers |

- Genres GC absents de la Ver.2 : Card (TALIS, GUARDIANNA, CARD) vers Slicer, Launcher (NUG2000) vers Rifle, comme en phase 178.
- 12 modèles et 12 textures de plus (281 et 288 entrées) ; place des archives toujours suffisante.
- Hors lot : FATSIA (005601). Elle donne de la MST ; la fiche d'arme de la Ver.2 n'a pas ce champ.
- Avec les phases 186 à 201, tous les objets des zones du doc 17 sont repris, sauf FATSIA, DARK FLOW et DARK METEOR
  (Parasitic gene "Flow", Olga Flow) et Christmas Present.

## 2. Essais dans Flycast

Forêt 2, niveau 200. Monstres mis à 5000 PV pour que chaque arme frappe le même groupe.

| Personnage | Armes | Résultat |
|---|---|---|
| HUmar (ATP relevé) | FLOWEN'S SWORD, cinq DB's SWORD, MORNING GLORY, DEMOLITION COMET | toutes en main, toutes frappent |
| FOnewearl | TALIS, GUARDIANNA, cinq CARD | toutes en main, toutes frappent |
| RAmar (ATA relevée) | PHOTON LAUNCHER, NUG2000-BAZOOKA, RUBY BULLET | toutes en main, toutes frappent |
| HUmar | Quit Game, puis redémarrage à froid | les huit armes toujours là |

- MORNING GLORY a une grande portée : elle touche encore à 45 unités.
- Pas vu : jeu en ligne, console, boutique (18 arrivages pour tout voir, vérifié sous qemu).

## 3. Contrôles

Base : `zone192` (master 9bf9704). Suite complète : 569 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`4dd3ea3ca464b7fe2e9e1633dee7d404123dab00`. Extension : 214 272 octets libres (256 de moins).
