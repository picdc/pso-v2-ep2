# 537 — Échanger des objets à deux, en ligne (phase 427)

Deux Flycast, serveur local isolé, image de la phase 422. **Aucun code de jeu changé.** Essai : `tests/jeu/echange427.py`.

## 1. Réponse

- **Bon** : pile de Photon Drops, Heart Key, BLUE BARRIER, DARK FLOW. L'autre joueur voit l'objet au sol avec son nom et sa quantité,
  le ramasse et le garde. Le serveur suit. Rien n'est doublé ni perdu.
- **Défaut** : SEALED J-SWORD change de main avec un **compteur en retard**. Les victimes faites dans la partie en cours sont perdues.
  **Corrigé en phase 429** (doc [539](539-pose-epee.md)).

En Ver.2, pas de fenêtre d'échange : on pose au sol, l'autre ramasse. Une partie d'épisode 2 reste fermée au deuxième joueur
(`V25_EP2_SOLO`) : c'est voulu, car les monstres de l'épisode 2 ne sont pas synchronisés (doc 22 §4, chemin A). L'essai est donc en
épisode 1, Forêt.

## 2. Relevé

| Objet de A | Au sol, vu par A et par B | Sac de B ensuite | Serveur |
|---|---|---|---|
| 40 Photon Drops sur 99 | « ×40 » des deux côtés | 10 → 50 ; A garde 59 | d'accord |
| Heart Key | nom des deux côtés | reçue | d'accord |
| BLUE BARRIER | 7 étoiles des deux côtés | reçu | d'accord |
| DARK FLOW | nom des deux côtés | reçue | d'accord |
| les 59 Photon Drops qui restent | des deux côtés | refusés : 50 + 59 passe 99 ; A les reprend | d'accord |
| SEALED J-SWORD, 104 victimes chez A | **104 chez A, 100 chez B** | **100** | **100** |

Le journal du serveur écrit « !ID:03100000 » pour ces objets : il n'a pas leur nom pour ce disque. Il les suit quand même.

## 3. Pourquoi le compteur prend du retard

- Chaque console a sa copie des armes de tous les joueurs. La copie est faite quand on se rejoint.
- Une victime n'est comptée que sur la console du tueur (`entity_set_last_attacker`, 8C04AE78 : joueur local seulement). La copie
  de l'autre console reste à l'ancien nombre, même au même étage.
- La pose (6x2A) n'envoie que le numéro de l'objet, pas son contenu. L'autre console pose sa propre copie, donc l'ancienne.
- **Au GC, même règle en ligne** (800F6B30) : seul le joueur local compte. Mais le GC a une fenêtre d'échange qui envoie l'objet
  entier. La perte n'y arrive qu'en posant l'arme au sol.
- Quitter la partie puis en rejoindre une autre remet les copies à jour : les échanger au début d'une partie ne perd rien.

L'essai retire l'arme avant de la poser. Ce n'est pas nécessaire : « Drop » marche aussi sur l'épée équipée (vu en phase 429).

## 4. Options

| Option | Effet | Coût |
|---|---|---|
| **1. Recréer l'arme juste avant de la poser** (conseillée) | tout le monde reçoit le bon compteur, serveur compris, même un disque sans ce correctif | une petite fonction dans l'extension (taille à mesurer ; marge : 4 672 octets) |
| 2. Ne rien changer | comme une pose au sol au GC ; à écrire dans le guide : changer de partie avant de donner l'arme | rien |
| 3. Corriger côté serveur | le serveur ne voit pas toutes les victimes, et chaque console garde sa copie | ne suffit pas |

L'option 1 emploie les deux messages de « Use » (doc [519](519-descellement.md)) : supprimer (6x29), puis créer (6x2B) avec les
12 octets à jour, et seulement ensuite poser. **Essayée par l'outil** (`--recreer`), avec un compteur avancé sans combat :
105 chez A, 105 au sol des deux côtés, 105 dans le sac de B, « K:105 » au serveur, aucune erreur. L'arme prend un nouveau numéro.

**Choisie par l'utilisateur**, faite en phase 429 par un chemin plus court (doc 539).

## 5. Pas vérifié

- Console. Trois ou quatre joueurs. Un joueur sur un disque Ver.2 d'origine.
- La pose par le menu : l'essai appelle la fonction du jeu que le menu emploie. Le menu lui-même est vu en phase 415.
- La banque et la mort du porteur.
