# Recobox et Recons sur le DC (phase 184, lot B)

_Essayé depuis dans Flycast : voir `298-tour.md` §7. Les lignes « pas essayé dans le jeu » ont été retirées ; ce qui reste supposé
est listé en fin de page._

_2026-12-20. Classes GC `TObjEneRecobox`, `TObjEneRecon` et `TObjEneReconBomb` (type 0xDF).
Code : `ext/enemy184b/`. Outil : `tools/dc/enemy184b.py`. Test : `tests/test_enemy184b.py`._

## 1. En bref

- Réécriture C++ d'après le comportement lu dans `PsoV3.dol`. Aucun code GC ni donnée de disque dans git.
- **Mesuré** : 45/45 cas sous qemu-sh4, sans table GC (replis DC). Liaison seule : OK, avec et sans tables GC.

## 2. Intégration

Inclure `ext/enemy184b/core.json` et le `gc_data184b.cpp` généré (il remplace `gc_none.cpp`).

| Table | Ligne à ajouter |
|---|---|
| création | `{ 0xDF, (unsigned long)ext184b_recobox_create, 250000.0f, 0 }` |
| ressources | `{ (unsigned long)ext184b_recobox_load_assets, (unsigned long)ext184b_recobox_release_assets }` |

- Fichier disque : `/PSO/ZONE184B_RECO.BML`, 50 560 octets. Fait de `bm_ene_recobox.bml` (`gsl_jungle07.gsl`).
- Tas 32 696 octets, VRAM 41 024 octets. Code et données 19 424 octets, bss 992 (tables GC comprises).
- Objets : boîte 1 156 octets, Recon 1 120, bombe 100.
- Sons : dix entrées de plus. Numéros DC à partir de `SE_BASE` (0x30029).
- Le nombre par défaut de la table de création reste **0**, comme dans les quatre tables GC.

```
python3 -I tools/dc/enemy184b.py --selftest DIR
python3 -I tools/dc/enemy184b.py --data DIR --gc-files disc/extract/files
python3 -I tools/dc/enemy184b.py --link DIR [--data DIR --gc-files disc/extract/files]
python3 tests/run.py test_enemy184b
```

## 3. Enfants et identifiants

- Le jeu donne à la boîte un identifiant N, puis réserve `num_children` identifiants (N + 1, N + 2…).
- Il fait de même pour le rang d'état réseau.
- Total de Recons sur la vie de la boîte = `num_children` − 1, au plus 30. Onze enfants : **dix** Recons.
  Le onzième identifiant est réservé et ne sert pas.
- **Fiche à 0 enfant : boîte inerte.** Elle apparaît fermée et ne s'ouvre jamais. On peut la détruire : elle donne
  expérience et objet et compte dans la vague. Un seul enfant, ou `param4` sous 1 (0,01) : même effet.
- Un nouveau Recon prend la première place libre k (de 0) : identifiant N + k + 1.
- Un Recon **rentré** rend sa place et son identifiant ; il ne compte plus dans le total.
- Un Recon **abattu** garde sa place : son identifiant ne ressert pas.
- La liste des entités reste triée : l'insertion du jeu (8C054178) range par identifiant.

| Paramètre | Effet |
|---|---|
| `param1` | hauteur de vol, **absolue** (axe Y du monde) : 45 ± 2 + `param1` |
| `param2` | rayon du vol autour de la cible : 50 ± 5 + `param2` (au moins −30) |
| `param4` | Recons en même temps : partie entière, de 0 à 6 |
| `param6` | ≤ 0 : au sol ; 1 : au plafond ; ≥ 2 : au mur (sens de sortie et dessin) |
| `param3`, `param5`, `param7` | sans effet, comme sur GC |

## 4. Comportement

**Parent DC : `TObjEneDD_ST`**, celui du Mothmant et de son nid, dont les classes GC sont proches.

| Phase de la boîte | Rôle |
|---:|---|
| 0, 1 | cachée, puis apparition en fondu |
| 2 | fermée ; s'ouvre si un joueur est à moins de 500 et si au plus la moitié des Recons permis volent |
| 3, 4, 5 | ouverture, un Recon toutes les 30 images, fermeture |
| 6 | détruite : tous ses Recons tombent, puis la vague avance |

| Phase du Recon | Rôle |
|---:|---|
| 0 | sortie et montée à sa hauteur |
| 1 | guet, 150 images en tout ; puis il rentre |
| 2 | lance : approche, arrêt, coup |
| 3 | bombe : se tourne, largue |
| 4 | vol en cercle autour de la cible ; lance après un demi-tour, bombe après un peu moins d'un tiers |
| 5 | rentrée : s'efface sur place |
| 6, 7, 8 | recul, chute avec un rebond, éclatement |

- Au plus deux Recons d'une boîte attaquent le même joueur (quatre en Ultimate). Sinon : un autre joueur, ou le vol.
- La bombe tombe, rebondit une fois, puis attend au sol. Elle éclate au contact ou après 6 à 8 s.
- En plein vol ou contre un mur, elle éclate **sans blesser** : le GC ne pose son centre qu'au sol.

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Boîte : PV / DFP / expérience | 630 / 163 / 12 | 1228 / 304 / 55 | 1632 / 473 / 109 | 3075 / 874 / 310 |
| Recon : PV / ATP / expérience | 75 / 190 / 2 | 490 / 540 / 42 | 855 / 900 / 100 | 1688 / 1360 / 195 |
| Lance | 234 | 601 | 943 | 1702 |
| Bombe : puissance / rayon | 193 / 18 | 350 / 18 | 600 / 19 | 1000 / 20 |

Valeurs du disque GC, hors ligne.

## 5. Sons

Dans la Tour (jeu de sons 20), le GC ajoute 0x28 à l'octet bas. `se_ids()` rend les ids après ajout.

| DC | GC | Rôle |
|---|---|---|
| `SE_BASE` + 0 | 0x3A837 | un Recon sort |
| + 1 | 0x3A830 | lance ou bombe préparée |
| + 2 | 0x3A831 | coup de lance |
| + 3 | 0x3A832 | bombe larguée |
| + 4 | 0x3A833 | bombe éclate |
| + 5 | 0x3A834 | Recon abattu |
| + 6 | 0x3A835 | Recon éclate |
| + 7 | 0x3AD2F | vol pendant la lance (bouclé) |
| + 8 | 0x3B22E | vol (bouclé) |
| + 9 | 0x3E44D | recul |

## 6. Écarts au GC

| Sujet | GC | Ici |
|---|---|---|
| Hauteur de vol sous sol + 5 | Recon bloqué en phase 0, intouchable (lu, pas vu) | ramenée à sol + 5 : il sort |
| Coup de lance | frappe à chaque image du coup | une fois par joueur et par coup |
| Allocation d'un Recon ratée | place perdue | place rendue |
| Objets rares | entrées 0x43 et 0x44 | entrées DC 4 et 3 (nid, Mothmant) : table DC plus courte |
| Fondus de caméra | quatre | un |
| Reflet dans l'eau, modes de mise au point | présents | non repris |

## 7. Fidèle mais surprenant

- La lance visible s'allonge d'environ 30 unités. Le coup ne porte qu'à 15 du Recon, qui s'arrête dès 30.
  Un joueur immobile à plus de 15 n'est donc pas touché.
- `param1` est absolu : sur un sol haut, un Recon vole bas. Régler avec la hauteur du sol de la carte.

## 8. Supposé, à vérifier en jeu

- Effet, textures et couleurs des particules 0x217 et 0x218.
- Ombre, éclats, dessin de la boîte au plafond et au mur, partie sans texture du modèle.
- Volume et bouclage des deux sons de vol.
- Jeu en ligne : rien n'a été essayé.
