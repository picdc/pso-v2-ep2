# 519 — SEALED J-SWORD se descelle (phase 419)

_2026-12-24. Spec : `specs/419-descellement/`. Étude d'avant : doc [410](410-sauvegarde-etude.md) §4.4. Code :
`ext/items176/descelle419.cpp`._

## 1. Pour le joueur

- Chaque monstre que tu tues avec SEALED J-SWORD équipée compte. À **23 000**, « Use » apparaît dans le menu de l'arme.
- « Use » la change en **TSUMIKIRI J-SWORD**. Les attributs restent. Le grind est perdu. La nouvelle arme n'est pas équipée.
- Le jeu n'affiche pas le compteur, comme au GC. En ligne, newserv le donne (`$killcount`).

## 2. La règle du GC

| Quoi | Où (GC) |
|---|---|
| Arme obtenue 003200, seuil 23 000 | 8012D640 |
| Une victime de plus pour le porteur, une de plus pour l'arme | 8012D698, à chaque image |
| Compteur dans les octets 10 et 11 de l'objet, bit 0x80 posé | 8010C828, 8010C844, 8010C890 |
| L'arme trouvée part à zéro, à la place du troisième attribut | 80105F0C, liste de l'ItemPMT (+0x54) : 003300 seule |
| Attributs copiés sur la nouvelle arme, rien d'autre | 80100AE0, 8011E7BC |

Une seule arme est concernée dans Ep1&2. LAME D'ARGENT, LIMITER et SWORDSMAN LORE n'existent que sur Blue Burst.

## 3. En Ver.2

- L'arme, la descellée et la classe `TItemWpnSealNodachi` (avec sa malédiction) sont d'origine. Seul le compteur manquait.
- Deux mots de sa vtable : place 53 (chaque image) et 54 (équipement).
- Compteur du joueur : `num_kills` (+0x1A0), le même qu'au GC. Comme au GC, il s'arrête à 999 victimes, jusqu'à ce que le jeu recrée
  le personnage (nouvelle partie) : au-delà, l'arme ne compte plus.
- « Use » : le même chemin que les combinaisons d'armes (phase 189), supprimer puis créer. Rien de neuf sur le réseau.
- Tirage du butin (8C219488) : la troisième place reste vide pour cette arme.

## 4. Ni la sauvegarde ni le réseau ne changent

Le compteur est dans les 12 octets de l'objet. Le sac, la banque, la carte mémoire et le serveur les gardent déjà. La réserve du
bloc d'extension n'est pas employée : le compteur suit l'arme, même échangée.

Lecteurs du troisième attribut vérifiés : prix, bonus d'ATA, page des attributs et couleur du nom ignorent le genre 0x80 et plus.
L'expert en armes modifie la valeur, mais le compteur ne commence qu'à l'équipement, donc après lui.

**Une épée trouvée avant cette phase :**
- deux attributs au plus : l'attribut de la troisième place glisse dans une place vide, le compteur part de zéro ;
- **trois attributs : elle les garde et ne compte pas.** Le GC n'a jamais cette arme. Compter effacerait un attribut.

## 5. newserv

- Il lit déjà ce compteur, quelle que soit la version : « SEALED J-SWORD +5 K:22998 ».
- Correctif local 312b02db (branche `phase419-unseal`, sur c3fd37e5) : l'épée tirée par le serveur pour un disque V2.5 a sa
  troisième place vide. Les autres disques ne changent pas. Rien n'est poussé.
- La copie du serveur ne suit pas chaque victime ; elle se met à jour à l'entrée dans une partie.

## 6. Vérifié

| Quoi | Comment | Résultat |
|---|---|---|
| Équipement, compte, plafond, butin, « Use » | qemu, `tests/test_descelle419.py` (5 tests) | conformes |
| 22 998 victimes, deux monstres tués | Flycast, image 25 | 23 000, « Use » proposé, TSUMIKIRI J-SWORD avec ses attributs |
| Épée avec un attribut à la troisième place | Flycast | attribut gardé, compteur 0, 1, 2 |
| La même chose en ligne | Flycast, newserv local | arme et compteur suivis par le serveur, aucune erreur |
| Une épée tirée par le serveur corrigé (newserv 312b02db) | Flycast, newserv local, trois attributs forcés, `tests/jeu/butin_descelle419.py` | troisième place vide, compteur parti de 0, aucune erreur de lecture |
| Quêtes de l'image | image 25 contre image 24 | 267 fichiers identiques |

## 7. Pas vérifié

- Console. Échange de l'arme entre deux joueurs.
- Un joueur sur un disque Ver.2 d'origine : son jeu montrerait l'arme sans troisième attribut.
