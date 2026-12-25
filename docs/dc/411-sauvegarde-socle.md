# 411 — Socle du fichier PSO_V25__SYS (phase 296)

_2026-12-22. Coordination. Suite de l'étude 410. Spec : `specs/296-sauvegarde-socle/`. Module : `ext/sauve296/`.
Option : `tools/dc/sauve296.py`. Tests : `tests/test_sauve296.py`, invariants FICHE et SAUVE, `tests/jeu/sauve296.py`._

## 1. Ce qui change

- Le fichier de la fiche s'appelle `PSO_V25__SYS` et prend 20 blocs (15 avant).
- Contenu : en-tête VMU 0x280, image d'origine 0x16FC chiffrée comme avant, puis le bloc d'extension de 0xE84.
  0x280 + 0x16FC + 0xE84 = 0x2800 = 20 blocs tout juste.
- `PSO______2GC` (cartes de visite) ne change pas. Commun aux deux jeux.
- Commentaire VMS : « PSOV2.5/MAIN » (au lieu de « PSOV2/MAIN_DATA »), pour distinguer les deux fichiers sur la carte.
- L'ancien `PSO______SYS` n'est jamais écrit ni effacé par notre version.

## 2. Bloc d'extension (`ext/sauve296/include/sauve296.h`)

| Décalage | Taille | Champ |
|---|---|---|
| +0x000 | 4 | marque `P25S` |
| +0x004 | 2 | version 1 |
| +0x006 | 2 | taille 0xE84 |
| +0x008 | 4 | CRC-32 (polynôme 0xEDB88320) du bloc, ce champ compté à 0 |
| +0x00C | 4 | drapeaux : 1 converti, 2 refait à la lecture |
| +0x010 | 4 | nombre d'objets en banque (phase 297) |
| +0x014 | 140 × 0x18 | banque, places 61 à 200 (phase 297) |
| +0xD34 | 8 | compteurs de matériaux : puissance, esprit, esquive, défense, chance, précision ; 2 réservés |
| +0xD3C | 0x148 | réserve, à zéro |

- CRC seul, pas de chiffrement (décision de l'utilisateur).
- En mémoire, le bloc vivant est `ext296_ext()` (`_ext296_vif` ; à part du tampon d'écriture depuis la phase 297,
  doc 412 §4).
- `ext296_image()` en fait une copie et scelle le bloc (marque, version, taille, CRC) à chaque construction du fichier.

## 3. Mots et fonctions

Trois mots posés :

| Adresse | Avant | Après | Rôle |
|---|---|---|---|
| 8C32529C | `____` | `V25_` | nom : la chaîne 8C325298 devient `PSO_V25__SYS` ; tous ses lecteurs suivent |
| 8C17E568 | E40FD530 | E414D530 | `char_files_init` : `mov #15,r4` → `mov #20,r4` (`char_file_vmu_blocks`) |
| 8C03FA30 | 8C1CCA48 | `ext296_continuer` | mot littéral de `frontend_goto_start_menu_wrap` (« CONTINUE ») |

Dix fonctions recompilées de leurs preuves (`TAdVmuSaveCheck.cpp`, `TAdTitleMenu.cpp`), chacune détournée :

- Les six qui construisent le fichier : `main_data_build_vmu_image` 8C17F434, `vmu_build_main_data_file` 8C17FAA0, et
  les quatre copies en ligne du même corps (`char_file_save_to_vmu` 8C18055C, `char_file_force_save` 8C181708,
  `char_file_save_after_item_drop` 8C182354, `char_file_save_inventory_only` 8C182D74). Même retouche : données
  `ext296_image()`, taille 0x16FC + 0xE84, commentaire VMS.
- `char_file_decode_loaded_image` 8C17FBB0 : après la fiche, `ext296_load()` lit le bloc.
- `char_file_init_new` 8C17E9C0 : bloc vide pour un personnage neuf.
- `title_check_system_file` 8C03FA5C et `title_poll_system_file` 8C03FC64 : `ext296_find_sys()`, le nouveau fichier,
  sinon l'ancien. « CONTINUE » reste possible avant la conversion.

Mesures (module seul, ep) : 13 888 octets chargés, bss 9 632, paquet 14 184 octets, 33 mots de branchement. En gc,
plus 9 004 octets de données (copie des gains, §5). Tailles recompilées : celles de l'original à 16 octets près.
Image commune : gc, extension 374 688 octets sur 523 264 (marge 148 576), 396 mots posés ; ep, 361 568 (marge
161 696), 387 mots.

## 4. Conversion à sens unique

Où : « CONTINUE » à l'écran titre passe par `frontend_goto_start_menu_wrap` (8C03FA28 : `mov.l`, `jmp @r0`, `nop`,
puis le mot 8C03FA30). Ce mot saute à `ext296_continuer` au lieu de l'écran de choix de carte.

Un premier essai plaçait la conversion dans `frontend_check_vmu_space`. Flycast a montré que cette fonction n'est
appelée que pour « NEW GAME » : la carte restait « sans fichier ». Corrigé par le mot 8C03FA30.

`ext296_convert()`, pour chaque lecteur :

1. Seulement si `title_choice_flag_get() == 1` (« CONTINUE »).
2. Seulement si le nouveau fichier est absent (-251) et l'ancien présent (0). Carte occupée : rien.
3. Place : 20 blocs, plus les cartes de visite si ni `PSO______GCD` ni `PSO______2GC`. Sinon rien n'est écrit.
4. Lecture de l'ancien fichier (`buLoadFile`) dans le tampon, décodage par le chemin du jeu
   (`char_file_decode_loaded_image`, donc même contrôle de console et de CRC). Refus : rien n'est écrit.
5. Bloc neuf, drapeau « converti », compteurs estimés (§5). Écriture immédiate du nouveau fichier
   (`vmu_build_main_data_file`, `vmu_save_file`). Les chemins de sauvegarde exigent le fichier présent.

Carte occupée (`buIsExistFile`, `buGetDiskFree` ou `vmu_find_drive_with_file` rendent -1 ou -2) : attente, 600 images au
plus.

Puis `ext296_continuer` : si une carte avait l'ancien fichier seul sans la place, et qu'aucune carte n'a le nouveau,
écran `TAdVmuSpace` (raison 0, comme une nouvelle partie). Sinon, l'écran de choix de carte, comme avant.

Nouvelle partie (« NEW GAME ») : pas de conversion. Le nouveau fichier est créé à la première sauvegarde ; l'ancien
reste. Un « CONTINUE » suivant lit le nouveau.

Relecture d'un `PSO_V25__SYS` : bloc valide gardé tel quel. Bloc faux (CRC, marque) avec image bonne : fiche lue, bloc
refait (drapeau « refait », compteurs estimés). Image fausse : tout refusé, comme l'original.

## 5. Estimation des compteurs de matériaux

Décision de l'utilisateur : d'après les stats. Pour un personnage converti (ou un bloc refait) :

- Base = stats de départ de la classe + gains de niveau jusqu'à son niveau, bornés aux maxima de la classe, comme
  `char_file_set_level` (8C027B60).
- Compteur = (stat − base) / 2 pour ATP, MST, EVP, DFP, LCK ; (ATA − base) / 20 pour la précision (ATA en dixièmes ;
  +2 par matériau, `TItemObjStatusUp` 8C258C80). Négatif : 0.
- Somme des six bornée à la limite GC (cinq, sans la précision, avant la phase 298 ; doc 413) : 250 pour les humains (classes 0, 3, 6), 150 sinon.
  Au-delà, chaque compteur est réduit en proportion. Précision bornée à 255.
- HP et TP ne sont pas comptés (ils ont leurs propres matériaux ; la limite GC ne les compte pas).

Table de base choisie : **les gains de la Ver.2 d'origine, toujours**. Raison : un personnage converti a gagné ses
niveaux sur le disque d'origine. Les gains du GC (`--equilibrage gc`, phases 243 et 244) sont plus forts à presque
tous les niveaux : mesuré, de +10 à +190 matériaux d'écart au niveau haut selon la classe. Avec eux, l'estimation
tomberait souvent à 0.

- ep : la table du jeu (`ext296_gains` = 0, `class_stats_add_level_gains`).
- gc : l'image porte les tables du GC. `tools/dc/sauve296.py` copie les gains d'origine (atp, mst, evp, dfp, ata ;
  9 classes × 200 niveaux × 5 = 9 000 octets) depuis le relink A (8C32A148) dans le dossier de travail
  (`sauve296/gains_dc.cpp`, jamais versionné), et le module les utilise. Test : la copie donne la même estimation que Depuis la phase 437 (doc 557), cette copie est un fichier du disque.
  la table chargée.

La limite elle-même (refus d'un matériau) est pour la phase 298. Ici : `ext296_limite(classe)` et les compteurs.

## 6. Option de construction

`--sauvegarde v25` (défaut) ou `--sauvegarde v2`. `v2` n'ajoute pas le module : `PSO______SYS`, 15 blocs, image
d'origine. L'option est lue par `tools/dc/image260.py`, donc par `zone249.py` ; elle est écrite dans
`DOSSIER_DE_TRAVAIL/sauvegarde.json`.

## 7. Tests

- `tests/invariants_sauvegarde.py` : FICHE et SAUVE paramétriques. Le nom et le nombre de blocs sont lus dans l'image
  (chaîne 8C325298, mot 8C17E568). Pour le format v25, l'image est comparée à l'original et le bloc est contrôlé
  (marque, version, taille, CRC). Les 18 règles passent sur l'original et sur l'image de la phase.
- `tests/test_sauve296.py` (16 tests, qemu-sh4 et banc) : manifeste, CRC et contrôles, limite, estimation (contre
  `char_file_set_level` du jeu), copie des gains, format, CONV-1 conversion, CONV-2 rien d'écrit (NEW GAME, nouveau
  présent, ancien absent, carte occupée, 19 blocs, 49 sans cartes de visite, autre console), CONV-3 relecture,
  CONV-4 entrée « CONTINUE » (conversion, VMU pleine → `TAdVmuSpace`), titre.
- `tests/jeu/sauve296.py` : essai Flycast (§8). `tests/jeu/vmu.py` : lecture d'une image VMU (liste, fichier, place).

## 8. Essai Flycast

Image commune gc (zone249, `track03` 10f87c44…), console d'essai (identité inventée), réseau coupé, écrans :152 et
:154. VMU de test : copie de la carte A1 de `base-essai` (un ancien `PSO______SYS`, HUmar niveau 200), sous
`../scratch/p296/flycast/`. Commande : `python3 tests/jeu/sauve296.py GDI VMU NOM --carte ext.map`.

- « CONTINUE », jusqu'en ville, puis une sauvegarde (tâche de fond, état 3, finie à 0). Carte après :
  `PSO______SYS` 15 blocs, identique à l'octet (sha1 133ca2c2…, avant et après) ; `PSO_V25__SYS` 20 blocs ;
  185 → 165 blocs libres. Bloc : marque, version, taille et CRC bons, drapeau « converti », commentaire VMS
  « PSOV2.5/MAIN ».
- Nouvelle partie sur la carte obtenue : même personnage en ville (nom, niveau, classe, stats) ; bloc relu identique ;
  l'ancien fichier toujours identique.
- Compteurs estimés : 0 pour ce personnage (stats égales à la base de son niveau : aucun matériau pris).
- VMU pleine (`--pleine` : A1 avec l'ancien fichier et A2, 19 blocs libres chacune) : écran « There are not enough
  memory blocks… », puis retour au titre. Rien d'écrit.

Image ep (`track03` 637ebcaf…, écran :155) : même essai de conversion et de rechargement, mêmes résultats.

Si une autre carte a la place, `TAdVmuSpace` passe de lui-même au choix de carte (code d'origine) ; la carte à l'ancien
fichier y apparaît sans fichier. Revenir au titre après avoir libéré de la place.

## 9. Limites connues

- Ancien fichier d'une autre console : « CONTINUE » visible (le titre voit l'ancien), mais rien n'est chargé ni écrit.
- Carte retirée pendant l'écriture : le nouveau fichier peut rester partiel ; l'ancien reste intact. Au lancement
  suivant, le nouveau est présent mais faux : le jeu le refuse comme un fichier abîmé.
- VMU pleine, l'utilisateur libère de la place depuis `TAdVmuSpace` : l'écran suivant ne convertit pas. Retour au
  titre et « CONTINUE » : la conversion a lieu.

## 10. Reste pour les phases 297 et 298 (Objets, docs 412 et 413)

- 297, banque : tableau de banque en mémoire de 200 places (aujourd'hui partie 2 +0x24C, 60 × 0x18) ; les bornes 60 ;
  les copies de 0x5A0 ; remplir `banque_n` et `banque[]` du bloc. Effacer aussi le bloc dans les chemins qui vident la
  fiche (`char_file_wipe_items_and_bank`, chemins `save_enabled == 0`).
- 298, matériaux : compter chaque matériau dans `ext296_ext()->materiaux`, refuser au-delà de `ext296_limite()`
  (message à choisir), faits newserv à vérifier (le serveur ne voit pas ces compteurs).
