# 552 — Resta à MST / 2 et Anti selon son niveau (phase 432)

2026-12-25. Règles 38 et 40 du doc 370. Code : `ext/regles432`. Hors ligne seulement.

## 1. Resta (règle 38)

- GC 80013194, cas 6 : soin = puissance + MST / 2 du lanceur. Ver.2 8C047E80 : puissance + MST entière.
- La fonction du jeu (3 276 octets) n'est pas recompilée. Le mot 8C271720 mène à `ext432_resta_hit`, qui met la MST du lanceur à moitié,
  appelle le soin du jeu, puis la remet.
- Exemple : MST 301, puissance 100. Soin de 250 au lieu de 401.

## 2. Anti (règle 40)

GC 8001065C. Ver.2 8C0470C8 : tout Anti soigne tout.

| Niveau d'Anti | États soignés en plus |
|---:|---|
| 1 | poison |
| 2 | ralentissement |
| 3 | paralysie |
| 4 | confusion |
| 5 | choc |
| 6 | Jellen, Zalure |
| 7 | gel |

- Le mot 8C2712E8 mène à `ext432_anti_hit` : les états trop forts sont cachés le temps du soin, puis rendus avec leur durée et leurs drapeaux.
- Sol Atomizer et les autres objets ne passent pas par là : inchangés.
- La règle 3 (Anti de groupe dès le niveau 2) reste à part.

## 3. Tests

`tests/test_regles432.py`, avec les vraies fonctions du jeu sous qemu : soin exact, MST rendue, MST négative ; les huit états à chaque niveau
d'Anti, un mélange de trois états, règle coupée, en ligne.
