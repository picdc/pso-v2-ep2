# 472 — Classes GC : tables et stats (phase 372)

_2026-12-23. Suite de l'étude [471](471-classes-gc-etude.md). HUcaseal 9, FOmar 10, RAmarl 11._

Le jeu accepte maintenant ces trois classes, avec leurs stats du GC. On ne peut pas encore les créer (phase 374), et leur corps est
provisoire : celui de RAcaseal, FOnewm et HUnewearl (phase 373).

## 1. Option

| | |
|---|---|
| (absente) | présentes avec `--equilibrage gc` (ou `gc:LISTE`) et `--sauvegarde v25` ; absentes sinon |
| `--classes-gc on` | refus si l'une des deux conditions manque |
| `--classes-gc off` | rien dans l'image |

Une image sans les classes ramène un tel personnage à HUmar, comme le jeu d'origine. **À écrire dans les notes de version.**

## 2. Ce qui change

`ext/classes372` (code) et `tools/dc/classes372.py` (tables, écrites dans le dossier de travail, jamais versionnées).

| Fonction | Changement |
|---|---|
| 8C02C30C `char_class_sanitize` | 0 à 11 |
| 8C034E20 `visual_config_validate` | classe et drapeaux jusqu'à 11 ; bornes d'apparence de la ligne de modèles |
| 8C034C7C, 8C034D28 | classe → ligne de modèles, par `ext372_row` ; les lignes 9 à 13 restent les apparences spéciales |
| 8C0351C8 `get_default_visual_config` | apparences par défaut du GC |
| 8C0356AC | tout est ouvert pour ces classes : le masque du DC n'a que 9 places par sorte |
| 8C23BA90 (fin de Dark Falz) | place et mouvement d'une classe de même corps ; sans cela, lecture hors des tables |
| 8C028810 (un mot) | bruit de pas métallique de HUcaseal. **Corrige le doc 471 §3.2** : ce son dépend bien de la classe |

Tables à 12 lignes : plafonds, stats du niveau 100, base, résistances, attaque, gains et EXP, drapeaux, tailles, objets de départ.
Onze mots changés. Les lignes 0 à 8 sont celles d'avant, à l'octet.

- Sources GC : 80447018 (plafonds), 804471C8 (base), 80447408 (attaque), 804D3D1C (drapeaux), 804D3D4C (tailles), 804D9524
  (apparences), `PlyLevelTbl.cpt`.
- Stats du niveau 100 : pas de table trouvée au GC. On prend la ligne de HUcast, FOmarl et RAmar, qui ont la même base.
- Objets de départ : lignes des mêmes classes (sabre, canne, pistolet).
- Matériaux (`ext296_limite`) : 250 pour FOmar et RAmarl, 150 pour HUcaseal, comme au GC.

## 3. Contrôles

- qemu-sh4, fonctions du jeu : base, gains et EXP des trois classes sur 200 niveaux, égaux au GC ; bornes de classe ; apparences
  0 à 11 gardées, 12 et au-delà ramenées à HUmar ; lignes de modèles en ligne et hors ligne (`tests/test_classes372.py`).
- Flycast, hors ligne, équilibrage `gc`, fiches écrites en mémoire. Ville puis Forêt, un combat, passage du niveau 1 au niveau 5 :

| | Classe, drapeaux | PV / PT au niveau 1 | Stats au niveau 5 (ATP, MST, EVP, PV, DFP, ATA) |
|---|---|---|---|
| HUcaseal | 9, 0x32 | 44 / 0 | 60, 0, 60, 34, 25, 65 |
| FOmar | 10, 0x85 | 29 / 79 | 27, 70, 53, 29, 14, 37 |
| RAmarl | 11, 0x46 | 29 / 20 | 34, 36, 55, 25, 21, 77 |

Aucune marque de validation ni de triche. Image : « contrôle : OK ».

## 4. Coût

- Extension : 11 392 octets. Marge : 81 664 (93 056 avant).
- Tas, TA, disque : aucun changement prévu, pas mesurés dans cette phase. Aucun fichier de quête touché.

## 5. Pas vérifié

- La fin de Dark Falz avec une de ces classes, et le bruit de pas à l'oreille.
- La sauvegarde puis la relecture d'un tel personnage : phase 374.
- Le costume : 9 au plus pour l'instant, bornes du corps provisoire. Le jeu n'écrit qu'un chiffre de costume dans le nom des
  textures (8C034B20) : à changer en 373 pour les 18 costumes.
