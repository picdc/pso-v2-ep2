# 625 — Préparer la publication : dépôts utilisables sans fichiers privés

_Phase 479, 29 décembre 2026._

## 1. En bref

- **Tests** : sans aucun fichier de jeu, la suite passe : 0 échec, 0 erreur, le reste sauté avec sa raison. Elle finit par la liste de ce qui manque.
- **README et `.gitignore`** des trois dépôts : liste des fichiers à fournir, chemins par défaut neutres dans ep2.
- **Outils de decomp et scripts de solo** essayés sur des clones neufs. Ce qui cassait pour une raison simple est corrigé (§ 5).

## 2. Tests sans fichiers privés

Clones neufs des trois dépôts (decomp et solo dans leur version publique), `HOME` vide, aucune variable `PSO_*`, `--slow`.

| | Avant | Après |
|---|---:|---:|
| Tests comptés | 1 480 | 1 487 |
| Erreurs | 31 | 0 |
| Fichiers de tests arrêtés dès le chargement, non comptés | 3 | 0 |
| Sautés | 1 017 | 1 051 |

- **Une seule cause** : l'exécutable DC décodé, lu sans vérifier qu'il existe.
- **Règle** (`tests/prives.py`) : une erreur « fichier introuvable » devient un saut seulement si l'élément à fournir manque **en entier**.
  Un fichier absent d'un dossier présent reste une erreur : une régression n'est pas masquée. `tests/test_prives.py` le vérifie.
- Les tests qui compilent sont sautés sans le compilateur d'époque.

Jeux de fichiers partiels, sans `--slow` : 0 échec et 0 erreur dans les cinq cas.

| Présent | Tests | Sautés |
|---|---:|---:|
| Rien, ni `gcc`, `qemu-sh4`, binutils SH, Flycast | 1 487 | 1 053 |
| Copie de newserv | 1 487 | 1 040 |
| Disque GC | 1 487 | 962 |
| Exécutables DC et vidage mémoire, sans compilateur | 1 519 | 953 |
| Disque GC et les deux CDI | 1 487 | 915 |

Avec tous les fichiers, chemins par défaut du § 4, `--slow` : **1 519 tests, 0 échec, 0 erreur, 0 sauté**. Ce sont les 1 515 d'avant et les 4 de `test_prives.py`.

### Sans les sources recompilées du jeu (30 décembre)

Le dépôt public de decomp ne contient pas `tests/mwshc/`. Or `tools/dc/extension.py` recompile des fonctions du jeu à partir de ces sources,
au moins `system_init` : aucune extension ne se construit sans elles. Elles comptent maintenant parmi les éléments à fournir.

| Dépôts publics, `--slow` | Tests | Erreurs et échecs | Sautés |
|---|---:|---:|---:|
| Seuls | 1 522 | 0 | 1 088 |
| Avec tous les autres fichiers, sauf les deux bancs de jeu en ligne (`test_jeu_*`), pas essayés | 1 543 | 0 | 588 |

## 3. Fichiers à fournir

La liste d'ep2 est dans son README ; celles de decomp et de solo, dans les leurs. Dans `decomp/tools/external/`, ep2 se sert de :

- `dc-gcc-cw`, `codewarrior-dc`, `wibo` : compilateurs d'époque, pour construire les extensions ;
- `pso-solo-enhancement/newserv` : un clone de newserv (quêtes et tables) ;
- `pso-gc` : noms du jeu GC, faits seulement.

## 4. Chemins par défaut

- Les CDI étaient cherchés dans un dossier personnel. Ils le sont maintenant dans `disc/dc/ep.cdi` et `disc/dc/v2.cdi`, ou par `PSO_CDI` et `PSO_CDI_V2`.
- **À faire sur la machine avant de fusionner** : créer ces deux liens dans le `disc/` commun. Sinon, des tests seront sautés sans erreur.
- `.gitignore` d'ep2 : `disc` et `build` sont ignorés aussi quand ce sont des liens (cas des worktrees).

## 5. decomp et solo

### Chaque outil lancé seul, sans fichiers ni réseau

77 outils de decomp et 36 scripts de solo. Aucun ne modifie un fichier versionné. La plupart s'arrêtent sur le nom du fichier absent.

| Défaut | Correction |
|---|---|
| `rebuild.sh` s'arrêtait sur le premier manque, sans dire quoi faire | liste tous les prérequis absents et renvoie au README |
| `diff_dumps.py`, `memory_map.py` : erreur de calcul incompréhensible sans vidage | message clair, comme `make_baserom.py` |
| `arch_check.py` : 178 erreurs, des chemins de `build/` et de `tools/external/` jamais publiés | comptés à part dans un clone sans `build/` ; contrôle inchangé sinon |
| solo : quatre scripts de butin cherchaient leurs tables dans `scripts/` | chemins corrigés. Relancés dans l'ordre, ils redonnent à l'octet les tables et rapports versionnés |
| solo : scripts `.psochar` avec un fichier de joueur par défaut | le fichier est un argument obligatoire |

### Reconstruction de decomp, avec les fichiers

Clone neuf, vidages et outils externes remis en liens, sans réseau. Deux défauts, que seul un clone neuf montre :

- **Valeur masquée** : `check_globals.py` refusait deux notes dont la valeur est masquée. La forme masquée est admise, mais elle n'est plus vérifiée.
- **Premier passage** : `field_names.py` lit l'export C du passage précédent. Sans lui, il perdait des noms et des types de champs, sans avertir. `rebuild.sh` garde
  maintenant la table versionnée au premier passage.

Les deux corrigés, `rebuild.sh` va au bout en 20 minutes, sur quatre cœurs :

- 20 087 fonctions décompilées, 0 échec. `build/decomp/` et `build/src/` identiques à ceux du dépôt d'origine ; symboles inchangés.
- Preuves de recompilation : 1 427 fichiers sur 1 427 conformes, après `make -C tools/cw_plugin_host`. Sans cet hôte, 659 sont sautés.
- `field_names.py`, relancé avec le nouvel export, redonne la table versionnée.
- `relink.sh` : exécutable relié identique à l'original, sha1 `cf11fa9e…`.

### Laissé tel quel

- Quelques outils de decomp donnent une erreur Python quand on oublie un argument (`match_siblings.py`, `missing_proofs.py`, `phase_rows.py`, `unit_census.py`).
- `patch-psochar.py` et `verify-psochar.py` attendent une table dans un dossier temporaire ; ils disent comment la produire.
- Scripts de solo qui lisent des vidages, le CDI ou les quêtes : essayés sans leurs fichiers seulement.
