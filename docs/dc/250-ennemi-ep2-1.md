# 250 — Premier ennemi de l'épisode II sur le DC : Dolmolm (phase 145, étape Z3)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

Spec : `specs/144-ennemi-ep2-1/`. But : porter un ennemi de PSO Ep1&2 GameCube sur une carte DC.
Résultat : **Dolmolm et Dolmdarl** (type 0xDD) réécrits en C++ mwshc dans l'extension (`ext/enemy145/`),
créés par la table de la zone 16 (Vaisseau), modèle converti du disque GC à la construction
(`tools/dc/enemy145.py`), quête de démonstration `zone145` et CDI hors dépôt. Essai Flycast et console :
l'utilisateur (T006, §7).

Légende : **mesuré** = lu dans l'image, sur les disques, ou exécuté (qemu-sh4, relecture) ; **supposé** =
déduit, non essayé en jeu.

## 1. Choix de l'ennemi (T001)

Critères : peu de code propre, parent DC déjà prouvé, ressources `.nj`/`.njm`/GVM (pas de `.gj`), pas de
sous-objet propre, pas de dépendance à du code GC absent du DC.

| Ennemi GC | Code GC propre (octets, fonctions annexes comprises) | Obstacle |
|---|---|---|
| **Dolmolm / Dolmdarl** | **8 408** (33 fonctions) | aucun : parent `TObjEnePackBase` |
| Recobox | 8 772 | crée des Recon (autre classe) |
| Merillia / Meriltas | 10 268 | effets propres |
| Morfos | 11 884 | vol, tir |
| Del Depth | 12 800 | bombe (autre classe) |
| Ill Gill | 13 040 | tour seulement |
| Gi Gue | 14 124 | missile, barrière |
| Dell Biter | 16 016 | effets d'absorption |
| Gibbles | 17 104 | sauts, onde |
| Mericarol | 18 240 | bombe, malédiction |
| Gibon | 21 548 | — |

- **Mesuré.** `TObjEneDolmOlm` (GC 803000BC..80302194) dérive de `TObjEnePackBase`, la base du Booma
  (`TObjEneBeast`) et du Dimenian, prouvée sur DC (8C0E3A94, `decomp/tests/mwshc/units/TObjEnePackBase_8C0E3A94.cpp`).
- **Mesuré.** Objet GC de 1 000 octets (comme `TObjEneBeast` DC). Création par `TObjControl` (famille
  « contrôleur », decomp/docs/arch/32 §2.5). Pas de sous-objet propre : particules, `TDeadSpot`, traces d'attaque,
  fondu additif, tous présents sur DC.
- **Mesuré.** Modèle `bm_ene_abgc01_wola_body.bml` dans `gsl_seabed01.gsl` : 2 modèles NJ (abgc01 Dolmolm,
  abgc01l Dolmdarl), 9 mouvements NJM, 2 textures GVM 256 × 256 par modèle. Me1Gee et Stelth sont en `.gj` : écartés.

## 2. Comportement GC (lu dans PsoV3.dol, noms et champs DC par l'appariement)

- **Variante.** `param6 < 1` : Dolmolm (variante 0, butin GC 0x40) ; sinon Dolmdarl (variante 2, param6 = 1,
  butin GC 0x41). Chance de recul = param3 + 0,3 ; chance de danse = param4 + 0,3.
- **Phases 0 à 9** : celles de `TObjEnePackBase` (apparition, repos, déplacement, poursuite, fuite, attaque,
  dégât, mort, disparition). Centre = position + 20 (au lieu de la demi-taille).
- **IA** : comme le DC, plus deux phases. Repos : motion 1 (« wait2 ») au lieu de 0.
  Attaque : si la cible est un joueur du même étage à moins du rayon de mouvement (+0x10, 25) et si le tirage
  est sous la chance de danse, phase 11 ; sinon, à moins de 20 en hauteur, attaque gauche ou droite.
- **Phase 10, recul** : à la fin d'une attaque (délai écoulé, slot GC 98), tirage sous la chance de recul.
  L'ennemi garde la cible en face et recule (angle + 0x8000) à 4 × le pas, motion de marche à double vitesse,
  jusqu'à 50 unités, un obstacle, ou la sortie de portée (rayon de la cible + `distance_x` de l'attaque).
- **Phase 11, danse** : se tourne vers le joueur ; sous l'angle toléré (+0x18, 0x400), motion 12 « odori ».
  Pendant la danse, un joueur en face et dans le rayon est **retenu sur place** (commande 6x2C, « impose hold »)
  pendant +0x1C secondes (3 Dolmolm, 4 Dolmdarl). Fin de motion : retour à la poursuite.
- **Apparition** : fondu additif + effet d'émergence. **Mort** : effet e5 au sol (0x23) et `TDeadSpot` type 1.
- **Rendu** : celui du Dimenian (mot 3 d'une liste de polygones masqué au repos et à la mort, fondu pendant
  l'apparition, ombre au sol 1,5 × 1 × 2). En plus sur GC : rappel par nœud (`FUN_8030149c`), dessin spécial
  (`FUN_803014f8`), éclaboussures sur un sol d'eau.
- **Sons** : MusyX GC (0x4003xxxx), sans équivalent DC.

## 3. Conception DC (T002)

Sources : `ext/enemy145/dolmolm.cpp` (classe, tables de la zone 16), `include/enemy145.h` (structures DC),
`move_dc.cpp` (repli), `core.json` / `ext.json` (manifestes), `selftest.cpp` (essai sous qemu-sh4).
Aucun code GC recopié : les phases appellent les fonctions DC de `TObjEnePackBase`.

### 3.1 Objet (0x400 octets)

| Champ | DC | GC | Rôle |
|---|---|---|---|
| base | +0x000..+0x3C4 | +0x000..+0x3A8 | `TObjEnePackBase` (déplacements de decomp/docs/arch/32, gc-dc-fields.tsv) |
| `fade` | +0x3C4 (0x20) | +0x3A8 | `TMaterialFadeAdditive` (vtable 8C27531C, ctor 8C114B30) |
| `traces[2]` | +0x3E4 | +0x3C4 | `TAttackTrace_Polygon` (0xA0303030, Dolmolm 0xFFDE20BD, Dolmdarl 0xFFCDDE62) |
| `back_chance` | +0x3EC | +0x3CC | param3 + 0,3 |
| `grab_chance` | +0x3F0 | +0x3D0 | param4 + 0,3 |
| `back_dist` | +0x3F4 | +0x3D4 | distance du recul |
| `move` | +0x3F8 | (tableau global) | entrée de mouvement de la variante |

### 3.2 Vtable

Copie de celle de `TObjEneBeast` (8C272EB4, 2 + 99 mots) au chargement. Slots propres :

| Slot | Fonction | Note |
|---|---|---|
| 0 | `dolm_dtor` | traces, arbre de meute, sphères, fondu, puis 8C0E3B78 |
| 1 | `dolm_run_task` | phases 0..9 par les fonctions DC (8C0E404C…8C0E5224, slots 89/90), 10 et 11 propres ; tirage du recul ; centre + 20 |
| 2 | `dolm_render` | §2 Rendu, sans le rappel par nœud GC |
| 66, 67, 68 | IA | §2 IA |
| 89 | apparition | fondu additif (slot 5 du fondu jusqu'à 1) |
| 91 | traces | tables de points 0 → 20 pas 0,8, nœuds 0x1C-0x1D (motion 3) et 0x14-0x15 (motion 4) |
| 92 | effet de mort | 8C10875C (0x23) et 8C10859C (15) |

Slots 93 à 97 : sons du Booma DC (0x3002C…0x30031) ; slot 98 : mode édition vide (Booma).

### 3.3 Création, paramètres, ressources

- **Type 0xDD.** Hooks (`core.json`) : `enemy_create_tables[16]` (mot 8C2FA348, 8C2FA228 → table de
  l'extension = six entrées d'origine + {0xDD, `ext145_dolm_create`, 250000.0, 0}) ; table des ressources
  de la zone 16 (mot 8C2FA934, 8C2FA854 → neuf paires d'origine + {chargement, libération} du Dolmolm).
- **BattleParam : DC.** Stats/attaque/résistance du Gobooma (76/79/75) pour le Dolmolm, du Gigobooma
  (77/80/76) pour le Dolmdarl. Raison : les valeurs GC (Dolmolm Normal : 300 PV, ATP 380) sont réglées pour
  l'épisode II ; la démonstration est sur un étage de l'épisode I. Butin et nom : index 10 / 11 (Gobooma,
  Gigobooma) ; les index GC 0x40/0x41 dépassent la table DC (`get_enemy_name_text` borne à 0x32).
- **Mouvement : GC.** Entrées 0x4E/0x4F de `BattleParamEntry_lab.dat`, quatre difficultés, lues à la
  construction (`gc_move.cpp` généré, jamais versionné) : les entrées DC du Booma n'ont pas les champs propres
  (rayon de danse, angle, durée de retenue). Sans table générée (`ext/enemy145/ext.json` seul) : mouvement
  du Gobooma DC, rayon nul, donc pas de danse.
- **Attribut** : A.Beast (+0x2BC |= 2, comme la GC).
- **Modèle** : `TBinModel_load_bml` sur un descripteur propre {« zone145_dolm.bml », 2 modèles, 9 mouvements} ;
  fichier libre `/PSO/ZONE145_DOLM.BML`. Si le fichier manque, `ext145_dolm_create` rend 0 (pas d'ennemi).
- **Mesuré.** Le jeu charge déjà des BML libres par leur nom en minuscules (`bm_boss1_dragon.bml`, chaîne
  8C3090B4 ; fichier `/PSO/BM_BOSS1_DRAGON.BML`) : même voie (`TGStream_open` → `ADXF_Open`).

## 4. Ressources (T003)

`tools/dc/enemy145.py` (rien du disque dans le dépôt) :
1. extrait `bm_ene_abgc01_wola_body.bml` de `gsl_seabed01.gsl` (GC) ;
2. le convertit par `tools/convert` (`cli.py conv`) : NJ et NJM en petit-boutiste, GVM CMPR → PVM VQ ;
3. contrôle l'ordre des entrées (celui du descripteur) ;
4. génère `gc_move.cpp` ; lie l'extension ; génère la quête ; écrit le CDI ; relit tout (§6).

| Entrée (DC) | Décompressée | Contenu |
|---|---|---|
| `abgc01_wola_body.nj` | 30 728 | NJTL, POF0, NJCM, POF0 ; PVM 2 × 256² VQ (ARGB1555, RGB565), 18 448 octets chacune |
| `abgc01l_wola_body.nj` | 30 700 | idem (Dolmdarl) |
| 9 × `*.njm` | 14 692 à 22 892 | NMDM, POF0 |

- **Mesuré.** BML : 178 592 octets (88 secteurs), sha1 `157599b8…`. Textures décodées en PNG :
  `pso/scratch/p145/enemy145-work/png/` (peau bleue du Dolmolm lisible).
- **Mesuré.** Mémoire : 229 112 octets décompressés (modèles + mouvements, tas malloc9) tant que la zone 16
  est chargée ; VRAM estimée 73 792 octets (4 textures VQ).
- **Supposé.** Le BML converti se charge sur DC : aucun fichier de `tools/convert` n'a encore été essayé en jeu
  (pso-v2-ep2 decomp/docs/07).

## 5. Quête et CDI (T004)

- Quête `zone145` « Dolmolm in the Spaceship » : même machinerie que `zone144` (classe `Quest` ajoutée à
  `tools/dc/zone144.py`, défauts = quête 144, sha1 de son CDI inchangé). Étage 0x10 : 10 Dolmolm, 5 Dolmdarl,
  5 Hildebear, 5 Evil Shark, 4 Grass Assassin, 1 Chaos Bringer ; première salle : 2 Dolmolm + 1 Dolmdarl.
  Temple (0x11) : ennemis de la quête 144.
- **CDI** (hors dépôt) : `pso/scratch/p145/PSOV2_EP_enemy145.cdi`, sha1
  `4eb2cd8fb9064b4adbf748919af1f10346e181b8` (fichier `.sha1` à côté). Reconstruit deux fois : même sha1.
- Modifiés : `DP_ADDRESS.JPN` (2 067 → 2 071 secteurs : extension + musique), `QTOFFTITLELIST_*.REL` ;
  ajoutés : `ZONE145_J.DAT`, `QUEST/ZONE145_*.BIN`, `ZONE145_DOLM.BML`. Marge restante : 65 secteurs.

Construction :

```sh
python3 -I tools/dc/enemy145.py --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
  --gc-files disc/extract/files --out ../scratch/p145/PSOV2_EP_enemy145.cdi
python3 -I tools/dc/enemy145.py --selftest ../scratch/p145/selftest      # essai seul, sans disque
```

## 6. Contrôles sans émulateur (mesurés)

- Relink A refait : sha1 `cf11fa9e…` (`decomp/build/relink/`).
- Extension : 7 808 octets chargés + 448 de `.bss` (8CF80000..8CF82040), 119 symboles du jeu résolus, aucun
  manquant ; 2 mots de branchement relus après le talon ; talon sous `qemu-sh4` (paquet valide, somme fausse,
  magie fausse) : OK.
- CDI relu : paquet valide, branchements 8C2FA348 → `ext145_create_ship`, 8C2FA934 → `ext145_assets_ship` ;
  `DP_ADDRESS.JPN` = celui de l'extension aux deux mots de musique près ; quête relue (`zone144.check` :
  script, 30 placements sur le sol, menu, musique) ; BML relu identique, chaque entrée décompressée et ses
  blocs reconnus ; EDC/ECC des 2 299 secteurs écrits.
- **Essai sous qemu-sh4** (`selftest.cpp`, 29 cas, 71 fonctions du jeu remplacées par un bouchon vide) :
  descripteur et BattleParam du chargement, tables de la zone, création des deux variantes (champs, vtable,
  mouvement par difficulté), apparition, IA (réveil, fuite, phase 10 respectée, danse, attaque, hauteur),
  tirage du recul à la fin de l'attaque, recul (angle + 0x8000, pas × 4, arrêt à 50, obstacle), danse
  (motion 12, retenue de 90 images rayon 0, joueur déjà retenu, joueur hors rayon), effet de mort : 29/29.
  Une erreur volontaire dans un cas est bien signalée.
- Compatibilité : paquet `ext/demo142` sha1 `9737a99b…`, paquet `ext/ui143` identique à la phase 143
  (`f6ff5c18…`), CDI `zone144` sha1 `61f58180…`. `tools/dc/extension.py` et `tools/dc/cdi_iso.py` inchangés.

## 7. Procédure d'essai (utilisateur, T006)

1. Lancer `PSOV2_EP_enemy145.cdi`. Hors ligne, personnage niveau 20 au moins (Gobooma/Gigobooma).
2. Guilde → quêtes : « Dolmolm in the Spaceship » (15ᵉ entrée). L'accepter.
3. Téléporteur de zone près de la porte de téléportation (comme la quête 144) → Vaisseau.
4. Première salle après le départ : deux Dolmolm (bleus) et un Dolmdarl. Vérifier dans l'ordre :
   - **affichage** : modèle et textures, ombre au sol ; apparition en fondu ;
   - **animation** : attente, réveil, marche, attaques gauche/droite (traînées colorées) ;
   - **coups et mort** : dégât (motion), mort, effet au sol, expérience, objet ;
   - **recul** après une attaque (marche arrière vers 50 unités) ;
   - **danse** : au contact (moins de 25), tourné vers le joueur, il danse ; le joueur reste figé 3 s
     (Dolmolm) ou 4 s (Dolmdarl), puis repart.
5. Noter : plantage au chargement du Vaisseau (mémoire, BML), ennemi absent (fichier non trouvé : la création
   rend 0), modèle déformé ou noir (conversion), joueur figé sans fin.
6. Nom affiché au ciblage : « Gobooma » / « Gigobooma » (index DC, attendu).

## 8. Ce qui manque, écarts assumés

- Rappel de dessin par nœud de la GC (`FUN_8030149c`, nœuds 0x15, 0x1D, 0x49) et dessin spécial
  (`FUN_803014f8`, filtre GC) : non portés ; le rendu est celui du Dimenian.
- Éclaboussures sur sol d'eau, particule 0x20E de la danse : non portées (pas d'eau au Vaisseau ; table de
  particules DC différente).
- Modèle « low » de l'écran partagé GC : non porté (pas d'écran partagé sur DC).
- Sons : ceux du Booma. Nom et butin : Gobooma / Gigobooma. Statistiques : DC.
- Fondu de caméra de l'ultime du Booma DC : absent (non vu dans le rendu GC du Dolmolm).
- Zone 17 (Temple) non branchée : un seul ajout de table suffit (même recette, mots 8C2FA34C / 8C2FA938).

## 9. Recette pour un autre ennemi de l'épisode II

1. **Choisir** : code GC propre court (`analysis/gc-classes-propres.tsv`, `gc-functions.tsv`),
   parent prouvé sur DC (`TObjEnePackBase`, `TObjEnemy`), ressources NJ/NJM/GVM.
2. **Lire** la classe GC avec `gc-dc-fields.tsv` (GC +0x2A8 cible → DC +0x334, phase +0x326 → +0x30A, etc.) et
   le décalage des slots (GC = DC − 8 dans la plage `TObjAction`). Repérer les numéros GC : table de motions
   (5 mots par entrée GC → 4 mots DC), sphères, paramètres de variante, index BattleParam, BML.
3. **Écrire** la classe comme `dolmolm.cpp` : vtable copiée d'un frère DC (Booma 8C272EB4), slots propres, phases
   par les fonctions DC de la base, phases nouvelles écrites à part ; structures dans `include/`.
4. **Brancher** : mot de `enemy_create_tables[zone]` (8C2FA308 + 4 × zone) et de la table des ressources
   (8C2FA8F4 + 4 × zone) vers des copies étendues dans l'extension.
5. **Ressources** : outil de construction sur le modèle de `tools/dc/enemy145.py` (GSL GC → BML DC → fichier libre ;
   données numériques GC → source générée).
6. **Essayer** : `selftest.cpp` sous qemu-sh4 (bouchons) ; quête par `zone144.Quest(...)` ; CDI relu.

## 10. Risques (supposés)

- **Mémoire** : 229 Ko de plus dans le tas malloc9 pendant la zone 16, tas déjà réduit de 512 Ko par la réserve
  de l'extension. Un échec d'allocation au chargement du Vaisseau est le premier risque.
- **Conversion** : NJ/NJM/PVM convertis jamais essayés en jeu ; un mot de liste de polygones masqué au rendu
  (comme le Dimenian) suppose la même structure de nœuds que la GC (pointeurs vérifiés non nuls).
- **Retenue** : `player_send_impose_hold` (8C02671C) avec 90 ou 120 images et rayon 0 ; la libération est
  supposée venir du compteur `hold_expiration_frames` (+0x6B0) du joueur.
- **Ordre des appels** : le tirage du recul se fait après la fonction d'attaque DC, quand son délai finit,
  comme le slot 98 de la GC (lu dans `TObjEnePackBase_vt86` GC).
