# 545 — Banc à deux consoles (phase 346)

_2026-12-25. Étape 0 du doc [544](544-ep2-plusieurs-humains.md). Outil : `tests/jeu/deux346.py`. Test : `tests/test_deux346.py`.
**Aucun code de jeu, extension : 0 octet, aucun mot du jeu modifié.**_

## 1. Résultat

Deux consoles dans la même partie d'**épisode 1** ont les mêmes monstres : mêmes identifiants, mêmes dégâts, mêmes
interrupteurs, sur les étages 1, 2, 3, 6, 7 et 8 (Forêt, Grottes, Mines, Ruines). Aucune erreur du serveur. Une exception, vue une fois (§5).

## 2. Ce que le banc compare

Chaque relevé est pris en une seule image du jeu, sur chaque console.

| Donnée | Adresse | Comparée |
|---|---|---|
| Graine de la partie | 8C428B00 | égale |
| Fiches d'ennemis et identifiants, tous étages | `*8C47F754`, comptes en 8C47F7A0 | égales |
| États des ennemis (drapeaux, dégâts, effets), tous étages | `*8C47F810`, 12 octets, compte en 8C47F818 | égaux |
| États des objets de carte | `*8C47F80C`, 4 octets, compte en 8C47F814 | égaux |
| Interrupteurs, 18 étages | 8C473540, 32 octets chacun | égaux |
| Cartes tirées, 18 étages, et mode d'étages | 8C4F23C0, 8C527F44 | égales |
| Monstres vivants, si les joueurs sont au même étage | table des entités | même liste, même classe, mêmes PV |
| Place des monstres | +0x3C | **pour information** |

Un message met quelques images à passer : la comparaison recommence jusqu'à quinze fois, et seul un écart qui reste est une faute.

## 3. Scénario

A joue seul et tue ou blesse, puis B arrive (6x6B à 6x6E), puis chacun frappe à son tour, puis les boutons, puis B passe en ville pendant que
A continue, puis B revient. Les coups sont ceux du jeu : les PV des monstres ne sont jamais écrits. B est faible exprès, pour laisser des monstres blessés.
`--temoin` fausse un état chez B à la fin : le banc doit le voir, et il le voit.

```
PSO_NEWSERV=/chemin/absolu python3 -I tests/jeu/deux346.py IMAGE.gdi NOM --etages 1,3 --temoin      # --ep2 : partie d'épisode 2 (347)
```

## 4. Deux faits du jeu d'origine, à ne pas prendre pour des défauts en épisode 2

- **Les places diffèrent beaucoup** : jusqu'à 222 unités entre les deux copies d'un même monstre. Le jeu n'envoie pas la position des monstres.
- **Numéro d'objet d'un monstre mort, ou d'une caisse ouverte** : un joueur d'un autre étage garde l'ancien numéro, celui de l'étage voit « déjà donné » (0xFFFF).
  L'écart n'a pas d'effet vu. Le banc le compte à part (« butin »).

## 5. Pas expliqué

Mines (étage 6), une fois sur cinq passages : B revient de la ville et ne voit que quatre des sept monstres de A. Les états partagés restent égaux.
C'est du code du jeu, que nous n'avons pas changé. La cause n'est pas trouvée. Si cela revient, le banc relève la salle et la classe, puis amène B près de A.

## 6. Pas vérifié

- Trois et quatre consoles ; lenteur d'un vrai modem ; console réelle.
- L'épisode 2 : c'est l'objet des phases 347 et 348.
