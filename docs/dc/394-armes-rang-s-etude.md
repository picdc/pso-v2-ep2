# 394 — Armes de rang S du GC : étude (phase 274)

_2026-12-21. Étude sans code (plan O4). Les phases 275 à 279 porteront. Faits relevés sur l'ItemPMT des deux disques,
les preuves de decomp/tests/mwshc/units/ et le C décompilé du DOL GC (hors dépôt). Scripts : `../scratch/p271/srank.py`,
`models.py`._

## 1. Plage des codes

| | Ver.2 | GC |
|---|---|---|
| Test « rang S » | 8C1C9EE0 : groupe 0x70 à 0x88 (25 types, SABER … J-CUTTER) | 8010CE58 : 0x70 à 0x88 **et 0xA5 à 0xA9** |
| Types nouveaux | — | SWORDS A5, LAUNCHER A6, CARDS A7, KNUCKLE A8, AXE A9 |
| Construction (`srank_weapon_build`) | 8C1C9FDC : genre < 26 (0x70 à 0x89), tiré au sort si 0 | 8010CBF8 : les deux plages |
| Appelants du test | 3 (str_d_s, TItemMagEditor x2) + 1 en ligne | 5 (nom affiché, couleur d'icône, quête F862) |

## 2. Groupes au-delà de 138 (0x89)

- L'ItemPMT DC a 138 groupes (0x00 à 0x89, 0x89 = « ???? » de repli). Le GC en a 171 (jusqu'à 0xAA).
- Borne `< 0x89` en dur : environ 14 endroits prouvés (lecteurs de l'ItemPMT 8C158550 et voisins, TItemWeapon x4,
  item.cpp x4, `item_create_weapon_by_code` 8C16351C). Deux tables de l'exécutable de 0x89 entrées :
  `weapon_create_funcs` (8C322AD0) et `weapon_photon_nodes` (8C290300), **un seul mot de pool chacune**.
- Au-delà de 0x88, le Ver.2 lit un **type encodé v1/v2** (`item_encode_v2_data` 8C1C9980 : le vrai groupe en data1[5],
  15 fabriques v2). Les phases 176 à 212 ont donc logé les armes GC > 0x88 dans des variantes libres. Pour le rang S,
  impossible : le type est le groupe (genre, fabrique, portée par groupe).
- Proposition : SWORDS..AXE en **0x89 à 0x8D**, « ???? » en 0x8E. Les bornes passent à 0x8E. À vérifier : l'aller-retour
  de l'encodage v2 (sauvegarde, envoi) garde ces groupes.

## 3. Spéciaux de rang S

- GC : data1[2] = spécial de rang S, 0 à 16 (newserv, faits : Jellen, Zalure, HP-Revival, TP-Revival, Burning, Tempest,
  Blizzard, Arrest, Chaos, Hell, Spirit, Berserk, Demon's, Gush, Geist, King's). L'ItemPMT GC a 17 variantes par groupe
  de rang S, toutes identiques (même id, spécial 0).
- Ver.2 : une seule variante par groupe ; data1[2] toujours 0 (8C1C9FDC). Une variante > 0 tombe sur « ???? »
  (8C158550). Le Ver.2 a un effet **aléatoire** au tir spécial (TItemWpnOriginalName 8C24C8EC, 9 effets).
- Où le GC applique l'effet : **pas trouvé** dans cette étude (pas dans le constructeur 80120F28). À lire en 278.
- Données : 16 variantes de plus x 30 groupes x 24 octets = 11 520 octets ; trop pour le tampon. Mieux : ramener la
  variante à 0 pour le rang S dans la copie de 8C158550 (détour déjà nécessaire en 275).

## 4. Nom

- Même format sur les deux jeux : data1[6..11], trois mots de 15 bits (bit 0x80 en tête), 9 lettres de 5 bits (A..Z,
  `[\]^_`). 8C1C9F14 et 8010CD00 décodent pareil.
- Écart : la première lettre est 'A' sur GC, 'A' + drapeau « au hasard » sur Ver.2. Rien à porter.

## 5. Modèles et textures

| Type | Modèle GC | Dans les archives DC portées |
|---|---|---|
| SWORDS | 172 | oui (phases 176+) |
| LAUNCHER | 138 | oui (PHOTON LAUNCHER) |
| CARDS | 151 | oui (TALIS) |
| AXE | 31 | non ; à comparer au modèle DC de même rang |
| KNUCKLE | aucun (0xFFFF, poings) | — |

Genres GC : 15, 17, 18, 0, 1. Classes : comme les phases 176+ (KINDS), une classe DC de même genre ; GC SWORDS dérive de
la classe d'AXE (8012AA5C), LAUNCHER, CARDS et KNUCKLE sont en 80362xxx.

## 6. Place

- ItemPMT : 30 688 octets sur 38 912 en `gc` (8 224 libres). Cinq groupes : 5 fiches (120 o), 5 références (40 o), genre,
  portée (20 o), diviseur, couleur : environ 300 octets. Avec la variante ramenée à 0, rien pour les spéciaux.
- Extension : marge 185 Ko. Environ 12 fonctions recopiées (bornes), deux tables déplacées : 10 à 20 Ko.

## 7. Coût et découpage proposé

| Phase | Contenu | Coût |
|---|---|---|
| 275 | Bornes 0x89 → 0x8E, deux tables déplacées, test de rang S et `srank_weapon_build` étendus ; aller-retour de l'encodage v2 | gros (12 détours, qemu) |
| 276 | Fiches, textes, genres, portées, étoiles des 5 types ; variante ramenée à 0 | moyen |
| 277 | Classes et modèles (AXE 31 ; KNUCKLE sans modèle) | moyen, essai Flycast |
| 278 | Spéciaux 1 à 16 : lecture du GC, noms, effets | gros, inconnu |
| 279 | Sources (quête F862, récompenses), essais, option ep/gc | petit |

Risque principal : l'encodage v2 au-delà de 0x88 (275). Si l'aller-retour casse, repli : seuls les spéciaux des 25 types
du Ver.2 (276 et 278), sans les 5 types nouveaux.
