# 251 — Première arme GC dans le jeu DC : DARK BRIDGE (phase 146, étape O1)

_Déplacé de `pso-v2-decomp` le 2026-12-12 (decomp ne garde que la décompilation). Chemins relatifs à la racine de pso-v2-ep2 ; `decomp/` est le lien vers pso-v2-decomp._

Spec : `specs/145-arme-gc-1/`. Plan : `docs/00-plan.md`, étape O1.
Résultat : `tools/dc/weapon146.py` (génération à la construction depuis les deux disques), `ext/weapon146/ext.json`
(patchs de code par l'extension), un CDI de démonstration hors dépôt. Essai Flycast et console : l'utilisateur (T005, §7).

Légende : **mesuré** = lu dans l'image, les fichiers ou le code prouvé ; **supposé** = déduit, non essayé en jeu.

## En bref

- **Arme** : DARK BRIDGE, classe GC 0x9F, genre 11 (canne, comme Rod), sans spécial. C'est la seule arme absente
  du DC parmi les 7 modèles `.nj` d'`ItemModel.afs` GC (§1).
- **Place sur DC** : variante 7 du groupe 0x0B (Rod, classe `TItemWpnRod` = `TItemWeapon` simple), id 0x254.
  Pas de nouveau groupe : la borne 0x89 reste en place.
- **Données** (générées) : `ITEMPMT.PRS`, `ITEMMODEL.AFS`, `ITEMTEXTURE.AFS`, `TEXT*.PR2/PR3` (5 langues).
  Tous les objets DC gardent leurs octets.
- **Code** (extension) : modèle et texture propres à la variante, pas de nœud photon, l'arme en vente à la boutique
  d'armes, cinq mots (borne des étoiles, nombre de fichiers des deux AFS, taille d'une place de modèle et du tampon).
- **CDI** : `pso/scratch/p146/PSOV2_EP_weapon146.cdi`, sha1 `5c62518f14ad8fbabd4bad5081f674d69bc5aa79`.
  Variante d'essai sans exigence de MST : `PSOV2_EP_weapon146_mst0.cdi`, sha1 `21506714ebc5f68fb6bf4cdebfcdf5e7fe6523e3`.

## 1. Choix de l'arme (T001)

**Mesuré** (`ItemModel.afs` GC, PMT GC, textes GC) : 7 entrées sur 303 sont en Ninja chunk.

| Entrée | Fichier | Objet GC | Sur DC ? |
|---:|---|---|---|
| 54 | `wxmS03_e_e_sp_rbuki_gj.prs` | WOK OF AKIKO'S SHOP (classe 0x37) | oui (groupe 0x37) |
| 84 | `wxmR02_g_t_sp_rbuki_gj.prs` | RABBIT WAND (0x55) | oui (groupe 0x55) |
| 189 | `wxmR02_p_m_sp_rbuki_gj.prs` | **DARK BRIDGE (0x9F)** | **non** |
| 227, 254, 255, 263 | `mxm3_ser01/25/26/27_body_gj.prs` | corps de mags | — |

DARK BRIDGE est donc le seul choix. Fiche GC (mesurée) : usage 0xFC (forces seulement, même codage que le DC),
ATP 185–400, MST requis 900, ATA 34, spécial 0, photon 0, bonus de stats 51 = (4, 0, 50, 0), 11 étoiles,
genre 11. Champs propres à la V3 non repris : `tech_boost` 18 (table V3 absente du DC), traînées, comportement.
La description GC parle d'une « griffe » ; le genre de la table GC est bien 11 (canne). Le texte GC est gardé tel quel.

## 2. Chemin d'un objet sur DC (T001, mesuré)

| Étape | Où | Fait |
|---|---|---|
| Code d'objet | `ItemData` octets 0..2 | arme : 0, groupe (1..0x88), variante |
| Entrée PMT | 8C158550 `item_pmt_get_weapon` | `tables[groupe].entries[variante]` si variante < nombre ; sinon l'entrée « ???? » du groupe 0x89. Aucun autre accès aux armes du PMT dans le code |
| Tables par groupe | genre 8C158810, portée 8C1585BC, diviseur de vente 8C158834, sons 8C15898C, nœuds photon 8C290300, fabrique 8C322AD0 | indexées par le **groupe** ; une variante hérite de celles de son groupe |
| Modèle | 8C0759A8 `TItemWeapon::activate` → 8C19373C `item_texture_request(cls, 0, groupe, forcée)` | modèle = texture = **groupe − 1** dans `ItemModel.afs` / `ItemTexture.afs` ; la texture peut être forcée (`forced_texture_index`, 0xE4..0xEA pour cinq classes) |
| Chargement | 8C194428 `TItemTextureRequest_run_task`, 8C194004 | entrée PRS lue en entier dans un tampon de 0x3000 (8C193CA0), décompressée, blocs NJ recopiés dans une **place de 0x1C00** (12 places, tampon de 0x15000, 8C194160) |
| Fichiers AFS | 8C194160 `item_texture_afs_create` | partitions ADXF 0xB4 (`ItemModel.afs`, 0xE4 fichiers) et 0xB5 (`ItemTexture.afs`, 0xEB) ; le tampon de partition est taillé sur ce nombre, ADXF y écrit le nombre lu dans l'index |
| Nom | 8C1C7C74 `item_get_display_name` | `language_text[3][id]` |
| Description | 8C1C80D0 | `language_text[8][id]` (collection 8 : 0x215 entrées ; au-delà, la lecture tombe dans la collection 9 qui suit) |
| Étoiles, rareté | 8C15892C `item_pmt_get_star_value` | `stars[id − 0x4E]` si 0x4E ≤ id ≤ **0x214** (mot 8C15894C), sinon 0 ; rare si > 8 |
| Création | 8C1635AC → 8C16351C | `weapon_create_funcs[groupe]` ; groupe 0x0B → 8C078300 `TItemWpnRod_create` (seul le destructeur diffère de `TItemWeapon`) |
| Équipement | 8C16380C | classe (usage), ATP/ATA/MST requis, niveau |
| Attaque | genre du groupe (11) | animations et portée de la canne ; dégâts depuis l'ATP de l'entrée PMT |
| Encodage v1/v2 | 8C1C9980 | ne touche que les groupes ≥ 39 : le groupe 0x0B passe tel quel |

## 3. Limites et comment elles sont levées

| Limite (mesurée) | Valeur DC | Besoin | Levée par |
|---|---|---|---|
| Tampon `ItemPMT` (8C1583D4) | 0x6800 | 25 184 octets (+256) | rien : ça tient |
| Borne de groupe 0x89 | 0x88 groupes | aucun nouveau groupe | rien : variante 7 du groupe 0x0B |
| Variantes d'un groupe | nombre du PMT | 8 au lieu de 7 | données : les 7 cannes recopiées en fin de réservoir, puis l'arme ; référence (8, nouveau début) |
| Modèle par groupe | groupe − 1 | modèle propre à la variante | extension : `activate` recompilée, variante 7 → `item_texture_request(cls, 0, 0xE5, 0xEB)` |
| Nœuds photon par groupe (Rod : 1, 1) | 8C290300 | pas de photon | extension : `load_model_data` recompilée, nœuds −1 pour la variante |
| Fichiers des AFS | 0xE4 / 0xEB | 0xE5 / 0xEC | extension : deux mots de 8C194160 (8C194214, 8C1941F8) |
| Place d'un modèle | 0x1C00 | 0x1D20 (NJCM 7 376 + NJTL 36, alignés) | extension : mots 8C194548 (0x2000) et 8C194224 (tampon 0x18000, +12 Kio de tas) |
| Tampon de lecture | 0x3000 | 5 743 et 5 594 octets compressés | rien |
| Étoiles | ids ≤ 0x214 | id 0x254 | données (table prolongée par des zéros, 11 en 0x254) + mot 8C15894C = 0x254. Les mags (ids 0x21B..0x253) lisent 0 comme avant |
| Bonus de stats | 64 entrées | (4, 0, 50, 0) absent du DC | données : entrée 64 ajoutée. Le code 4 a le même sens sur les deux disques (paires communes identiques) |
| Textes | collection 3 : 0x254 ; 8 : 0x215 | id 0x254 | données : 3/0x254 = nom ; 8/0x215..0x253 = les mots lus là avant (début de la collection 9) ; 8/0x254 = description |
| Disque | fichiers jointifs, marge 167 secteurs | AFS plus longs | données : la zone d'index (0x80000) des deux AFS raccourcit de 3 secteurs, les entrées descendent, la nouvelle est ajoutée ; même taille de fichier |

Aucun tampon de texte à agrandir : 8C1053C0 `load_pr2_pr3` alloue selon la taille du fichier (mesuré).

## 4. Génération (T002) : `tools/dc/weapon146.py`

```
python3 -I tools/dc/weapon146.py build --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
    --gc disc/GPOP8P.iso --out ../scratch/p146/PSOV2_EP_weapon146.cdi \
    [--exe decomp/build/relink/dp_address.relink.bin] [--ep2 ../pso-v2-ep2] [--work DIR] [--mst-req N]
python3 -I tools/dc/weapon146.py check --cdi OUT.cdi --base IN.cdi --gc … --work DIR
```

- `--gc` : l'image GCM (lue par sa FST) ou son dossier `files/` extrait. Mêmes octets dans les deux cas (mesuré).
- Convertisseurs de la phase 141 (`tools/convert`) : PRS, AFS, PMT, textes, NJ, GVM → PVM.
- **ItemPMT** : entrée DC bâtie depuis la fiche GC (champs V2) ; `v2_a9_*` = 0 comme toutes les cannes.
  25 184 octets, 8 943 compressés (5 secteurs, en place).
- **Modèle** : NJ GC permuté (gros → petit-boutiste) ; NJTL + NJCM gardés, mouvement `NMDM` retiré (aucune
  classe d'arme simple ne lit `equip_motion`, mesuré dans `TItemWeapon`). 25 objets, 13 modèles, 158 triangles.
- **Texture** : CMPR 128×128 → ARGB1555 VQ ; PVM comme ceux d'objets du DC (drapeaux 0x109 : nom et index global
  1 206 240, absent des PVM d'`ItemTexture.afs`).
- **Textes** : nom et description de la langue GC correspondante (japonais en Shift-JIS). Graines de chiffrement d'origine.
- **Piège trouvé** : 9 entrées DC (fin de la collection 9, collection 12) pointent **dans les tableaux** et non vers des
  chaînes. `TextSet` (`tools/convert/text.py`) garde leur ancienne valeur quand les tableaux bougent.
  L'outil les recale avec leur tableau. Le `text-add-names` de la phase 141 a le même défaut (à corriger là-bas).
- **Extension** : `tools/dc/extension.py ext/weapon146/ext.json` lancé par l'outil (aucun changement de l'outil). Trois
  fonctions de preuve modifiées (détours 8C0759A8, 8C076238, 8C18B540), cinq mots. Charge 8CF80000..8CF80440.
  L'outil vérifie que les constantes du manifeste sont les siennes.
- **CDI** : `tools/dc/cdi_iso.write` (aucun changement de l'outil) : 13 fichiers en place, `DP_ADDRESS.JPN` +1 secteur,
  `1ST_READ.BIN` glisse d'un secteur. 3 642 secteurs réécrits, EDC/ECC justes.

## 5. Obtention hors ligne (T003) : la boutique d'armes

Choix : la boutique (une fonction de preuve) plutôt qu'une quête (la seule entrée morte du menu hors ligne est prise
par la phase 144). `shop_generate_equipment_list` (8C18B540, `str_TWeaponRandom.cpp`) recompilée : après le tirage,
DARK BRIDGE (0, 0x0B, 7) est ajouté avant le tri ; si la liste est pleine (16 articles, niveau ≥ 43), il prend la
dernière place. Prix (formule de 8C1C8370, calculé) : 400² / 5,0 = **32 000 mésètes**.

## 6. Contrôles sans émulateur (mesurés, `check.txt` du brouillon)

- Fichiers : 1 705 identiques, 14 changés (les attendus), aucun ajouté.
- ItemPMT : 567/567 objets DC identiques par code ; seul nouveau : (0, 0x0B, 7) ; tables identiques sauf étoiles et
  bonus prolongés ; tient dans 0x6800.
- AFS : 228/228 et 235/235 entrées identiques ; entrées contiguës ; index 0x80000 → 0x7E800.
- Modèle relu : 158 triangles identiques à ceux du modèle GC ; place 0x1D20 ≤ 0x2000.
- Texture relue : PNG `pso/scratch/p146/check/darkbridge_dc.png` (et `_gc.png`) ; PSNR 32,9 dB contre la GC.
- Textes (5 langues) : toutes les anciennes entrées lisent les mêmes octets ; 3/0x254 et 8/0x254 relus.
- Exécutable : relink A `cf11fa9e…` ; décodé = relink A + 198 octets (réserve, talon, mot d'entrée) ; paquet valide,
  14 mots de branchement relus ; désassemblage de la fonction `activate` liée : `cmp/eq #11`, `cmp/eq #7`, 0xE5, 0xEB.
- Talon sous `qemu-sh4` : OK (rapport de `tools/dc/extension.py`).
- Construction déterministe (deux builds, même sha1). `ext/demo142` : paquet `9737a99b…` ; CDI `zone144` : `61f58180…`
  (inchangés).

## 7. Procédure d'essai (utilisateur, T005)

1. Lancer `PSOV2_EP_weapon146.cdi` (ou `_mst0` pour un personnage sans 900 de MST). Hors ligne.
2. Pioneer 2, boutique d'armes. La liste contient **DARK BRIDGE** (nom de rare), prix 32 000.
   Noter : nom, couleur, prix, liste qui s'ouvre sans plantage.
3. L'acheter avec une force (FOmarl, FOnewm, FOnewearl). Inventaire : nom, description (« A claw imprinted with
   Olga Flow DNA… »), ATP 185–400, ATA 34, MST requis 900 (0 avec `_mst0`), 11 étoiles.
4. L'équiper : **modèle en main** (texture rouge et sombre, sans lueur photon). Un bâton de Rod à sa place veut dire
   que le détour d'`activate` n'agit pas ; rien en main, que le modèle ou la texture n'a pas été lu.
5. En Forêt 1 : attaques normales, fortes, techniques. Animations de canne ; dégâts cohérents avec l'ATP ; une stat +50 par le
   bonus de code 4 (même code sur les deux disques ; quelle stat : à noter).
6. Équiper puis déséquiper plusieurs armes, revenir en ville : pas de plantage ni de modèle abîmé (les 12 places
   de 0x2000).
7. Sauver, quitter, recharger : l'arme reste dans le sac.

### Résultat dans Flycast (agent, 2026-12-20)

Image `PSOV2_EP_weapon146.cdi`, hors ligne, FOnewm d'essai de niveau 200 (MST 934). Captures : `pso/scratch/p146/essai/captures/`.

| Point | Vu |
|---|---|
| Boutique | en vente, nom en jaune, **96 000** mésètes (le triple du prix calculé au §5) |
| Achat, équipement | ATP +400, ATA +34, DFP +50, MST requis 900 ; description et 11 étoiles |
| En main (Forêt 1) | le bon modèle, tenu comme une canne, suit les animations |
| Combat | attaques normale et forte : dégâts affichés, trois Boomas tués |
| Changement d'arme | DARK BRIDGE → rien → Rod → DARK BRIDGE, sans défaut |
| Sauvegarde | « Quit Game », redémarrage à froid : toujours là et équipée |
| Même carte, disque sans l'arme | « ???? », « Cannot Equip », allure d'une Rod, pas de plantage |

**Couleur (expliquée en phase 176, [292](292-objets-temple.md) §4 : mélange additif du modèle GC).** L'arme est orange vif, même à l'ombre ; sa texture est brune (au plus 132, 90, 66 ; à l'écran
jusqu'à 255). Les drapeaux de bande relus dans le modèle GC ignorent la lumière (0x1B), ce qui explique l'ombre, pas
l'excès de lumière. Pas de comparaison avec une GameCube : défaut ou aspect voulu, on ne sait pas.

Non essayé : techniques lancées avec l'arme, vente, banque, en ligne, vraie console. Le personnage a été posé près du
comptoir et des monstres par l'outil ; achat, équipement, attaques et sauvegarde passent par les boutons.

## 8. Mesuré, supposé, écarts

| Point | Niveau |
|---|---|
| Chemin de l'objet, bornes, tampons (§2, §3) | mesuré (preuves, désassemblage) |
| ADXF lit le premier décalage et les tailles dans l'index de l'AFS (zone d'index raccourcie acceptée) | mesuré dans `ADXF_GetPtStat` ; lecture en jeu supposée |
| Le DC dessine les types de sommets 41/44 et de polygones 4, 5, 8, 19, 65 | supposé (présents dans les BML du DC) |
| Le jeu ne lit l'arme qu'à travers `item_pmt_get_weapon` | mesuré (code du jeu) ; `ItemDLL.dll` non lu |
| Nœud photon retiré, pas de mouvement `NMDM` | choix ; aspect exact supposé |
| Portée, sons, diviseur de vente : ceux de Rod (GC : portée 14 au lieu de 17) | écart assumé |
| `tech_boost` GC (bonus de techniques) | non repris : table V3 absente |
| Personnage sauvé avec l'arme chargé dans un jeu sans patch | l'objet devient « ???? » (vu dans Flycast, §7) |

## 9. Recette pour un autre objet GC

1. Trouver le modèle : champ `model` de la fiche PMT V3 → `ItemModel.afs` GC. NJ : `nj.convert` ; GJ : attendre F6.
2. Choisir un groupe DC du même genre dont la classe est `TItemWeapon` simple (pas de comportement propre),
   ajouter une variante en fin de réservoir (outil : `build_pmt`). Un nouveau groupe demanderait de lever la borne
   0x89 dans une dizaine de fonctions (§2) : à éviter.
3. Nouvel id = nombre de noms de la collection 3 ; prolonger étoiles (mot 8C15894C) et collection 8 (en recopiant
   les mots lus avant).
4. Ajouter le modèle et la texture en fin d'AFS en raccourcissant la zone d'index ; monter les deux nombres de
   fichiers (8C194214, 8C1941F8) ; vérifier la place (≤ 0x2000 désormais) et le tampon de lecture (≤ 0x3000).
5. Étendre la condition de `activate` (et de `load_model_data`) à la nouvelle variante ; un tableau
   {groupe, variante, modèle, texture} dans l'extension servira dès le deuxième objet.
6. Moyen d'obtention : la liste de boutique (même détour) ou une récompense de quête (`qop_B3_item_create`).

## 10. Brouillon

`pso/scratch/p146/` : `decomp/build/` (données générées, `ext/` = sortie de l'extension, `build.txt`), `check/`
(`check.txt`, PNG), `build_mst0/`, `check_mst0/`, `an/` (scripts d'analyse).
