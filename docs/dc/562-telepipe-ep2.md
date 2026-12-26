# 562 — Le Telepipe en épisode 2 (phase 364)

_2026-12-26. **Extension : 288 octets, il reste 25 504 octets. 10 mots du jeu changés** (7 dans `ext/zone194/core.json`, 3 dans `ext/zone190/core.json`). Aucun fichier de disque, serveur inchangé._

## 1. Le défaut

En épisode 2, revenir de la ville par un Telepipe plantait le jeu (saut à 00204142). Aller en ville marchait.

| Image | Épisode, étage | Retenu | Retour |
|---|---|---:|---|
| phase 310 (premier jeu libre Ep2) | 2, étage 1 | 18 | planté |
| phase 349 | 2, étage 1 | 18 | planté |
| phase 363 | 2, étages 1, 5, 11 | 18 | planté, 3 fois sur 3 |
| phase 363 | 1, étage 2 | 2 | normal |

**Cause.** À l'ouverture, le jeu garde le numéro de **zone** (`get_current_map_area`, 8C032B10). Au retour, `TObjLuker_warp_to_owner_floor` (8C1924A0) le prend
pour un numéro d'**étage**. Sans carte de quête, les deux sont égaux. En épisode 2, tous nos étages de jeu sont en zone 18 (doc 310), et l'étage 18 n'existe pas.
Le défaut existe donc depuis la phase 310.

## 2. La correction

Trois fonctions lisaient la zone. Elles lisent maintenant l'étage courant (8C45C904), sur place : l'appel devient une lecture.

| Fonction | Mots | Rôle |
|---|---|---|
| `TTecLuker_ctor` 8C0B415C | 8C0B41A0, 8C0B41A4, 8C0B4314 | étage gardé par le Telepipe |
| `TTecLuker_open_telepipe` 8C0B4758 | 8C0B47CC, 8C0B4840 | étage gardé par le joueur, et envoyé |
| `area_restore_player_telepipes` 8C0B4D24 | 8C0B4D34, 8C0B4DA4 | Telepipe reposé quand on revient sur l'étage |

**Le nom de la destination.** Une fois l'étage juste, l'appareil de la ville affichait « CAVE 3 » pour l'étage 5 de l'épisode 2 : `TObjLuker_run_task` lit les
noms de l'épisode 1 (`luker_menu_text_ids`, 8C292C38). Trois constantes (8C19225C, 8C192260, 8C192264) mènent maintenant à `ext364_add_floor`, qui prend les
mêmes noms que le téléporteur principal (docs 314 et 315). En épisode 1, le nom reste celui du jeu.

## 3. Qui d'autre lit ce champ

| Lecteur | Constat |
|---|---|
| Paquet 6x68 | copie de l'état du joueur : l'étage est juste partout dès qu'il l'est à l'ouverture |
| Paquet 6x70 (état d'un joueur, à l'arrivée) | copie du même champ |
| newserv | garde l'état et le relaie tel quel ; il n'interprète pas l'étage. Rien à changer |
| Ryuker | même fonction, `TTecLuker_create` |
| Opcodes de quête qui créent un Telepipe | même constructeur : corrigés aussi |
| `player_take_telepipe_spawn_point` | demande seulement « zone 0, la ville ? » : juste |
| Sauvegarde | le Telepipe n'y est pas |

Une quête de l'épisode 1 qui place une zone à un autre numéro d'étage avait le même défaut dans le jeu d'origine. Elle est corrigée aussi (déduit, pas essayé).

## 4. Essais

Flycast, image finale. « Bon » : même étage chez les deux consoles, arrivée sur le Telepipe, aucune erreur au serveur.

| Essai | Résultat |
|---|---|
| Épisode 2, à deux en ligne, étages 1 à 11 : A ouvre, les deux vont en ville, B puis A reviennent | 11 sur 11 |
| Épisode 1, à deux en ligne, étages 2 et 5 | 2 sur 2 |
| Épisode 2, hors ligne, étages 1 à 11 (image d'avant le nom de la destination) | 11 sur 11 |
| Nom affiché en ville, étages 1 à 11, et 2 et 5 de l'épisode 1 | juste, vu sur photo |

Au dernier retour, celui de A, le Telepipe se ferme chez les deux. Banc : `tests/jeu/telepipe364.py`.

Tests hors jeu : `tests/test_telepipe364.py`, les vraies fonctions sous qemu, avec et sans la correction ; `test_nom_telepipe` dans `tests/test_zone190.py`.

## 5. Mémoire et charge graphique

Flycast, quatre personnages, équipe la plus lourde (doc [542](542-charge-memoire.md)). Le client change, donc le banc 343 est refait :

| Étage | Refus | Creux du tas | Plus grand bloc | TA au plus |
|---|---:|---:|---:|---:|
| Fonds marins, 11, carte 21 | 0 | 110 272 | 103 840 | 0,735 ; 0,806 pendant un trajet |
| Jungle Est, 7, carte 4 | 0 | 338 368 | 311 840 | 0,670 ; 0,634 pendant un trajet |

Trois cas de caméra (image d'avant le nom de la destination) restaient du doc [549](549-temple-libre-a-deux.md) §5. Jungle Est, 38 monstres, dont 13 à moins de 200 unités du joueur :

| Cas | Caméra loin du joueur | TA au plus |
|---|---|---:|
| Mort, puis retour à la vie sur place (Reverser) | jamais (57 unités au plus) | 0,601 ; 0,621 pendant un trajet du banc |
| Retour par Telepipe | pendant l'écran de chargement seulement, TA 0,018 | 0,746 |
| Retour par Telepipe, toutes les vagues sorties dès l'arrivée | idem | 0,746 |

Tout reste sous 0,9. Le dernier cas tient lieu d'arrivée dans une foule : hors ligne, avec trois PNJ, pas avec un second joueur humain.

## 6. Pas vérifié

- La technique Ryuker lancée par un personnage, et l'objet Telepipe pris dans le sac : l'essai appelle la fonction qu'ils utilisent.
- Une quête de l'épisode 2 avec Telepipe ; trois et quatre joueurs ; la console.
