# 461 — Plafonds de stats du GC (phase 351)

_2026-12-22. Lot R4 du doc 450. Code : `tools/dc/ply243.py` (`caps_bytes`), `ext/plafonds351`. Tests : `tests/test_plafonds351.py`._

## 1. Ce qui change

En `--equilibrage gc`, la table `player_max_stats` (8C2933C8, 9 × 36 octets) prend les valeurs du GC (`PsoV3.dol`, 80447018).
Écart GC moins Ver.2 (chance : identique partout) :

| Classe | ATP | MST | EVP | PV | DFP | ATA |
|---|---:|---:|---:|---:|---:|---:|
| HUmar | +43 | +19 | +54 | 0 | +33 | +260 |
| HUnewearl | −13 | +191 | +12 | +50 | +96 | +145 |
| HUcast | +178 | 0 | −158 | +71 | 0 | +24 |
| RAmar | +83 | −202 | −22 | −23 | −16 | +199 |
| RAcast | +81 | 0 | −52 | +36 | 0 | −111 |
| RAcaseal | −41 | 0 | −43 | +93 | +100 | −190 |
| FOmarl | −13 | −10 | −108 | 0 | +7 | +121 |
| FOnewm | +39 | +17 | −68 | 0 | −7 | +184 |
| FOnewearl | −96 | +63 | +95 | −10 | −31 | +172 |

Sans matériaux, un personnage de niveau 200 n'atteint presque jamais ces plafonds. La phase 243 en touchait deux du Ver.2 (ATA de HUmar,
DFP de HUnewearl) : ils sont levés.

## 2. Les fiches existantes

À la sauvegarde et à l'envoi, 8C02C390 ramène chaque stat au plafond de la classe et **marque la fiche** (+0x3B0, bit 8 ; la marque est gardée
dans l'inventaire et lue par un opcode de quête). Avec les seuls plafonds du GC, une RAcaseal à 1 700 d'ATA aurait été réduite et marquée.

- **Plafond de fiche** : le plus haut des deux jeux. Il est rangé dans les octets libres de la même table (+0x14 de chaque ligne).
  8C02C390 le lit. Au-dessus des deux, la fiche est marquée, comme avant.
- **Gains** : `s16_add_clamped` (8C025764) ramenait au plafond une stat déjà au-dessus, même pour un gain nul. Elle reste maintenant où
  elle est, et ne monte plus.

## 3. À savoir

- **Retour au jeu d'origine**, avec `--sauvegarde v2` seulement : par défaut, le mod a son propre fichier (`PSO_V25__SYS`, phase 296), que le jeu
  d'origine ne lit pas. Avec `v2`, une fiche montée au-dessus d'un plafond du Ver.2 (par exemple l'ATA d'un HUmar au-dessus de 1 095) y sera
  réduite et marquée à la première sauvegarde. Même effet en ligne pour une console sans le mod qui ferait ce contrôle : non étudié.
- `player_get_max_display_stats` (8C029A98) lit la même table : les stats maximales affichées suivent le GC.

## 4. Code

Deux fonctions recompilées et détournées (8C02C390, 8C025764), une table écrite dans l'exécutable (324 octets). Rien en `ep`. Extension :
charge jusqu'à 8CFD91C0, bss jusqu'à 8CFE51E0 (+896 octets sur la phase 350).

## 5. Vérifié

- Table : GC en jeu, maximum des deux en fiche, 9 classes.
- qemu-sh4, vraies fonctions détournées : entre les deux plafonds, ni réduite ni marquée ; au-dessus des deux, réduite et marquée ;
  table d'origine : comme le Ver.2 ; gains sous, au et au-dessus du plafond.
- En jeu (Flycast) : la table est en place pour la classe du personnage d'essai (HUmar), tas sain. **La sauvegarde n'a pas été essayée** :
  un HUmar n'a aucun plafond abaissé, et changer d'étage n'appelle pas 8C02C390.
