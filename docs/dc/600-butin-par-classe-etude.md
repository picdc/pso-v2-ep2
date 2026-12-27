# 600 — Butin de l'épisode 2 par classe (phase 460)

> Remplacé par la phase 462 (doc 602) : une table par classe, plusieurs rares par monstre, deux épisodes. L'option reste la même.

_2026-12-27. Étude acceptée par l'utilisateur, puis réalisée (§9). Demande de l'utilisateur : dédier chaque Section ID à une
classe (HU, RA, FO) en épisode 2, tous les rares restant accessibles, armes ajoutées comprises. Tables lues :
sortie de `items176.py data` sur master 21af0c0, équilibrage gc. Chiffres : sortie de l'outil du dépôt._

## 1. L'épisode 1 : ce qui a été fait

Source : dépôt `solo/` (`docs/pso-v2-loot-redesign-plan.md`, `project.md` §5, `docs/build-custom-cdi.md`).

- Trois sections refaites, dans les quatre difficultés : Skyly (HU), Purplenum (RA), Pinkal (FO). Les sept autres n'ont pas changé.
- La suite prévue (3 HU, 3 RA, 3 FO, 1 mixte, trois tables identiques par classe) n'a pas été faite.
- Déploiement : un CDI d'essai a été construit. Pour newserv, les docs se contredisent (« déjà déployé » dans
  `build-custom-cdi.md`, « pas encore appliqué » dans `project.md`). Non tranché ici.
- **L'image de ce dépôt n'a pas ces tables.** En gc (défaut), l'épisode 1 a celles du GC ; en ep, celles du disque.
- **Limite trouvée.** Le disque n'a qu'un rare par monstre, section et difficulté. Le JSON en empilait plusieurs ; la version pour
  disque les a réduits à un. 18 des 257 rares ont alors disparu des trois sections refaites (GAE BOLG, SOUL BANISH, FLIGHT CUTTER…).
  Un seul manque dans l'ensemble des dix sections. La même méthode ne garantit donc pas l'accès.

## 2. Méthode : échanger, ne rien retirer

Pour chaque difficulté et chaque monstre, on garde les dix cases du GC (objet et taux) et on les **redistribue** entre les
dix sections. Même chose pour les caisses, zone par zone.

- Le taux de lâcher par monstre (ItemPT) est le même dans les dix sections : vérifié, 0 écart. Un objet déplacé garde donc sa chance.
- Rien n'est créé ni retiré : même objet, même monstre, même difficulté, même nombre de sections.
- L'ItemPT ne change pas. Seul `ITEMRT.AFS` change (entrées 40 à 79), à taille égale.
- Le serveur lit le même fichier (`newserv_export.py`) : disque et serveur restent identiques.

Choix des places : moindre coût, plus une prime aux armes de classe encore absentes des trois sections de leur classe.

**Classe d'une arme** : celle qui peut seule l'équiper (ItemPMT de l'image) ; sinon le type d'arme, comme en épisode 1. Sabres et
pistolets sont souples. Armures, boucliers, unités, mags et outils sont neutres.

## 3. Attribution des sections

| Classe | Sections | Arme ordinaire favorite (poids ItemPT Ep2) |
|---|---|---|
| HU | Skyly, Bluefull, Oran | Sword, Partisan, Dagger |
| RA | Viridia, Greennill, Purplenum | Shot, Rifle, Mechgun |
| FO | Pinkal, Redria, Yellowboze | Wand ; pas de favorite nette pour les deux autres |
| Mixte | Whitill | Slicer |

C'est la suite logique de l'épisode 1 (mêmes Skyly, Purplenum, Pinkal). Comme on redistribue tout, les résultats du §4 ne dépendent
pas de ce choix : Whitill peut prendre la place d'une autre sans perte.

## 4. Preuves chiffrées

**Accès.** Rares différents, taux de lâcher non nul, toutes sections :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Aujourd'hui | 69 | 80 | 113 | 162 |
| Proposition | 69 | 80 | 113 | 162 |

Mêmes ensembles. Contrôlé aussi case par case : pour chaque monstre et chaque zone de caisses, mêmes objets et mêmes taux.

**Armes de la classe trouvables dans ses trois sections** (avant → après, sur le total) :

| | Normal | Hard | Very Hard | Ultimate |
|---|---|---|---|---|
| HU | 8 → 12 / 12 | 14 → 18 / 18 | 19 → 29 / 29 | 35 → 48 / 48 |
| RA | 7 → 8 / 8 | 11 → 11 / 11 | 12 → 18 / 18 | 22 → 22 / 22 |
| FO | 2 → 4 / 4 | 11 → 13 / 13 | 13 → 15 / 15 | 17 → 21 / 21 |

**Armes de monstres que la classe ne peut pas équiper**, dans ses trois sections (avant → après) :

| | Hard | Very Hard | Ultimate |
|---|---|---|---|
| HU | 18 → 1 | 25 → 5 | 37 → 1 |
| RA | 20 → 4 | 28 → 10 | 33 → 4 |
| FO | 20 → 5 | 40 → 11 | 49 → 13 |

Le reste vient de monstres qui n'ont presque que des armes d'une autre classe. En caisses, il en reste une (FO, Normal).

**Le prix.** Les objets neutres vont plus souvent ailleurs. Neutres différents trouvables dans les trois sections de la classe :

| | Normal | Hard | Very Hard | Ultimate |
|---|---|---|---|---|
| HU | 37 → 35 / 45 | 27 → 26 / 34 | 28 → 22 / 46 | 32 → 18 / 63 |
| RA | 38 → 38 / 45 | 25 → 25 / 34 | 31 → 29 / 46 | 36 → 38 / 63 |
| FO | 41 → 41 / 45 | 30 → 29 / 34 | 36 → 39 / 46 | 47 → 45 / 63 |

487 cases de monstres sur 1938 changent d'objet, soit une sur quatre.

## 5. Armes ajoutées

72 armes portées, hors rang S :

| Origine | Nombre | Avec la proposition |
|---|---:|---|
| Lâchées en épisode 2 | 29 | toutes gardées, chacune trouvable dans une section de sa classe si elle en a une |
| Lâchées en épisode 1 seulement (SANGE, TALIS, GUARDIANNA, cinq cartes, PHOTON LAUNCHER…) | 22 | inchangé |
| Lâchées nulle part | 21 | inchangé |

Les 21 dernières ont une autre source, comme prévu : 12 par une recette du GC (DARK BRIDGE, SANGE & YASHA, DARK FLOW…), 8 par
Montague (doc 447), AMORE ROSE par l'Easter Egg (doc 512). Leurs ingrédients lâchés par les monstres restent accessibles.

Règle proposée : suivre le GC. Ces armes ne reçoivent pas de lâcher nouveau.

Exemples en Ultimate : RED SCORPIO (Barba Ray) passe d'Oran à Greennill ; ZANBA est en Skyly, Bluefull, Oran et Yellowboze ;
NEI'S CLAW en Bluefull ; ANGEL HARP en Greennill ; PINKAL CARD en Pinkal.

## 6. Écart au GC

Un seul : la section qui donne chaque rare. Monstres, objets, taux et difficultés restent ceux du GC. Les guides de butin en ligne ne
seront plus justes pour l'épisode 2.

## 7. Choix de l'utilisateur (2026-12-27)

1. Tables **différentes** entre les trois sections d'une classe.
2. **Échange strict** : objets et taux du GC gardés.
3. Baisse des objets neutres pour HU en Ultimate : **acceptée**.
4. Whitill **mixte**.
5. `--butin-sections classe` par **défaut** ; `gc` disponible.
6. Épisode 1 : même méthode, à étudier en phase 461.

## 8. Limites

- « Accessible » veut dire : présent dans une table avec une chance non nulle. La présence de chaque monstre sur les cartes n'est pas revue.
- Parasitic gene "Flow" figure aussi à la ligne 0x4E, de taux nul (doc 320) : cette ligne n'est pas comptée.

## 9. Réalisation

- `tools/dc/sections460.py` : l'échange, sans dépendance, au même résultat à chaque passage. Appelé à la fin de `items176.generate`.
- L'outil refuse de construire si l'échange n'est pas strict, ou si le taux de lâcher d'un monstre dépend de la section.
- Option lue par `zone216.py`, choix écrit dans `sections.json` du dossier de travail.
- `newserv_export.py --verifier-tables DOSSIER` compare les quatre tables d'un serveur à celles de l'image.
- **Déploiement** : réexporter les tables avec l'image. Aucun changement de code du serveur.
- Tests : `tests/test_sections460.py`. Banc : `tests/jeu/sections460.py`.
