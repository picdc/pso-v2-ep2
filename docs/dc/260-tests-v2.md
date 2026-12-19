# 260 — Suite de tests de la V2 et des patchs (phase 158)

_2026-12-19. Périmètre : jeu V2 d'origine, demo142, GDI, patchs 155, 156, 157 et patch newserv._
**Rien n'a tourné en jeu, ni dans Flycast, ni sur console.**

## Lancer

- `python3 tests/run.py -j 6` : rapide. `--slow` ajoute tous les secteurs et les cinq images reconstruites.
- Un motif choisit des fichiers : `donnees`, `code`, `image`. Une donnée absente fait sauter le test, jamais passer.
- Résultat : **203 tests, 0 échec, 0 sauté** avec `--slow`.

| Lot | Tests | Note |
|---|---:|---|
| données du disque d'origine | 54 | [260a](260a-donnees.md) |
| exécutable et patchs, sous `qemu-sh4` | 85 (+ 2 de base) | [260b](260b-code.md) |
| images et mémoire | 62 | [260c](260c-images.md) |

## Défauts trouvés dans nos outils, corrigés

1. **Les GDI cassaient des cartes en Ultime.** `gdi_build.py` effaçait 108 octets de l'IP.BIN que le jeu lit :
   Ruines 3 (toutes les variantes), variante 5 de Grottes 1 et 3 et de Mines 1 et 2. Toute image faite par cet outil
   avant cette phase a le défaut, y compris celles des phases 152 à 154, qui n'ont pas été refaites.
2. **« Mines atteintes » (0x28) n'était pas recopié** hors ligne (155, 156, newserv). Effet limité au dialogue du
   Principal dans les lecteurs testés.

Le code de 156 passe de 548 à 496 octets (8C296E00..8C296FF0), le gestionnaire est en 8C296F60. Le nouveau `.s`
rend 3 et ne change rien sur un ancien GDI 156 ou 157 : refaire l'image, ou garder l'ancien patch.

| GDI | sha1 de la piste 3 |
|---|---|
| base 149 | `fc8618bfeb666f67dfbb74ee6069edd9e4bd41cd` |
| demo142 | `6a74c6c640614664bb81d79fd782d9364b8e65e6` |
| 155 | `717f013efcf13f0920ac3b19a6851d75fc8a2885` |
| 156 | `3dd2a9c9ac2e18cba884590f0feb490ea2780578` |
| 157 | `ce69dc150e3cfde5d8790132344441f86b42f722` |

## Reste

- Limite connue, sans effet sur un disque correct : la somme du paquet d'extension ne couvre pas tout l'en-tête.
- Anomalies du disque d'origine, nommées dans les tests et non corrigées : 260a §3.
