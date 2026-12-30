# Flycast strict (phase 484, docs/dc/630)

Flycast v2.6 avec `STRICT_MODE` et un petit correctif (`strict.patch`). Il émule les caches du SH-4 et refuse un accès mémoire mal
aligné, comme la console. **Tous les bancs qui passent par `tests/jeu/pilote.py` l'utilisent par défaut.**

- Construire : `tests/jeu/flycast_strict/construire.sh [SOURCES] [COEURS]`. Rien n'est téléchargé. Sortie :
  `../scratch/flycast-strict/flycast`, avec `CONSTRUCTION.txt` (commit, correctif, options, sommes).
- Le binaire est fait pour ce processeur (`-march=native`) : le reconstruire sur une autre machine.

| Variable | Effet |
|---|---|
| `PSO_FLYCAST=normal` | le Flycast installé (`/usr/bin/flycast`), plus rapide, ne voit pas ces fautes |
| `PSO_FLYCAST_STRICT=CHEMIN` | un autre binaire strict |
| `PSO_STRICT_SUIVRE=1` | noter un accès mal aligné et continuer, pour en trouver plusieurs d'un coup |
| `PSO_SALE=7` | mémoire quelconque à l'allumage (1 RAM, 2 VRAM, 4 son) |

Les fautes sont dans `flycast.log` de la partie, lignes `P484` ; `Partie.fautes()` les rend, et la fermeture affiche les premières.
Un accès près de l'adresse 0 (`LIT-HORS`, `a=0000…`) compte comme une faute : c'est un pointeur nul, et la console y lit sa ROM, pas des
zéros. Les autres accès hors de la RAM (ROM, modem) ne comptent pas : le jeu d'origine en fait.

## Ce qu'il faut savoir

- **Compter un cœur par console.** Deux Flycast stricts sur un cœur ralentissent beaucoup : un essai peut manquer de temps.
- Couper un banc avec `timeout -s INT` : avec le signal par défaut, Flycast reste en route.
- La mémoire a les tailles de la console, comme en mode normal. Le coût des défauts de cache est compté ; le temps de dessin ne l'est pas.
- Il ne voit pas un débordement de la zone de polygones (TA) : la sonde du TA reste nécessaire.
- Un essai sans faute ne vaut que pour ce qui a été chargé et dessiné. Le contrôle des modèles d'une image est à part :
  `python3 -I tools/convert/alignement.py IMAGE.gdi`.
