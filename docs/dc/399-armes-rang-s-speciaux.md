# 399 — Armes de rang S : spéciaux, sources, option ep/gc (phases 278 et 279)

_2026-12-22. Étude : doc 394. Phases 275 à 277 : docs 395, 397, 398. Code : `tools/dc/srank278.py`,
`ext/srank278/`, `tools/dc/srank279.py`. Tests : `tests/test_srank278.py`, `tests/test_srank279.py`._

## 1. Spéciaux de rang S (phase 278)

### Faits du GC

Lus dans le C décompilé du DOL (hors dépôt) et vérifiés sur le code machine.

- Base des armes de rang S : constructeur 8012AA5C (vtable 804A4DC8), appelé par les 19 fabriques de rang S. Contrepartie
  Ver.2 : `TItemWpnOriginalName` (8C24C67C), base des 25 `TItemWpnOn*`.
- Le constructeur range data1[2] (le spécial de rang S, k) en +0x1F8. Puis, table de sauts 804A4EC4 (17 entrées) :

| k | Nom (newserv) | GC |
|---|---|---|
| 0 | — | rien |
| 1, 2 | Jellen, Zalure | drapeau +0x1B8 \|= 0x400000 (effet propre), spécial 0x1A |
| 3, 4 | HP-Revival, TP-Revival | rien ici |
| 5 à 16 | Burning, Tempest, Blizzard, Arrest, Chaos, Hell, Spirit, Berserk, Demon's, Gush, Geist, King's | spécial 0x1A, 0x1E, 0x12, 0x16, 0x26, 0x22, 0x0D, 0x0E, 0x28, 0x04, 0x08, 0x0B |

- L'effet propre suit le drapeau 0x400020 (8011E420, 80357DEC : sinon, table des spéciaux 804F249C).
- Slot 52 (8012A88C, attaque) et slot 61 (8012A7C0, touche, genre 2) : effet propre seulement pour k = 1 ou 2 ; sinon
  la base (8011F7B8, 8011F9A4). 8012A6E0 : k = 1 : effet {11, 16.0} ; k = 2 : {12, 32.0}.
- Slot 57 (8012A964) : k = 3 : minuterie vtable 804A0AC8, 90 ; k = 4 : vtable 804A0AA8, 90.
- **Pas de tirage au sort.** Le Ver.2, lui, tire un effet sur 9 à chaque attaque spéciale (8C24CB7C, 8C077580, 6x61)
  et crée les deux minuteries de regain (HP et TP, 150) à chaque fois (slot 54).
- Les slots du Ver.2 sont décalés de 1 : GC 52, 57, 61 = DC 51 (v49), 56 (v54), 60 (v58).
- Noms : aucun texte du GC ne nomme ces spéciaux (Jellen et Zalure n'y sont que des techniques). Le nom affiché d'une
  arme de rang S n'a pas de spécial, au GC comme au Ver.2 (8010E780, str_d_s.cpp). Rien à porter.

### Ce qui change

Cinq copies de `TItemWpnOriginalName.cpp`, avec détour (`ext/srank278/core.json`) ; table `ext278_specials`
(`srank278.cpp`). k = data1[2] (+0x138 de l'objet).

| Fonction | k = 1, 2 | k = 3, 4 | k = 5 à 16 | k = 0 ou > 16 |
|---|---|---|---|---|
| constructeur 8C24C67C | spécial 0x1A, effet propre gardé | spécial inchangé, effet propre ôté | spécial de la table, effet propre ôté | Ver.2 |
| v49 8C24C7A4 (attaque) | Ver.2 (effet propre sur les cibles) | chemin normal (8C0768DC) | chemin normal | Ver.2 |
| v58 8C24C8BC (touche) | effet propre | la base (8C07669C) | la base | Ver.2 |
| apply_special 8C24C8EC | {11, 16.0} ou {12, 32.0} | — | — | tirage du Ver.2 |
| v54 8C24C710 | aucune minuterie | HP ou TP seule, 90 | aucune | HP et TP, 150 |

- « Effet propre » = bit 0x20 de +0x1FC au Ver.2 (`weapon_set_owner_special` 8C077478), comme 0x400000 au GC.
- Les 7 classes qui ont leur propre v49 (tirs : MachineGun, RocketPunch, Shuriken, Slicer, SpreadGun, SpreadNeedle,
  TwinGun) passent par v58 à l'impact : couvertes.
- k = 0 garde le Ver.2 : les armes de rang S du Ver.2 (toujours k = 0, 8C1C9FDC) ne changent pas.
- Le spécial posé est rendu dans data1[4] par v31 (8C075F48, d'après l'analyse de decomp), comme au GC (+0x1D2). Un Ver.2 non patché verra donc
  un spécial ordinaire sur ces armes.

### Essai dans Flycast (2026-12-22)

Par la coordination, image `../scratch/p278/ep`. Objet de l'arme équipée : W = mot à P + 0xBE4.
- Premier essai : groupe 0x89 (ou 0x70) en W + 0x136, k = 6 en W + 0x138, mot de contrôle 0x008900 (guide de la 275),
  puis sauvegarde et rechargement. k revient à 0. Ce n'était pas le jeu : data1[0..2] sont sauvés depuis le mot de
  contrôle W + 0x130 (`TItem::get_item_data` 8C0741B8, `item_get_code_check_bytes` 8C0751FC), pas depuis +0x138.
  **Erreur du guide de la 275** : son mot 0x008900 ne posait pas k (valable pour k = 0 seulement).
- Au GC, pas de mot de contrôle : 80101EEC recopie data1[0..2] en clair (+0xEC..+0xEE).
- Second essai : 0x89, k = 6, mot (0x89 << 8 | 6) XOR (W + 0x130), sauvegarde, rechargement. Mot décodé 0x8906,
  W + 0x138 = 6, W + 0x1E6 = 0x1E (Tempest), W + 0x1FC = 0x20F (bit 0x20 à 0), vtable de la copie 8C34C79C, nom
  « PSOGC » gardé.
- Effet sur un ennemi : pas vu (aucun ennemi au point d'arrivée).

## 2. Sources (phase 279)

- GC : F862 (`give_s_rank_weapon`, 801ECB7C) et F867 (801EC958) construisent l'arme par 8010CBF8, avec data1[2] = 0.
  Aucune voie du client ne pose un spécial de rang S : il ne vient que du serveur (objet déjà construit).
- Arguments : au GC, F862 reçoit le **groupe** (0x70 à 0x88, 0xA5 à 0xA9). Au Ver.2 (8C1C9FDC), il reçoit un **index** :
  1 à 25 → 0x70 à 0x88, 26 à 30 → 0x89 à 0x8D (phase 275), 0 = au hasard parmi les 25 du Ver.2.
- Les 18 quêtes du Labo (traduites par `quest216.py`) n'emploient ni F862 ni F867 (relevé sur les scripts DC produits).
  Rien à traduire aujourd'hui. Une quête GC qui s'en servirait demanderait de traduire la valeur du registre
  (groupe → index).
- Butin : les tables du GC (ItemPT, ItemRT) ne donnent pas d'arme de rang S. Rien à porter.
- Pour essayer sans serveur : écriture en mémoire (guide de TODO-essais).

## 3. Option ep/gc des stats (phase 279)

- Les stats des armes de rang S du GC sont bien plus basses que celles du Ver.2 : ATP 10 à 200 contre 500 à 1060,
  ATP requis 800 contre 520, grind max 50 à 250 contre 250. Les 25 types du Ver.2 diffèrent tous.
- `--equilibrage gc` : les 25 types du Ver.2 prennent déjà les stats du GC (lignes communes, phase 259). Nos cinq aussi
  (276). Rien ne change.
- `ep` : les 25 types gardent le Ver.2. Nos cinq prennent les champs de stats (`srank279.STATS` : ATP min et max,
  besoins d'ATP, MST et ATA, grind max, ATA) du groupe du Ver.2 de même genre, celui de la phase 275 :

| Type | Groupe du Ver.2 | ATP | Besoin | Grind max | ATA |
|---|---|---|---|---|---|
| SWORDS 0x89 | 0x72 | 676 à 838 | ATP 520 | 250 | 226 |
| LAUNCHER 0x8A | 0x76 | 746 à 838 | ATA 130 | 250 | 200 |
| CARDS 0x8B | 0x74 | 676 à 838 | ATP 520 | 250 | 164 |
| KNUCKLE 0x8C | 0x84 | 723 à 853 | ATA 130 | 250 | 148 |
| AXE 0x8D | 0x70 | 784 à 904 | ATP 520 | 250 | 200 |

- Classe (usability), id, étoiles, modèle, photon, portée : ceux du GC dans les deux options.
- `items176.build_pmt` et `check_pmt` : deux lignes chacun, par `srank279.ep_stats`.

## 4. Contrôles

- `tests/test_srank278.py` (4 tests) :
  - manifeste : motifs uniques, aucun autre crochet sur ces adresses, table `ext278_specials` égale à celle du GC ;
  - qemu, constructeur (base stubée), k = 0 à 17 et 0x90 : spécial et drapeau 0x20 ;
  - qemu, v58 genre 2 : k = 1 et 2, effet {11, 16.0} et {12, 32.0} (relevé sur la pile par une fausse v25) ; k = 0, le
    tirage du Ver.2 ; k = 3, 5, 16, la base ;
  - qemu, v54 : minuteries et durées selon k.
- v49 (k ≥ 3 : chemin normal) n'est vu que par la compilation et l'essai.
- `tests/test_srank279.py` (2 tests) : stats en ep (groupe du Ver.2) et en gc (GC), classe et id du GC dans les deux ;
  `check_pmt` dans les deux options. `tests/test_srank276.py` ne vérifie plus que classe et photon.
- Images : voir le journal.

## 5. Essais

Voir `docs/TODO-essais.md`.

## Essai dans Flycast, image commune zone249 (phase 286, 2026-12-22)

Image zone249 en ep. Arme 0x89 avec k = 6 écrite par le mot de contrôle, sauvée, rechargée : mot 0x8906, +0x138 = 6,
+0x1E6 = 0x1E. Au Temple (épisode 2), l'attaque spéciale (bouton X de la palette ; Y ouvre le chat de symboles) part avec une
aura d'éclairs bleus autour du joueur : l'effet de foudre de Tempest. Les cibles proches (Bm3Fly) ne perdent pas de PV : elles
volent hors d'atteinte ; le FlyNest ne prend aucun dégât, même avec A. Le dégât de l'effet sur un ennemi reste donc à relever.

## Tempest sur un ennemi (phase 294, 2026-12-22)

**La palette par défaut n'a pas l'attaque spéciale** : joueur +0x4C4 = `01 00`, `02 00` (normale), `02 01` (forte). Les essais
des phases 286 et 310 (doc 430, défaut 4) n'ont donc pas lancé le spécial avec A. Pour l'essayer : écrire type 2, id 2
en +0x4C8 et +0x4CC.

Image `../scratch/p293/defaut` (gc), Forêt 1, Ultimate, même cible (id 0x1044, 1309 PV), HUmar niveau 200. Dégât par coup :

| Arme | Spécial (+0x1E6) | Normale | Forte | Spéciale |
|---|---|---|---|---|
| Sabre commun | 0x1B | — | — | **13** |
| Sabre commun | 0x1E (Tempest) | 166 | 313 | **44** |
| Rang S 0x70, k = 6 | 0x1E | 184 | 348 | **44** |
| SWORDS 0x89, k = 6 | 0x1E | — | — | **44** |
| Rang S 0x70, k = 0 | 0 | — | — | aucun coup |

Le dégât est fixe, dépend du spécial et pas de l'arme : Tempest part, et le rang S k = 6 agit comme le spécial commun.
Non expliqué : un sabre commun 0x1D n'a donné aucun coup en 700 trames (un seul essai, pas refait).
Le « aucun effet » du doc 430 vient donc de l'essai, pas du jeu.
