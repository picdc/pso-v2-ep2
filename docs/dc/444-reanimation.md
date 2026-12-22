# 444 — Réanimation hors quête à la moitié des PV (phase 325)

_2026-12-22. Lot R1 du doc 450. Règle 29 du bloc (doc 370). Code : `ext/regles325/`. Test : `tests/test_regles325.py`._

## 1. Ce qui change

Reverser et Moon Atomizer hors quête, sur le terrain, hors bataille :

| | Ver.2 | Avec la règle 29 (GC) |
|---|---|---|
| Normal, Hard, Very Hard | PV et PT pleins | moitié des PV (arrondie en dessous), PT inchangés |
| Ultimate | 1 PV, PT inchangés | moitié des PV, PT inchangés |

En quête, en ville, en bataille et pour un PNJ : tout est rendu, comme avant, sur les deux machines.
C'est donc plus dur en Normal, Hard et Very Hard, plus doux en Ultimate.

## 2. Code

| GC | Ver.2 | Rôle | Niveau |
|---|---|---|---|
| 801B4768 | 8C02C998 `player_revive_restore_hp` | PV et PT au relevé ; mêmes conditions sur les deux | lu / prouvé |
| 801B47FC (6xA1) | 8C027910 `Player_revive` (6x31) | relevé d'un joueur | lu / prouvé |
| 801AFAA8 | 8C02C984 `TObjPlayer_revive` | méthode virtuelle | lu / prouvé |
| 801B3558 | 8C029A04 `player_reset_after_reload` | rechargement : toujours plein sur GC | lu / prouvé |

- 8C02C998 et 8C029A04 sont recompilées de leur preuve et détournées.
- Rechargement : la règle rend tout, comme le GC. Le Ver.2 y passait par 8C02C998 (1 PV en Ultimate sur le terrain).
- Couper la règle : `--regle-off 29`, ou l'octet 8C2B7D5D à 0. On retrouve le Ver.2.
- **La poupée (règle 21) garde PV et PT pleins** : 8C027910 la traite avant d'appeler 8C02C998 (doc 375).

## 3. En ligne

- La règle vaut aussi en ligne. Chaque console calcule elle-même les PV du joueur relevé, à la réception de 6x31.
- Avec un Ver.2 d'origine dans la partie (doc 20 §8), les deux consoles ne voient donc pas les mêmes PV pour ce joueur : moitié chez
  l'une, tout (ou 1 PV en Ultimate) chez l'autre. Pas essayé.
- Le GC distingue 6xA1 (moitié) et 6x31 (plein). Le Ver.2 n'a que 6x31 : rien n'est ajouté au réseau.

## 4. Vérifié

- qemu-sh4, vraies fonctions recompilées : 4 difficultés ; quête, ville, étage 15, bataille, PNJ ; règle coupée ; rechargement.
- Flycast, image gc (« contrôle : OK », piste 3 sha1 `5ff15cb490eccf09e17fc4efa789a97ff5a8afd9`), HUmar, 1 420 PV et 793 PT au plus,
  PV mis à 0 et PT à 5 en Forêt 1, hors ligne. La mort et le relevé sont ceux du jeu :

| Règle 21 | Règle 29 | Difficulté | Après le relevé |
|---:|---:|---|---|
| 0 | 1 | les quatre | 710 PV, 5 PT |
| 0 | 0 | Normal | 1 420 PV, 793 PT |
| 0 | 0 | Ultimate | 1 PV, 5 PT |
| 1 | 1 | Normal, Ultimate | 1 420 PV, 793 PT |

Le relevé vient ici de la poupée, règle 21 coupée : même phase 18 et même 6x31 que Reverser.

## 5. Non vérifié

- Un vrai Reverser et un vrai Moon Atomizer sur un autre joueur : il en faut deux. En ligne.
