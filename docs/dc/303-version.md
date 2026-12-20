# 303 — Un numéro de version pour notre disque, la « V2.5 » (phase 181)

_2026-12-20. Outil : `tools/dc/version181.py`. Tests : `tests/test_code_version.py`, `tests/jeu/version.py`.
Serveur : branche locale `feature/dc-v25` du fork newserv, arbre `pso/scratch/p181/newserv`. Essai console à faire._

## 1. Principe

À la connexion, le jeu annonce une sous-version. La Ver.2 US annonce 0x26. Notre disque annonce **0x2A**, qu'aucun vrai
jeu n'utilise (0x20 à 0x29 et 0x30 à 0x43 sont pris). newserv le traite comme une Ver.2 Dreamcast et lui met sa marque
« client personnalisé », qui existait déjà pour un jeu GameCube modifié. Cette marque suffit : les équipes des uns sont
cachées aux autres, et on ne peut pas les rejoindre.

## 2. Côté jeu

Une instruction change : `mov #0x26,r6` en 8C01534A, dans `TLobby_ctor`. Elle donne le numéro à `TProtocol_ctor`, qui le
garde en +0xA74 ; tous les messages de connexion le lisent là. `TProtocol_ctor` n'est cité nulle part ailleurs.

    python3 -I tools/dc/version181.py build --cdi $CDI --gdi GDI_DIR --with-156 --with-157

## 3. Côté serveur

Pour reconnaître le disque, deux fichiers et 4 lignes : `src/ReceiveCommands.cc` (0x2A est une DC V2) et `src/Client.cc` (la marque). Les patchs, quêtes
et tables de la DC V2 servent tels quels. La branche part de `feature/solo-play-enhancements`. Elle demande phosg et
resource_dasm de novembre 2026 ; `pso/scratch/p181/compiler.sh` les compile.

## 4. Essais (Flycast isolé, trois consoles)

| Serveur | Crée l'équipe | Rejoint | Ne voit pas l'équipe |
|---|---|---|---|
| avec la branche | V2.5 | V2.5 | numéro d'origine |
| avec la branche | numéro d'origine | numéro d'origine | V2.5 |
| sans la branche | — | — | V2.5 déconnectée : « The line was disconnected » |

Le disque « numéro d'origine » de l'essai est notre image de la phase 180, qui annonce 0x26 comme le vrai disque.

Tests de newserv : 17 sur 19 passent. `game-tables` demande l'outil `bindiff`, absent ici. `log-replays` échoue sur 15
rejeux sur 16, aux mêmes lignes avec et sans notre modification. Il ne dit donc rien sur elle.

## 5. Limites

- **Un serveur qui ne connaît pas 0x2A peut refuser le disque.** Garder une image sans ce patch pour les autres serveurs.
- Par le proxy de newserv, 0x2A est transmis tel quel au serveur distant (lu dans le code, non essayé).
- Tous nos disques portent le même numéro : deux images au contenu différent peuvent encore se rejoindre.
- La marque ne protège que si l'option de débogage de newserv n'est pas active pour le joueur.

## 6. Quêtes réservées à la V2.5

Dans le fichier `.json` de la quête (à côté du `.bin` et du `.dat`, par exemple `q901.json`) :

    {"ClientCustomizationOnly": true}

Seule la V2.5 peut alors voir la quête, la lancer, rejoindre une partie qui la joue ou la télécharger. Ce n'est pas une
condition `AvailableIf` : celle-là ne vaut ni pour les téléchargements, ni pour `$quest`, ni pour les comptes
`DISABLE_QUEST_REQUIREMENTS`. Ici, un disque d'origine planterait : la règle ne se contourne pas.

`tests/jeu/quetes_v25.py` (environ 2 min) : une quête témoin en partie, une à télécharger, les deux disques en parallèle.

| Demande | V2.5 | Numéro d'origine |
|---|---|---|
| liste en partie | visible | cachée |
| liste en partie, compte sans conditions | visible | cachée |
| liste à télécharger | visible | cachée |
| téléchargement demandé de force | envoyé | refusé |
| lancement demandé de force | (non essayé) | refusé |
| `$quest 901` | lancée | refusée |

Les autres quêtes restent visibles des deux côtés. Les demandes partent de la console de newserv (`ss`), à la place du
jeu : l'essai porte sur le serveur, pas sur les menus du jeu. Rejoindre une partie en cours de quête n'est pas essayé à
part : les équipes sont déjà séparées (§4).
