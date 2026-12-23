# 512 — Heart Key et AMORE ROSE (phase 412)

_2026-12-23. Combinaisons : [295](295-combinaisons.md) ; cadeaux : [299](299-addslot-cadeaux.md) ; Berill Photon : [509](509-berill-photon.md)._

## 1. Les objets

| Objet | Code GC | Code DC | Id | Fiche du GC |
|---|---|---|---|---|
| AMORE ROSE | 00A400 | 00051A | 347 | ATP 5–7, ATA 10, MST demandée 150, grind 0, toutes les classes |
| magic rock "Heart Key" | 030E07 | 030E6A | 348 | prix 80 |

- **Piège** : 030E07 est un badge au Ver.2. D'où le code 030E6A.
- Modèle et texture de la rose : GC 195, ajoutés en fin d'archive (308 modèles, 315 textures).
- Noms et descriptions : ceux du GC, cinq langues.

## 2. Où les obtenir

- **Heart Key**, au GC : quêtes White Day et Famitsu -Maximum Attack-, et l'échange de Gallon (quête 204), un lot sur 16 ou 17
  au-dessus d'une cinquantaine de Photon Drops. Chez nous : la boutique d'outils, à tour de rôle.
  Le tour passe de 30 à 31 arrivages : le Berill Photon et la Heart Key viennent une fois sur 31.
- **AMORE ROSE** : l'Easter Egg, 7 chances sur 100, comme au GC. Elle en avait été retirée faute d'objet (doc 299).

## 3. Les six combinaisons

| Pièce équipée | Grind | Niveau | Résultat |
|---|---|---|---|
| Wand | 15 | 100 | MAGICAL PIECE |
| Staff | 15 | 110 | MAGICAL PIECE |
| Baton | 10 | 120 | MAGICAL PIECE |
| Scepter | 10 | 130 | MAGICAL PIECE |
| SPIRIT GARMENT | — | — | LOVE HEART |
| INVISIBLE GUARD | — | — | SAFETY HEART |

Il faut aussi pouvoir équiper le résultat, comme pour toute combinaison. INVISIBLE GUARD est un bouclier d'origine du Ver.2 :
le contrôle de `items176.py` ne connaissait que les boucliers portés, il l'admet maintenant et vérifie son nom.

## 4. La rose en main

Lu dans le DOL : la rose a la table de méthodes de MAHU (008C01), à deux entrées près, le destructeur et la création.
Elle est tenue, puis lancée. Côté DC : l'ossature de MAHU (Slicer, type 18), le modèle repris comme objet lancé.

## 5. Essais

**Tests** : `test_items176.py` (combinaisons permises ou grisées, tour de la boutique, tirage des cadeaux, archives, textes), `test_fiche220.py`,
`test_srank277.py`.

**Flycast**, `tests/jeu/heartkey412.py`, `../scratch/p372/image18`, hors ligne, Forêt 1, par le vrai menu :

| Geste | Résultat |
|---|---|
| Wand +15 équipée, « Use » sur Heart Key, niveau 200 | MAGICAL PIECE équipée |
| SPIRIT GARMENT équipée, même geste | LOVE HEART équipée |
| INVISIBLE GUARD équipé, même geste | SAFETY HEART équipé |
| AMORE ROSE, FOnewearl et RAmar | rose rouge en main, puis lancée, comme dans Dolphin |

Photo DC/GC : `photos/objets/amore-rose-dc-gc.png`.
Image18 contre image16 : les 267 fichiers de quête sont identiques.

**Pas vérifié** : Staff, Baton et Scepter en jeu (tests seulement), la rose sortie d'un vrai Easter Egg, une partie en ligne, la console.
