# 14 — newserv et le contenu ajouté au jeu

_2026-12-20. Question de l'utilisateur : que faudrait-il faire pour que newserv accepte une Ver.2 avec du contenu
d'Ep1&2 ? Étude faite en lisant le code de newserv (branche `feature/solo-play-enhancements`). **Rien n'a été essayé en
ligne avec du contenu importé.**_

La connexion passe : newserv ne vérifie pas le contenu du disque. C'est en partie que ça peut couper, car il
**déconnecte le joueur** dès qu'un message provoque une erreur chez lui.

## 1. Ce qu'il faut adapter

| Sujet | Ce que fait newserv | À faire |
|---|---|---|
| Quêtes | il les envoie et les analyse | installer les `.bin` et `.dat` en version DC V2 dans `system/quests/` |
| Zones | une quête V2 est refusée au-delà de la zone 0x12 | rien pour la zone 0x12 ; au-delà, relever la limite (`Quest.cc`) |
| Monstres | il tient sa propre liste et la consulte à chaque coup | même nombre et même ordre que dans le jeu (48 entités pour Barba Ray, par exemple) |
| Butin | en mode `CLIENT` (par défaut en V2), la console le tire | garder ce mode ; dans les modes serveur, la zone 0x12 est le Labo, « sans butin » (`ItemCreator.cc`), avec un risque de déconnexion |
| Objets | il calcule leur prix à l'achat ; un objet inconnu provoque une erreur | les ajouter à `item-parameter-table-dc-v2.json` et `names-v2.json` |
| Boss | il relaie déjà les messages de Gal Gryphon et de Barba Ray | rien côté serveur ; au moment de l'étude, notre jeu ne les envoie pas : chaque console joue son propre boss |

## 2. Mélange des disques

Un joueur sans les nouvelles données risque de planter dans une zone importée, ou de mal gérer un objet inconnu.
Fait depuis (phase 181, [dc/303-version.md](dc/303-version.md)) : le disque annonce la version 0x2A, les équipes sont
séparées, et une quête peut être réservée à la V2.5 (`ClientCustomizationOnly`). Reste ouvert : deux images V2.5 au
contenu différent se voient encore (pas de numéro de révision).

Sans cette branche de newserv : un serveur à part, où tout le monde a la même image. `CompatibilityGroups` peut écarter
la V1 et la version PC (DC V2 à `0x0020`, DC V1 et PC V2 à `0x0090`), mais pas une Ver.2 Dreamcast d'origine.

## 3. Ordre d'essai conseillé

1. Seul : une quête en zone 0x12, monstres simples, butin `CLIENT`.
2. À deux avec la même image : vagues, dégâts, morts, butin, arrivée en cours de partie.
3. Les objets : achat, dépôt, échange, banque.
4. Les boss, une fois leur synchronisation écrite dans le jeu : le plus gros travail, côté Dreamcast.

Garder une copie de la sauvegarde : un objet importé peut poser problème sur un disque d'origine.
