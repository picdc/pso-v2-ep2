# 260b. Tests de l'exécutable et des patchs (phase 158, lot B)

Lancer : `python3 tests/run.py code`. 85 tests, environ 16 s. Rien n'a tourné dans le jeu : les vraies fonctions
sont exécutées une à une sous `qemu-sh4`, avec des talons pour l'affichage, le son et la mémoire.

## 1. Ce qui est vérifié

| Fichier | Tests | Contenu |
|---|---|---|
| `test_code_machine.py` | 3 | banc qemu-sh4 (chargement aux adresses 8C, talons, journal) et sa contre-épreuve |
| `test_code_image.py` | 14 | image d'origine : pointeurs, vtables, tables de saut, sous-commandes, opcodes, commandes réseau, zone libre |
| `test_code_patchs.py` | 22 | octets changés, mots d'origine, recouvrements, combinaisons, `.s` régénéré, GDI des phases 155 à 157 |
| `test_code_progression.py` | 16 | drapeaux gagnés en ligne, relus par le téléporteur, les quêtes et les difficultés hors ligne |
| `test_code_connexion.py` | 16 | écrans validés d'office, comparés image par image à la vraie saisie du joueur ; repli |
| `test_code_selftests.py` | 8 | essais livrés avec les patchs, avec la liste exacte des cas |
| `test_code_demo142.py` | 6 | talon de chargement aux vraies adresses ; expérience ×10 ; menu titre |

Essais au hasard, à graine fixe : 500 pas de progression, 400 réglages de FAI, 300 gains d'expérience.

## 2. Combinaisons

- 155 + patch newserv : refusé (code 3), rien d'écrit.
- 156 + newserv : accepté, image inchangée. 157 + newserv : même image que 156 + 157 construits ensemble.
- demo142 + newserv : accepté, seuls les octets de la phase 156 s'ajoutent.
- Une extension sur un exécutable déjà patché : refusée par `extension.py`.

## 3. Défaut (corrigé) et limite trouvés

_Corrigé dans cette phase : 0x28 est recopié, le test s'appelle `test_mines_atteintes` et n'est plus marqué.
Le texte qui suit décrit l'état trouvé._

**Défaut (155, 156, newserv) : le drapeau 0x28, « Mines atteintes », n'est pas recopié.** `area_machine1_init`
(8C1887FC) le pose. Forêt 0x14, Grottes 0x1E et Ruines 0x30 sont recopiés. Le script du Principal hors ligne
(`map_city_off`) lit le drapeau 40 et choisit avec lui son texte (étiquette 11). Aucune zone, quête ou difficulté
n'en dépend dans les lecteurs testés. Le tableau de `257` §1.2 l'oublie aussi. Le test `test_defaut_mines_atteintes`
est marqué « échec attendu » : une fois le patch corrigé, la suite signalera un succès inattendu et il faudra ôter
la marque. La suite reste donc verte malgré ce défaut.

**Limite (talon de la phase 142) :** la somme couvre les branchements et la charge, pas tout l'en-tête. Une taille
de bss fausse est acceptée (testé). Sans effet sur un disque correct.

## 4. Exceptions nommées

- `vtables.csv`, ligne 8C58DB20 : en `.bss`, hors de l'image.
- Opcode 0x7D : son traitement est `npc_spawn_all`, fonction générale du jeu.
- 0x41 (histoire de la ville remise à zéro) : posé hors ligne seulement, donc pas recopié. Les Ruines restent ouvertes.

## 5. Contre-épreuves

Chaque famille modifie une copie en mémoire et vérifie que le contrôle échoue : pointeur, vtable, tables, zone
libre ; code, mot branché, octet ailleurs, mot de connexion, écran manquant ; chargeur et charge du `.s` ; drapeau
de De Rol Le ; ligne et état du choix du FAI ; cinq lignes de `progress155.cpp` ; patch non branché ; paquet abîmé.

## 6. Ce qui n'est pas couvert

- Le jeu complet : affichage, enchaînement réel des images, son, modem, vrai serveur.
- L'écriture de la sauvegarde sur la VMU.
- Le matériel : caches, GD-ROM. Le banc relit seulement la valeur écrite dans CCR.
- Le client qui reçoit et lance le patch newserv ; seul le chargeur est exécuté.
- Les autres versions du jeu que 2OEF.
- `test_portee_6x75` ne contrôle que la clé de table de la sous-commande.

Sans `qemu-sh4` ni outils SH-4, les tests concernés sont sautés (70 sur 85), jamais réussis.
