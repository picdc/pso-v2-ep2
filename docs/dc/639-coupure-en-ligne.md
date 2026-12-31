# 639 — Partie en ligne coupée : ne plus perdre d'objets (phase 493)

_2026-12-31. Spec : `specs/493-coupure-en-ligne/`. Code : `ext/sauve296/ext.json`, `ext/banque297/core.json`. Banc : `tests/jeu/coupure493.py`.
Tests : `tests/test_sauve296.py`, `tests/test_banque297.py`, règles SAUVE. Brouillon : `../scratch/p493/`._

## En bref

- **Oui, une console éteinte en pleine partie en ligne perdait des objets** : tout ce qui n'était pas porté, et les mésètas portés.
- Le patch « No item loss » de newserv s'applique bien à V2.5, mais **il ne suffit pas** : les mésètas restent perdus.
- Corrigé **sur le disque**. Rien à régler sur le serveur, et recevoir le patch en plus ne gêne pas.
- Pas encore essayé sur la vraie console.

## 1. Pourquoi

En ligne, le jeu d'origine sauve une fiche incomplète. La sortie normale réécrit tout. C'est une protection contre la copie d'objets.

| Endroit | Ce que fait l'original |
|---|---|
| `player_save_to_char_data` 8C027FF0 | ne met dans la fiche que les objets portés |
| quatre fonctions de sauvegarde | mettent les mésètas portés (+0x36C) à 0 dans le fichier |
| cinq fonctions de sauvegarde | posent la marque « partie en cours » (bit 1 de la partie 2) |
| `TItemDropFromPlayer_ctor` 8C16BD4C | sauve quand on pose un objet |

La marque ne fait vider la fiche à la lecture que si `char_file_save_enabled` (8C4EC61C) vaut 0. Seule écriture connue : 1, au démarrage.

## 2. Le patch du serveur sur V2.5

`ItemLossPrevention` a une version pour notre exécutable (2OEF). Il change 11 endroits, tous d'origine dans i7.
- newserv l'envoie, le jeu répond, les 11 endroits sont changés : relevé en mémoire.
- Mais les phases 296 et 297 remplacent les cinq fonctions de sauvegarde par nos copies. **Neuf retouches tombent dans du code qui ne tourne
  plus.** Seules agissent celles de 8C0280AA (le sac) et de 8C16BDFE (l'objet posé).

## 3. Essais en jeu

Flycast strict, serveur « release ». Sac : un sabre porté, trois armes, trois Monomates, 5 000 mésètas. Coupure en Forêt 1, puis reconnexion avec
la même carte mémoire. **17 essais, 0 faute** : 6 sur i7, 5 sur l'image d'essai, 6 sur i8.

| Coupure | i7 | i7 + patch du serveur | Corrigée | Corrigée + patch du serveur |
|---|---|---|---|---|
| console éteinte net | 4 lignes du sac sur 5 et 5 000 mésètas perdus | 5 000 mésètas perdus | rien de perdu | rien de perdu |
| serveur coupé, retour au titre | rien de perdu | rien de perdu | rien de perdu | rien de perdu |
| un Monomate posé, puis console éteinte | comme la première ligne | il revient dans le sac ; mésètas perdus | il revient dans le sac | il revient dans le sac (sur i8) |

Image corrigée d'essai : `scratch/p485/i7-493` (track03 `19ffd968…`), 0 matériau mal aligné sur 75 854. Elle n'a pas la phase 495.

**Image commune i8** (`scratch/p492/i8-final`, track03 `d49a8c03…`, phases 492, 493, 495 et 497) : les trois coupures, avec et sans le patch du
serveur, donnent les résultats des colonnes « Corrigée ». Le banc appuie lui-même sur A pendant la connexion : il ne juge pas la connexion
rapide (voir doc 643). Avec `--poser`, il affiche « PERTE » quand l'objet revient, parce que la pile passe de 2 à 3 : rien n'est perdu.

## 4. Correction

- Trois mots posés dans le code d'origine (8C0280A8, 8C0280AC, 8C16BDFC). Les octets sont ceux que le serveur écrit aux deux mêmes endroits :
  l'ordre n'a pas d'importance.
- Dans nos copies des fonctions de sauvegarde : mésètas gardés, marque effacée.
- Si `char_file_save_enabled` vaut 0, le fichier reste celui d'origine (sac et mésètas vides, marque posée).
- Avec `--sauvegarde v2`, rien ne change : la correction est dans les modules de `v25`, le défaut.

**Pourquoi le disque plutôt que les réglages du serveur** : le patch du serveur ne corrige que la moitié du défaut, et ne servirait qu'avec
un serveur réglé pour l'envoyer.

Contrôle : sous le banc SH-4, nos copies donnent la même fiche que l'original portant les 11 retouches, dans tous les cas des règles SAUVE
(carte lente ou retirée, anciennes clés, version 1, erreur de salon).

## 5. À savoir

- **On retrouve la dernière sauvegarde, pas l'instant de la coupure.** Un objet ramassé après elle n'est pas gardé. Le jeu
  sauve en ligne à l'entrée au salon et à la fermeture des boutiques et de la banque ; d'après le code, aussi au changement d'étage (non mesuré).
- **La copie d'objets devient possible** : poser un objet, le laisser prendre par un autre, puis éteindre la console. L'objet posé revient dans
  le sac (vu avec un Monomate). Le patch de newserv a le même effet ; c'est le prix de la règle.
- Coupure pendant l'écriture de la carte mémoire : non essayé.
