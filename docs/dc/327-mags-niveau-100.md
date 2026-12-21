# 327 — Mags du niveau 100 (phase 209)

_2026-12-21. Spec : `specs/209-mags-niveau-100/`. Suite de [326](326-cellules-noel.md)._

## 1. Objets

| Type | Mag | Id DC | Modèle / texture DC | Modèle GC |
|---|---|---|---|---|
| 0x39 | Deva | 32B | 11F / 126 | GJ |
| 0x3A | Rati | 32C | 120 / 127 | GJ |
| 0x3B | Savitri | 32D | 121 / 128 | GJ |
| 0x3C | Rukmin | 32E | 122 / 129 | GJ |
| 0x3D | Pushan | 32F | 123 / 12A | GJ |
| 0x3E | Diwari | 330 | 124 / 12B | GJ |
| 0x3F | Sato | 331 | 125 / 12C | NJ avec mouvement (gardé, `njm.convert`) |
| 0x40 | Bhima | 332 | 126 / 12D | GJ |
| 0x41 | Nidra | 333 | 127 / 12E | GJ |

- Sur GC, les mags sont aux entrées 0xC7 + modèle et 0xDC + texture des archives (table 8043E0B8 / 8043E0C0 du DOL).
- Le DC demande le modèle n + 0x97 (genre 2) : au-delà de 0x39, cela tombe sur les boucliers (0xD1). `ext209_mag_texture`
  demande nos entrées par le genre 1 (comme les boucliers de la phase 207). « ???? » garde le modèle 0xD0 du DC.
- ItemPMT : neuf fiches avant « ???? », qui passe du rang 0x39 au rang 0x42 (comme sur GC). Pas d'étoiles ni de description
  (le GC n'en a pas pour ces ids).

## 2. ItemMagEdit
- Lignes par type : sous-objets (12 octets), paires de palettes (2), octet f_0C (1), stade (1). Les lignes 0 à 0x38 du GC et
  du DC sont identiques. Le nouveau fichier : lignes du DC, puis les neuf lignes du GC, puis la ligne « ???? » du DC (67 types).
- Palettes : 21, identiques au GC au boutisme près ; couleurs (par couleur, pas par type) : celles du DC.
- 2 080 → 2 336 octets ; tampon de chargement 0x1000 (8C07D290).
- Seconde table de sous-objets du DC : jamais lue (8C07F9EC rend 0) ; complétée de la même façon.

## 3. Code (`mag209.cpp`, fonctions de preuve de `TItemMag.cpp`)
- Bornes 57 → 66 : `mag_get_evolution_stage` (8C07F390), `mag_load_model_data` (8C07F400), `mag_evolve_to` (8C080074).
- `activate` (8C07D508) : modèle par `ext209_mag_texture`.
- `mag_check_evolution` (8C07EAF8) : au niveau ≥ 50, multiple de 5, stade < 4, `ext209_level100` d'abord ; l'évolution du
  niveau 50 seulement si le type n'a pas changé (comme le GC 801126A8).
- Règle du GC (FUN_80111b5c, faits) : niveau ≥ 100 ; s = section % 3 ; indice = 2 s + (femme) + 6 (ranger) ou 12 (force) ;
  hunter, ranger ou force exigé. Condition : s = 0 : POW + MIND = DEF + DEX ; s = 1 : POW + DEX = MIND + DEF ;
  s = 2 : POW + DEF = MIND + DEX (niveaux de stat). Table (8043E138) :
  hunter 39 3B 3A 3B 3A 3B ; ranger 3D 3C 3D 3C 3D 3E ; force 41 3F 41 40 41 40.
- Les neuf mags sont au stade 4 : plus d'évolution.

## 4. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_mags_niveau_100`) | 6 classes × 10 sections × 4 jeux de stats | type de la table quand l'égalité tient, rien sinon ni au niveau 95 |
| Flycast, Forêt 1, HUmar | porter les neuf, un à un | neuf modèles distincts, texturés |
| Flycast, HUmar PURPLENUM | Varaha niveau 99 (DEF 25,05 POW 24,91 DEX 25 MIND 25) + Monomate | « Level Up! », Rati niveau 100, modèle vu ; 023A64 relu dans la sauvegarde |

Pas vu : les autres classes en jeu, Sato en mouvement de près, jeu en ligne.
Note : en jeu, les stats chargées d'une fiche de personnage ont perdu 1 ; l'essai a posé les stats en mémoire avant le repas.

## 5. Contrôles
Image `zone193.py` (master 78bc850) : « contrôle : OK », piste 3 sha1 `fe9f8c653a471ee83dadf30be55627d71f5ab98b`.
Extension : 206 336 octets libres. ItemPMT : 30 496 octets sur 38 912.
