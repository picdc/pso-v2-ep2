# 322 — Place pour l'ItemPMT (phase 204)

Spec : `specs/204-place-itempmt/`. Suite de [305](305-place-amplificateurs.md) §1 (phase 187 : 0x6800 → 0x7800).

## 1. Pourquoi
Après la phase 203, l'ItemPMT fait 29 248 octets sur 30 720 : 1 472 libres. Restent à porter (doc 17 §3, hors rang S) environ
15 armes, 6 boucliers, 44 outils et 9 mags. Fiches DC : arme et bouclier 24 octets, mag 20, outil 16, plus 1 octet
d'étoiles par id et 8 par groupe neuf : environ 1 500 octets. Ça ne tient pas.

## 2. Le tampon
- `item_pmt_load` (8C1583D4) fait `new RelFile("ItemPMT.prs", taille)` à chaque début de partie (`item_system_init`).
  La taille est le mot 8C15840C. `PrsFile` (8C193BC0) alloue cette taille dans le tas et lit le fichier compressé dans
  un tampon temporaire (`item_buff_request` : TmpBuf jusqu'à 0x3FFFF, sinon `new`), rendu aussitôt.
- Mot 8C15840C : 0x7800 → **0x9800** (38 912 octets ; 9 664 libres avec la phase 203).

## 3. Tas libre (Flycast, Normal, joueur seul, `malloc9` : total libre, plus grand bloc)

| Moment | Image 203 (0x7800) | Image 204 (0x9800) |
|---|---:|---:|
| Ville, épisode 2 | 2 079 136 / 2 037 664 | 2 070 944 / 2 029 472 |
| Arène d'Olga Flow | 783 072 / 765 504 | 774 880 / 757 312 |
| Forme 2 en combat (pire cas connu) | 444 992 / 444 928 | **436 800 / 436 736** |

Écart : 8 192 octets partout, exactement l'agrandissement. La doc 313 donnait 454 720 en forme 2 sur une image plus ancienne
(avant les phases 202 et 203 et avec un autre personnage).
