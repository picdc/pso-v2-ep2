# 640 — newserv : `$create … ep2` (phase 494)

`$create <nom> [mdp] [difficulté] [ep2]` crée une partie de l'épisode 2, sans passer par le comptoir. Branche newserv locale `phase494-create-ep2`,
depuis `release` (7fa24f2c1) ; à fusionner par la coordination.

- `ep2` est reconnu à toute place après le nom, en majuscules ou non. Il ne peut donc plus servir de mot de passe.
- La préparation du comptoir (drapeau V25_EP2, variations, cartes, butin par le client) est maintenant dans `prepare_v25_ep2_game`. Le comptoir et la
  commande l'appellent.
- Comme au comptoir, une partie Ep2 n'accepte pas la V1.
- Sans disque V2.5 : « Episode 2 games need the V2.5 disc ». `$create` ne fait que des parties normales : pas de refus de mode à prévoir.
- Le texte d'usage est à jour. Le README ne décrit pas `$create`.

Essais, Flycast strict, i7, une console, commande envoyée par la console de newserv (`cc`), pas tapée au clavier :

| Essai | Résultat |
|---|---|
| `$create x ultimate ep2` et `$create x ep2 ultimate` | Ultimate, Labo, étages 1 et 5 de l'épisode 2, 0 faute |
| console qui annonce 0x26 (numéro d'origine) | refus, le joueur reste au salon ; puis `$create x hard` : partie de l'épisode 1 |

Tests newserv : statiques, tables, cartes, fonctions client : verts (`bindiff` absent ici, remplacé par `cmp`).
