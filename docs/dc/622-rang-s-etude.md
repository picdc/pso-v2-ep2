# 622 — Armes de rang S : ce qui manque (phase 474, étude)

_2026-12-29. Suite des docs [394](394-armes-rang-s-etude.md) à [399](399-armes-rang-s-speciaux.md). Aucun code changé.
Image i449c (master 238670a sans le voile F8F3, étranger au sujet), Flycast et Dolphin isolés, newserv local. Rien n'a été vu sur console._

## 1. Réponse

- **Les armes marchent, mais le joueur n'a presque aucun moyen d'obtenir les cinq nouvelles.** Au GC, elles viennent seulement du mode Défi
  de l'épisode 2, qui n'est pas porté.
- Aucune quête n'en donne : F862 n'est employé nulle part, F867 seulement dans les quêtes de Défi.
- Le serveur les accepte : création, dépôt, reprise, sauvegarde et retour sans déconnexion. Seul défaut : il n'affiche pas leur nom.
- **Un défaut trouvé : le KNUCKLE est un pistolet au DC.** Au GC, on frappe à mains nues.
- Recommandation : ajouter les cinq armes au menu de prix du Défi de l'épisode 1 (environ 150 octets), et corriger le KNUCKLE.

## 2. Bilan

| Point | État | Preuve |
|---|---|---|
| Codes 0x89 à 0x8D, fiches, noms en cinq langues, 12 étoiles | porté, vu | docs 395, 397, 432 |
| Nom gravé (8 lettres) | porté, vu ; gardé après sauvegarde | docs 395, 432, § 5 |
| 16 spéciaux (k = 1 à 16) | portés ; k = 1 à 4 et 6 mesurés, 5 vu sans regain ; **7 à 16 pas vus en combat** | docs 399, 432 |
| k = 0 | garde l'effet au hasard du Ver.2, voulu | doc 399 |
| Stats ep et gc | vues dans le menu Equip au niveau 200, dans les deux réglages | doc 432 |
| Difficulté Ultimate | k = 1 à 4 mesurés en Forêt 1 Ultimate ; pas d'autre règle propre au rang S connue | doc 432 |
| SWORDS, AXE en main | mêmes modèles qu'au GC, dont la lame jaune | § 3 |
| LAUNCHER, CARDS en main | mêmes modèles ; gestes du DC (fusil, disque) | § 3, doc 530 |
| KNUCKLE en main | **faux** | § 3 |
| « Modify ES Weapon » (Gallon's Shop, q204) | marche ; bornes traduites pour 0x89 à 0x8D ; essayé sur deux armes | doc 517 |

## 3. Comparaison avec le GC

Même classe, même arme, Forêt 1, une attaque filmée. Photos : `photos/474-rang-s/` (DC au-dessus, GC dessous).

| Arme | DC | GC | Écart |
|---|---|---|---|
| SWORDS | deux lames jaunes, gestes de la dague double | deux lames jaunes, gestes propres | geste : genre 15 du GC, absent au DC |
| LAUNCHER | porté bas, tiré comme un fusil | porté à l'épaule, boule verte | geste : genre 17 du GC, absent au DC. Projectile du DC pas vu ici ; celui du doc 530 |
| CARDS | carte en main (vol à plat : doc 530) | carte en main, vol à plat | geste du genre 18, absent au DC |
| **KNUCKLE** | **pistolet cyan, tir à distance**, attaque normale et forte | mains nues, coups de poing | **arme fausse** |
| AXE | hache, même modèle | hache, même modèle | aucun vu |

Les gestes des genres 15, 17 et 18 sont le choix fait depuis la phase 176 pour toutes les armes de ces genres. Ce n'est pas propre au rang S.

**KNUCKLE.** La phase 275 a copié le groupe 0x84 (genre 8), pris pour une arme à mains nues. Il se comporte comme un pistolet. La phase 277 a gardé le modèle
du genre, faute de modèle au GC. L'essai 286 avait vu un « modèle cyan » et un « geste de frappe » : il n'avait pas de référence du GC.
Correction : genre 0 (poings), sans modèle. Pas chiffré au juste : le DC n'a pas de fabrique pour le genre 0
(`weapon_create_funcs[0]` est nul), il faut donc une petite classe.

## 4. Sources au GC

### 4.1 Mode Défi

| Fait | GC | DC |
|---|---|---|
| Fin de la dernière étape | rang B, A ou S selon le temps total | pareil |
| Temps pour le rang S | épisode 1 : 7 h ; épisode 2 : 5 h | épisode 1 : 7 h |
| Prix de rang S | choix du type (F866), nom (F865), confirmation (F86C), don (F867) | pareil |
| Types offerts, épisode 1 | 14 : 0x70 à 0x7D (liste 804C88B0) | **les 25** : 0x70 à 0x88 (textes 8C291B88) |
| Types offerts, épisode 2 | 16 : 0x7E à 0x88, puis 0xA5 à 0xA9 (liste 804C8928) | — |
| Menu | 801F5374, liste choisie par l'épisode | 8C17464C, boucle bornée à 26 |
| Don | 801EC958 : spécial 0, un seul par rang | 8C170FB8 : pareil |

- L'épisode 1 donne donc déjà les 25 types d'origine au DC. Les fichiers `-dc` de ses 9 étapes sont ceux du Ver.2.
- Le mode Défi de l'épisode 2 manque au jeu et au serveur : 5 étapes en équipe et 5 en solo, 30 opcodes à apprendre au traducteur (doc 590).
- **F867 hors du mode Défi ne sert à rien.** Essayé en partie normale : il rend 1 et l'arme entre dans la fiche, mais elle n'y est plus après « Quit Game ».
  Cause probable : le jeu réécrit la fiche depuis le sac, où l'arme n'est pas.

### 4.2 F862

- GC 801ECB7C : prend le **groupe**. DC 8C170E00 : prend un **numéro**, 1 à 25 pour 0x70 à 0x88, 26 à 30 pour 0x89 à 0x8D, 0 pour un type au hasard.
- Le nom est écrit dans le script. Le joueur ne peut pas le choisir. Le spécial est 0.
- Essayé en ligne avec 26 à 30 : les cinq armes arrivent dans le sac, avec leur nom.

### 4.3 Serveur

Les tables de butin du GC ne contiennent aucun rang S. newserv peut en créer un par `$item`, si la triche est permise. Son échange de spécial (6xD8) est réservé à
Blue Burst ; au GC, ce service est dans le script de Gallon's Shop.

## 5. newserv et la V2.5

Serveur local de la phase 451, avec les tables V2.5. Un joueur, partie de l'épisode 1.

| Essai | Résultat |
|---|---|
| Cinq armes par F862, cinq avec un spécial (6x2B) | acceptées |
| Deux posées au sol (6x2A), puis ramassées | suivies par le serveur |
| AXE à spécial 13 créée par `$item`, ramassée | reçue, avec son nom |
| Quitter, revenir, nouvelle partie | octets de groupe, spécial et nom identiques au client et au serveur |
| `$savechar`, fiche vidée, `$loadchar` | les cinq armes reviennent |
| Grinder | bon avec la table V2.5 (doc 387) |
| Erreurs, déconnexions pour triche | aucune |

- L'échange entre joueurs passe par le sol au Ver.2. L'essai à deux consoles n'est pas fait ; le serveur transmet les mêmes octets.
- **Nom.** Le test de rang S du serveur couvre 0x70 à 0x88 et 0xA5 à 0xA9, pas 0x89 à 0x8D. Le journal et `$itemnotifs` montrent « !ID:008A0600 » au lieu du nom.
  L'arme n'est pas touchée. Les fonctions qui modifient une arme selon ce test (victimes, attributs, 6xD8) sont réservées à Blue Burst.
  `$killcount` afficherait un nombre sans sens pour ces armes (lu, pas essayé).
- Un Ver.2 d'origine voit « ???? » (doc 395). La V2.5 et l'origine sont séparées.

## 6. Quêtes

- 653 scripts de newserv (toutes versions, en anglais) désassemblés. **F862 : aucun.** F867 et les autres opcodes de prix : seulement les quêtes de Défi.
- 81 scripts servis relus : ni F862, ni F867. Le traducteur n'en produit pas.
- Une seule quête crée une arme de rang S par un autre opcode : q999 « The Construct » (`item_create2`, groupe A9). C'est une quête de triche, non servie.

## 7. Options

Marge de l'extension : 19 872 octets. Aucune option ne touche au budget d'affichage. « Estimé » : à mesurer en la faisant.

| | Option | Ce que le joueur obtient | Coût client | Serveur | Risque |
|---|---|---|---|---|---|
| **1** | **Cinq types de plus au menu du Défi de l'épisode 1** | les 30 types, nom choisi | environ 150 octets (estimé) : table de textes déplacée (31 × 4), trois adresses et une borne | rien | faible ; écart au GC : l'épisode 1 offre aussi ceux de l'épisode 2 |
| **2** | **KNUCKLE à mains nues** | une arme conforme | quelques centaines d'octets (estimé) | table ItemPMT neuve | moyen : genre sans fabrique au DC |
| 3 | Nom des cinq armes au serveur | journal et notifications lisibles | 0 | une borne, pour la V2.5 seulement | faible |
| 4 | Quête servie qui donne une arme contre des Photon Drops | sans le Défi ; nom fixe | 0 | un script | faible ; **contenu inventé**, absent du GC |
| 4 bis | La même, avec le nom choisi | nom choisi | environ 150 octets (estimé) : un opcode, F8F4 | un script | faible ; contenu inventé |
| 5 | Mode Défi de l'épisode 2 | tout, comme au GC | non chiffré | gabarits, catégories, dix quêtes | élevé : grand chantier, demande son étude |

L'option 1 ne demande pas de code neuf : `srank_weapon_build` accepte déjà 26 à 30, et les textes sont lus par le numéro de fiche (0x338 à 0x33C).

## 8. Recommandation

1. Options **1, 2 et 3** ensemble, dans une seule phase et une seule image.
2. Pas d'option 4 : elle ajoute une source qui n'existe pas au GC.
3. L'option 5 seulement si l'utilisateur veut le mode Défi de l'épisode 2 pour lui-même.

## 9. Décisions de l'utilisateur (2026-12-29, transmises par la coordination)

1. **Oui** : les cinq armes au menu de prix du Défi de l'épisode 1 (option 1), bien que le GC les réserve à l'épisode 2.
2. **Oui** : KNUCKLE à mains nues, comme au GC (option 2).
3. **Oui** : nom des cinq armes dans newserv, pour la V2.5 seulement (option 3).
4. **Pas maintenant** : mode Défi de l'épisode 2 (option 5). Pas d'option 4.

Suite : phase 476, les options 1, 2 et 3 dans une seule image. **Fait** : [doc 623](623-rang-s-menu-knuckle.md).
Correction : le menu d'origine n'offrait pas 25 types mais 24. Le dernier (0x88, J-CUTTER) était perdu, faute de place (doc 623 § 2).

## 10. Pas vérifié

- Une partie de Défi de l'épisode 1 jouée jusqu'au prix, avec la V2.5. Seuls le code et le don ont été vus.
- Le menu F866 à l'écran. Les spéciaux 7 à 16 en combat. L'échange entre deux consoles. La console réelle.
- Le projectile du LAUNCHER de rang S dans ces films ; le doc 530 l'a livré.

Brouillon : `../scratch/p474/` (`scan.py`, `dc.py`, `gc.py`, `enligne474.py`, `net2.py`, `net3.py`).
