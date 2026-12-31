# 643 — Connexion rapide : le premier réglage FAI complet (phase 497)

Suite de [641](641-connexion-image-commune.md). Sur la console de l'utilisateur, le réglage 1 est vide ; la connexion rapide le demandait d'office et
montrait donc l'écran du FAI.

| Réglages complets | Connexion prise |
|---|---|
| 1 et 2, ou 1 seul | 1 |
| 2 seul | 2 |
| aucun | écran d'origine |

« Complet » : le test du jeu, inchangé (identifiant non vide et un numéro).

- `ext/connexion497/connexion497.cpp` pose la connexion de la phase 157, puis lui laisse la main. Le code de 157 ne change pas.
- `tools/dc/connexion495.py` : `--connexion-fai auto` est le nouveau défaut. `1` et `2` forcent un réglage : l'autre n'est alors jamais essayé.
- Même mot de branchement (8C23DDB4), vers `conn497_isp_select`.

## Essais

Sous `qemu-sh4`, par le mot de l'image (`tests/test_connexion495.py`) : les deux complets, 1 seul, 2 seul, 1 sans identifiant ou sans numéro → le bon
réglage ; aucun complet → fonction d'origine appelée, rien de choisi. Avec `1` ou `2` forcé : comme avant.

En Flycast strict, console d'essai, modem simulé (`tests/jeu/fai.py`, flash changée au démarrage) :

| Cas | Résultat |
|---|---|
| `auto` : 1 et 2 réglés | un A sur ONLINE MODE, connecté sans autre appui avec le 1, salon |
| `auto2` : 1 vidé, 2 réglé | un A sur ONLINE MODE, connecté sans autre appui avec le 2, salon |
| `aucune` : les deux vides | avis des frais normal, « ISP Information Not Found », choix du mode ; hors ligne marche |

0 faute dans les trois. Avec aucun réglage, le jeu s'arrête à l'avis des frais : le repli sur l'écran du FAI lui-même n'est vu que sous `qemu-sh4`.

Image d'essai : track03 `9deccf23890171c6f8ceed073f4361bbab8fceaf`, 0 matériau mal aligné sur 75 854. Ce n'est pas une image à distribuer.
Extension : 457 312 octets. Suite complète : 1 564 tests, 0 échec, 18 sautés.
