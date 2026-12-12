# 01 — Le disque GC : dump, décodage, extraction

## Le dump

| Élément | Valeur |
|---|---|
| fichier | `Phantasy Star Online Episode I II (Europe) (EnJaFrDeEs).zip` (à la racine, non versionné) |
| image | RVZ (format compressé de Dolphin), sha1 `bb68fa94dcc83bf719474f81f487a38e17eb36e8` |
| identifiant | `GPOP8P`, disque 0, version 0 (Europe, cinq langues) |
| taille GCM | 1 459 978 240 octets |

La décompilation pso-gc vise `GPOE8P` (US). Ses adresses ne valent pas pour notre DOL européen.

## Décodage et extraction

```sh
python3 -I tools/rvz_extract.py disc/rvz/*.rvz disc/GPOP8P.iso
python3 -I tools/gcm_extract.py disc/GPOP8P.iso disc/extract
```

- `rvz_extract.py` lit l'en-tête RVZ, la table des données brutes et la table des groupes (zstd).
  Il dépaquette les groupes RVZ.
- Les zones de bourrage (58 Mo) sont écrites en **zéros** : elles ne portent aucun fichier.
  L'ISO obtenue n'est donc pas celle de Redump, mais chaque fichier est exact.
- `gcm_extract.py` lit la FST et écrit `disc/extract/sys/` et `disc/extract/files/`.
  La liste des fichiers (chemin, décalage, taille, sha1) est copiée dans `analysis/gc-files.tsv`.
- Tout `disc/` est hors dépôt (`.gitignore`).

## Contenu

- 4 569 fichiers, 1 426 Mo. Dossiers : `browser/` (1 761), `Scene/` (1 072), `Quest/` (212), `SET/` (16),
  le reste à la racine.
- Les plus gros postes : musique ADX (418 Mo), films SFD (347 Mo), `.rel` (184 Mo, 647 fichiers),
  `.afs` (149 Mo), `.gsl` (102 Mo), textures `.GVM` (104 Mo).

### Exécutables

| Fichier | Rôle | sha1 |
|---|---|---|
| `sys/main.dol` | lanceur (205 Ko) | `8fe65b47a5e6607ff4f7b978260cc30e7a0a8bcd` |
| `files/PsoV3.dol` | **le jeu** : texte 0x423A80 octets en 8000F740, bss 804FEFE0 + 0xDE484 | `cc97d526d286339fc5c44620198c89a567c4675b` |
| `files/iwanaga.dol`, `iwanagaD.dol` | navigateur web (sources `htmllex.c`, `htmlimg.c`…) | — |
| `files/switcher.dol`, `switcherD.dol` | petit programme chargé en 806C5000 | — |

Le texte GC fait 4,3 Mo, bibliothèques comprises. Côté DC : 2,4 Mo de code du jeu (8C010000..8C26C140)
et environ 0,7 Mo de SDK. Une instruction PowerPC fait 4 octets, une instruction SH-4 en fait 2 :
les tailles ne se comparent pas directement.

### Noms de classes

Extraction naïve des chaînes `T[A-Z]…` des deux exécutables (`analysis/classes-*.txt`) :

| | nombre |
|---|---|
| GC | 1 013 |
| DC | 969 |
| communs | 625 |
| GC seulement | 388 (113 `TObj*`, 72 `TAd*`, 55 `TBoss*`, 27 `TWindow*`, 23 `TO*`, 18 `TCh*`, 11 `TShop*`…) |
| DC seulement | 344 (éditeurs de debug, techniques `TECHNIQUE_*`, classes renommées…) |

Exemples GC seulement : ennemis Ep2 (`TObjEneMe1GiGue`, `TObjEneMerillLia`, `TObjEneDellBiter`,
`TObjEneEpsilon`, `TObjEneDolmOlm`, `TObjEneMorfos`, `TObjEneRecon`…), boss 5 à 8, objets de la
jungle et des fonds marins, fenêtres (`TWindowMainMenu4P`, `TWindowPartyStatus`, `TWindowSubTrade`…),
boutiques (`TShopEquipmentSequence`…), création de personnage (`TChCr*`).
