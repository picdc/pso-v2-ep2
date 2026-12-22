# 366 — Puissance des techniques du GC (phase 281)

> **Corrigé par la phase 302 (doc 422).** Les pas du §3 étaient écrits dans des fonctions détournées, donc sans effet. Ils sont
> maintenant dans les copies recompilées, avec ceux de GiFoie et de Megid.

## 1. Écart relevé

Banc p261, Montagne en Ultimate (`scratch/p261/banc/montagne-u`) : le coup « phase 20 » de l'Ul Gibbon fait 96 sur GC,
104 sur DC, en ep comme en gc. Ce n'est pas Foie : en Ultimate, le Gibbon non meneur lance Gi Zonde
(`ext/enemy154a/gibbon.cpp`, `TTecGiZonde_create`), le meneur Megid.

## 2. Cause

Dégâts d'une technique sur le joueur (`TObjAction_receive_attack` 8C047E80, cas 3 = foudre) :
(puissance + MST du lanceur × 0,5) × (100 − ETH) × 0,002.
Ul Gibbon : MST 560, niveau de technique 0 (fiche BattleParam +0x18) ; joueur : ETH 0.
- DC : base de Gi Zonde 240 → (240 + 280) × 0,2 = 104.
- GC : base 200 → (200 + 280) × 0,2 = 96.

La résistance et la formule sont les mêmes. Seule la table des techniques diffère.

Puissance, même règle sur les deux jeux (hors mode bataille) :
- niveau < 15 : base + pas × niveau ;
- niveau ≥ 15 : forme[1] × niveau + forme[0].

| | DC | GC (PsoV3.dol) |
|---|---|---|
| base | 1er flottant de la ligne 8C310248 + tech × 0x40 | 1er flottant de la ligne 804CC5BC + tech × 0x2C |
| pas | immédiat d'un `mov #imm` dans `TTec*_init_params` | s16 de la ligne, en +0x24 |
| formes | `tech_level_forms` 8C310708 (19 × 2 s16) | 804CC900 (19 × 2 s16) |

`tech_get_level_params` (DC 8C0ADF80) ne touche pas la puissance.

## 3. Correction

`tools/dc/tec281.py`, branché dans `tools/dc/zone249.py`, seulement en `--equilibrage gc` (`equilibrage.gc_any()`).
Il écrit dans l'exécutable du disque (clé `exe_data`, comme la phase 243) les valeurs du GC qui diffèrent :
- bases : RaFoie, Barta, GiBarta, RaBarta, Zonde, GiZonde, RaZonde, Megid (8 × 4 octets) ;
- pas : Foie, RaFoie, Barta, GiBarta, RaBarta, Zonde, GiZonde, RaZonde (8 mots de 4 octets, alignés : le contrôle par
  mots de `tools/dc/relocate.py` refuse un octet seul) ;
- formes : 76 octets.

Soit 17 plages, 8 + 8 mots et 76 octets ; 0 octet d'extension. En ep, rien ne change : Gi Zonde reste à 104.

Gardés : le pas de GiFoie (décalage ≪ 3, GC 26) et celui de Megid (≪ 2, GC 3). Ce sont des décalages, pas des
immédiats : ils demanderaient un détour. Écart au niveau 14 : en gc, GiFoie 372 contre 624 sur GC, Megid 83 contre 69 (au niveau 0,
seule la base compte, et elle est prise au GC).

Ces valeurs valent aussi pour les techniques du joueur : c'est l'équilibrage GC, voulu en `--equilibrage gc`.
`python3 -I tools/dc/tec281.py --gc-files DIR` affiche les écarts et la puissance aux niveaux 1, 15 et 30.

## 4. Essai

Image zone249 en `--equilibrage gc` (`scratch/p281/gdi`) : contrôle OK. Banc de la branche phase261-banc, côté DC
seul, Montagne Ultimate, 2 essais : 12 coups de Gi Zonde, tous à 96, comme le GC. Restent les coups physiques de
la phase 12 (308, 462), qui n'arrivent pas au GC : un autre écart (doc 380).
Relevés : `scratch/p281/banc/montagne-u/resultats.json` (étiquette tec281).
