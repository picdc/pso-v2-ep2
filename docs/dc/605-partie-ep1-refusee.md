# 605 — Partie de l'épisode 1 refusée quand B rejoint (phase 464)

_2026-12-27. Corrigé dans le jeu et dans newserv (branche locale, non poussée), décision de l'utilisateur transmise par la coordination._

## 1. Résultat

**Aucune des fusions newserv n'est en cause.** Le défaut existe aussi avec `312b02db9` (`feature/dc-v25`) et l'image actuelle. Il touche une partie d'épisode 1 sur dix,
au hasard ; q061 à deux (phase 378) avait tiré une autre valeur.

**Cause : une valeur a deux sens.** newserv envoie, pour chaque étage, un numéro de carte tiré au sort.

| | Case du salon (étage 15) |
|---|---|
| newserv, épisode 1 | décor du salon, tiré de 0 à 9 ; deuxième nombre toujours 0 |
| Notre jeu, depuis la phase 347 (`ext/zone190/zone190.cpp`, `shared()`) | 2 = « cette partie est d'épisode 2 » |

Quand le tirage donne 2, **la console joue l'épisode 2 dans une partie d'épisode 1**. Le serveur garde les cartes de l'épisode 1. À l'arrivée de B, A envoie l'état de
ses monstres d'épisode 2 ; le serveur en attend plus (0x6BA reçus), rejette, et coupe A.

**Seul aussi** : le joueur choisit l'épisode 1 en ligne et se retrouve en épisode 2, une fois sur dix, sans message d'erreur au départ.
Ce n'est pas propre à notre serveur : tout serveur qui tire ce décor au hasard peut envoyer 2.

## 2. Preuve

**Journaux existants** : parties d'épisode 1 où un joueur a rejoint. Case à 2 : 6 parties, 2 rejets (phase 370 `dub1`, phase 456 q141). Case différente de 2 : 0 rejet.
Des quatre parties à 2 acceptées, deux ont le numéro de disque 0x26, une est jouée sur le disque d'origine (phase 463) et une date d'avant la marque (phase 400).

**Valeur forcée** (`tests/jeu/marque464.py`, commande `$variations` de newserv), image de la phase 377, deux consoles :

| Serveur | Case | Épisode joué par A | B rejoint |
|---|---:|---:|---|
| `312b02db9` | 2 | **2** | non : 0x6BA, A coupé |
| `312b02db9` | 3 | 1 | oui, 0 écart |
| `819e295c1` (phase 456) | 2 | **2** | non : 0x6BA, A coupé |
| correctif | 2 | 1 | oui, 0 écart |
| correctif, partie d'épisode 2 | — | 2 | oui, 0 écart |

## 3. Correctifs

- **newserv (fait)** : branche `phase464-ep1-mark`, 6 lignes dans `create_game_generic`. Pour nos disques, une case du salon à 2 devient 0. Cet étage n'est jamais joué
  dans une partie. Les parties d'épisode 2 reçoivent leur marque ensuite, comme avant. Les autres disques ne changent pas.
- **Jeu (fait)** : `shared()` (`ext/zone190/zone190.cpp`) exige aussi que le deuxième nombre de la case soit 1. Notre serveur l'envoie déjà avec la marque, et newserv
  met toujours 0 en épisode 1. 20 octets de code, 32 dans l'image : il reste **24 896 octets** dans l'extension. Test : `test_marque_du_serveur`.

Les deux sont utiles : le premier répare les images déjà gravées sur notre serveur, le second devrait protéger aussi sur les autres serveurs.

## 4. Essais de l'image corrigée

| Essai, deux consoles | Serveur | Résultat |
|---|---|---|
| Épisode 1, case forcée à 2 | `312b02db9`, sans correctif | A joue l'épisode 1, B entre, 0 écart |
| Épisode 1, case forcée à 2 | corrigé (la case devient 0) | A joue l'épisode 1, B entre, 0 écart |
| Épisode 2 libre | corrigé | épisode 2 chez les deux, 0 écart |
| q220 (épisode 1) | corrigé | réussie, récompense reçue |
| q431 (épisode 2, servie) | corrigé | réussie, étages 5, 6 et 7, récompense reçue |
| q141 (épisode 1) | corrigé | B entre, étage 3, fin du chrono et rapport du Principal chez les deux ; guichet muet ensuite |

q141 : chasse aux capsules de 15 minutes, sans mésètas. `quete453.py` la note « ratée », car il attend une récompense. Rejouée avec l'échéance du chrono (r49)
avancée. Après le rapport, le guichet ne répond pas, alors que le script y prévoit un texte puis la sortie : **cause non cherchée**.

Hors ligne, image de la 462 et image corrigée : épisode 2 puis 1, étages 1, 3, 5, 10 et 11. Même épisode partout, et mêmes nombres de fiches et d'objets quand la
carte tirée est la même.

## 5. Limites

- Autres serveurs : pas essayés. Leur deuxième nombre pour le salon n'est pas vérifié.
- Batailles et défis : pas essayés. Vraie console : pas essayée.
