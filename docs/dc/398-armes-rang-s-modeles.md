# 398 — Armes de rang S : modèles, photons, traînées (phase 277)

_2026-12-22. Étude : doc 394. Phases 275 et 276 : docs 395 et 397. Code : `tools/dc/items176.py`, `ext/items176/`.
Test : `tests/test_srank277.py`. Toujours lié (ep et gc)._

## Faits

- Au DC, une arme de groupe < 0x89 prend le modèle de son groupe. Au-delà, elle prend celui de son genre
  (`TItemWeapon::activate` 8C0759A8, table `weapon_kind_texture_table` 8C309138 : entrée 0x89 + genre). Les nœuds de
  photon (8C076238) n'existent que sous 0x89. Après la 276, nos cinq armes avaient donc le modèle générique du genre,
  sans photon.
- La phase 176 passe déjà par `ext176_find` (copies de 8C0759A8 et 8C076238) : modèle, texture, photons, traînées et
  nœud du canon, lus dans une table de items176.cpp.
- Modèles du GC (ItemPMT) :

| Arme | Modèle GC | Au DC |
|---|---|---|
| SWORDS (0x89) | 172 | déjà porté (YAMATO, ASUKA…) : même entrée |
| LAUNCHER (0x8A) | 138 | déjà porté (PHOTON LAUNCHER) |
| CARDS (0x8B) | 151 | déjà porté (TALIS) |
| KNUCKLE (0x8C) | aucun (0xFFFF : poings) | modèle du genre gardé (entrée 0x91) |
| AXE (0x8D) | 31 (celui du groupe 0x20 au GC) | ajouté en fin d'archives |

## Ce qui change

- items176.cpp : 4 lignes de plus dans la table (57 → 61), avec photons, traînées et canon du GC. LAUNCHER : canon 3.
- `ext176_find` : variante ramenée à 0 pour les groupes 0x89 à 0x8D (data1[2] = spécial, 278).
- Archives : une entrée de plus (AXE, modèle et texture GC 31), après les armes tardives. ITEMMODEL 300 entrées,
  ITEMTEXTURE 307 ; mots 8C194214 et 8C1941F8 : 0x12C et 0x133.
- items176.py : `srank_drawn`, `srank_models`, `late_at`. Les index des mags (209), des boucliers à modèle (207) et des
  armes tardives se comptent depuis `late_at`, et non plus depuis la fin.
- Formule du mouvement NMDM rendue explicite (les mags seuls). Avant, elle comptait les 9 dernières entrées : depuis les
  armes tardives (210, 212), cela visait les mags 62 à 67 et les trois armes tardives. Sortie identique : seul le mag
  en entrée 65 a un NMDM au GC, et il le garde. Vérifié : les 71 anciennes entrées des deux archives sont identiques à
  l'octet entre l'image de la 276 et celle de la 277.
- Classes : celles de la 275 (fabriques copiées du groupe DC de même genre). Rien de plus.

## Contrôles

- `tests/test_srank277.py` (3 tests) : lignes de la table, entrée de l'AXE en fin d'archives, mags et boucliers non
  déplacés ; sous qemu, `ext176_find` trouve le rang S quelle que soit la variante, ni KNUCKLE ni 0x70.
- `tests/test_items176.py` : 72 entrées neuves (au lieu de 71), 93 textures nommées (AXE en a deux).

## Reste

- Essai Flycast : modèle, photon et traînée de SWORDS, LAUNCHER, CARDS, AXE ; KNUCKLE sur le modèle du genre.

## Essai dans Flycast (2026-12-22)

Image ep de la phase 277 (piste 3 `933674dd…`), hors ligne. Le Saber équipé est réécrit en RAM en 0x89, 0x8A, 0x8B, puis 0x8D,
avec le nom « PSOGC », puis rééquipé par le menu.

- Liste d'équipement : « PSOGC SWORDS » puis « PSOGC AXE » en rouge, avec leurs fiches (ATP du joueur 922 → 1102 avec SWORDS,
  1122 avec AXE). Pas de plantage aux changements.
- En ville, l'arme n'est pas montrée (comportement normal du jeu).
- Sur le terrain (étage 1), avec 0x8D équipé : une arme à photon verte en main, et une attaque avec traînée, sans plantage.
  À l'œil, je ne peux pas dire si c'est bien le modèle d'AXE du GC : à confirmer avec une image de référence.

Pas vus : LAUNCHER et CARDS en main, KNUCKLE.

## Essai dans Flycast, image commune zone249 (phase 286, 2026-12-22)

Image `tools/dc/zone249.py` en ep (master fb0dfdc, piste 3 `81c40f94…`). Pour chaque type : groupe et mot de contrôle écrits
en RAM, sauvegarde, rechargement, puis Forêt 1. Les trois armes restent après le rechargement (mot 0x8A00, 0x8B00, 0x8C00).

| Groupe | En main | Attaque |
|---|---|---|
| 0x8A LAUNCHER | grand lanceur noir et bleu | tir d'une sphère bleue |
| 0x8B CARDS | petit objet tenu dans la main | geste de lancer |
| 0x8C KNUCKLE | modèle cyan sur la main (modèle du genre) | geste de frappe |

Pas de plantage. Les cinq types de rang S ont maintenant été vus en main (SWORDS et AXE : essai précédent).
