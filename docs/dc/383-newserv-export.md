# 383 — Tables de l'image pour un newserv local (phase 264)

_2026-12-22. Plan du doc 381 §4. Spec : `specs/264-newserv-export/`. Outil : `tools/dc/newserv_export.py`.
Test : `tests/test_newserv_export.py`._

## 1. L'outil

Lit la piste 3 d'un GDI construit (`gdi_build.GdiIso`) et copie quatre fichiers, sans conversion : newserv lit ces
formats (doc 381 §1.6).

| Fichier de l'image | Nom écrit | Contrôle |
|---|---|---|
| `PSO/ITEMPT.AFS` | `ItemPT-dc-v25.afs` | 80 entrées, sinon refus |
| `PSO/ITEMCT.AFS` | `ItemCT-dc-v25.afs` | — |
| `PSO/ITEMRT.AFS` | `ItemRT-dc-v25.afs` | 80 entrées, sinon refus |
| `PSO/ITEMPMT.PRS` | `ItemPMT-dc-v25.prs` | — |

Et `v25-tables.json` : sha1, taille et entrées de chaque fichier, sha1 de la piste 3, contenu de `equilibrage.json`
(option `--work`).

**Refus** : un dossier de sortie dans ce dépôt ou dans pso-v2-decomp. Dans un autre dépôt git (le `system/tables/` d'un
newserv), il faut `--newserv`, et aucun des cinq noms ne doit y être suivi.

## 2. Installation locale

Deux façons (décision de l'utilisateur, 2026-12-22 : fichiers non suivis dans le newserv local permis) :

1. Dans le newserv local, non suivis :
   `python3 -I tools/dc/newserv_export.py --gdi ../scratch/p263/gdi/disc.gdi --work ../scratch/p263/work --out ../scratch/p181/newserv/system/tables --newserv`
2. Dans un dossier de lancement à part (ce que font les essais de la phase 268) : `../scratch/p263/ns/newserv/system/`
   reprend par liens tout le `system/` du newserv, sauf `tables/`, qui reprend chaque table par lien, plus les quatre
   fichiers. Le dépôt newserv n'est pas touché.

Un serveur, un équilibrage : gc (décision de l'utilisateur). Une image ep sur ce serveur aurait le butin serveur gc.
Les 40 entrées Ep2 sont les mêmes en ep et en gc (doc 381 §1.5).

## 3. Mesures (image gc de la phase 264)

Image : `zone249.py build … --equilibrage gc` sur master 4916acb, piste 3 `3438c420…`. Sortie : `../scratch/p263/tables/`.

| Fichier | Taille | sha1 | Entrées |
|---|---:|---|---:|
| `ItemPT-dc-v25.afs` | 688 128 | `7540cc21440e…` | 80 |
| `ItemCT-dc-v25.afs` | 688 128 | `d0533d519a64…` | 40 |
| `ItemRT-dc-v25.afs` | 606 208 | `660ac3d00a2f…` | 80 |
| `ItemPMT-dc-v25.prs` | 10 818 | `f4d49ec9a52e…` | — |

newserv (phase 263 à 266) au démarrage : « Loading DC V2.5 item definition table », puis l'ItemPT avec son ItemCT et
l'ItemRT, sans erreur. `v25-tables.json` est ignoré par newserv (nom hors des préfixes qu'il lit).

## 4. Test

`tests/test_newserv_export.py` : un petit GDI fabriqué (piste 3 seule, ISO avec `/PSO/`) ; quatre fichiers identiques
aux sources, 80 entrées, manifeste ; refus d'une AFS de 40 entrées ; refus dans ce dépôt et dans decomp ; dépôt tiers
seulement avec `--newserv` et sans nom suivi. L'image réelle, si elle est là : sommes égales à celles de l'ISO.

Phase 269 (doc 388) : `--maps DOSSIER` copie aussi les cartes d'objets de l'épisode 2 (`setdatae2.rel`, objets, `n.rel`).
