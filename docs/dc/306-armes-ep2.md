# 306 — Armes restantes de l'épisode 2 (phase 188)

_2026-12-20. Spec : `specs/188-armes-ep2/spec.md`. Suite de [305](305-place-amplificateurs.md)._

## 1. Objets

| Arme | Code GC | Code DC | Classe prise en Ver.2 |
|---|---|---|---|
| MUSASHI | 008900 | 00030A | Dagger (comme YAMATO) |
| SANGE | 008A00 | 001009 | celle de YASHA |
| ZANBA | 009700 | 00020D | Sword |
| HITOGATA | 008C02 | 00050E | Slicer (comme MAHU), carte lancée |
| DANCING HITOGATA | 008C03 | 00050F | Slicer |
| PARTISAN of LIGHTNING | 009500 | 000E03 | Double saber |
| RIKA'S CLAW, NEI'S CLAW | 009800, 009B00 | 000D03, 000D04 | Claw |
| ANGEL HARP | 009900 | 00070A | Rifle |
| Book of HITOGATA | 030E0A | 030E3A | outil |

- Ids 0x29A à 0x2A3. Les 70 objets d'avant gardent les leurs.
- Book of HITOGATA, « Use » avec HITOGATA +9 équipée, niveau 100 : DANCING HITOGATA (table de combinaisons du GC).
- Les combinaisons gardaient les codes GC des armes : l'outil les traduit maintenant, comme les boucliers.
- Classes permises : celles du GC. NEI'S CLAW : HUnewearl seule. ANGEL HARP : rangers et forces féminines. ZANBA : hommes.

## 2. Hors lot

- SANGE & YASHA, GULD MILLA : sur GC, on « utilise » une arme. Il faut d'abord ajouter « Use » aux armes dans le menu.
- DARK FLOW, DARK METEOR : il faut Parasitic gene "Flow", qui vient d'Olga Flow (Lieux).

## 3. Essais dans Flycast

Forêt 1, niveau 200. Le scénario lit le code de l'arme en main avant de frapper.

| Arme | Personnage | Résultat |
|---|---|---|
| MUSASHI, SANGE | HUmar | Rappy tué |
| ZANBA | HUmar | Booma touché |
| PARTISAN of LIGHTNING, RIKA'S CLAW, NEI'S CLAW | HUnewearl | Booma touché |
| ANGEL HARP | RAcaseal | Rappy tué |
| HITOGATA, DANCING HITOGATA | FOnewearl | Booma tué |

- Book of HITOGATA sur HITOGATA +9 : DANCING HITOGATA, équipée à la place. Gardée après Quit Game et redémarrage à froid.
- NEI'S CLAW et ANGEL HARP barrées pour un HUmar et un RAmar : voulu, d'après le GC.
- Non vérifié : à deux joueurs, en ligne, achat en boutique, console.

## 4. Place

- Image complète (`zone192.py`, base de la phase 192) : contrôle bon, 215 968 octets libres. Essai court dessus : ZANBA,
  HITOGATA et Book of HITOGATA bons.
- Suite complète : 568 tests, 0 échec, 17 sautés.
- Extension : 160 octets de plus. Aucun fichier ajouté : modèles et textures vont dans les archives du jeu (39 entrées en tout).
- Mots du jeu modifiés : aucun de plus.
