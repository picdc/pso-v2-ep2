# 262 — Comparer une image modifiée à l'original (phase 160, lots 0 et 1)

_2026-12-19. Tout est mesuré hors du jeu : rien de ceci n'a tourné dans Flycast ni sur console._

## 1. La commande

```
python3 tests/run.py --image MON_EXE.bin --changements MES_CHANGEMENTS.json -j 12
python3 tests/run.py --extension ext/demo142/ext.json --changements tests/changements/demo142.json -j 12
```

`MON_EXE.bin` est l'exécutable décodé, aux **mêmes adresses** que l'original. Un jeu relié ailleurs est refusé.

La commande répond à trois questions :

1. **Autre chose que prévu ?** Octets changés hors du manifeste ; fonctions dont l'effet change sans être déclarées.
2. **Une règle cassée ?** Les invariants de `tests/invariants.csv`.
3. **Que n'a-t-on pas vu ?** Fonctions touchées jamais lancées, changements jamais lus, code nouveau non exécuté.

Le code de sortie est 0 seulement sans faute. **Le point 3 n'est pas une faute : il faut le lire.**

Le format du manifeste est en tête de `tests/comparer.py`. Exemples : `tests/changements/`.

## 2. Comment ça marche

- **Le moteur** (`tests/moteur/sh4.c`, `tests/banc.py`) est un interpréteur SH-4 écrit pour ces tests. `qemu-sh4` lance
  un processus par essai, trop lent ici. Le nôtre fait environ 44 000 essais par seconde et par cœur.
- **Les essais** (`tests/essais.py`) sont fabriqués seuls : arguments selon la signature, faux objets avec leur vtable,
  constantes lues dans la fonction. L'état de départ est `pso-ram.bin` (hors ligne, en ville).
- **Le recensement** (`tests/recensement.py`) garde, pour chaque fonction, les essais utiles. La comparaison les rejoue.
- **Toutes** les fonctions qui ont un essai sont comparées à chaque fois. Le plan prévoyait de choisir celles qui sont
  touchées ; la vitesse rend ce choix inutile.
- Un écart est accepté si la fonction est déclarée, ou si une fonction déclarée a été exécutée pendant l'essai.

### Écarts entre qemu et le manuel SH-4

Le moteur est contrôlé contre qemu 11.1 (instructions isolées et 300 vraies fonctions). Il suit le manuel là où qemu
s'en écarte : bit T de `ROTL`/`ROTR`, `DIV1` avec Rm = 0, `MAC.L`/`MAC.W` avec le même registre deux fois.
qemu refuse aussi `fsca` et les instructions privilégiées. Ces cas sont dans `tests/test_moteur.py`.

## 3. Le recensement

15 119 fonctions du code du jeu, environ 1 min à 14 processus, résultat identique d'un passage à l'autre.

| Classe | Fonctions | Part | Sens |
|---|---:|---:|---|
| `testee` | 7 347 | 48,6 % | au moins 80 % des instructions exécutées et 80 % des mutations vues |
| `partielle` | 7 054 | 46,7 % | rend la main, mais un des deux seuils manque |
| `a_preparer` | 718 | 4,7 % | aucun essai ne rend la main (585 trop longs, 87 matériel, 45 fautes mémoire, 1 illégale) |

- Instructions exécutées : 654 363 sur 978 716 (66,9 %).
- Mutations vues : 143 026 sur 181 775 (78,7 %). Une mutation est une instruction abîmée exprès.

**Limite :** « testee » veut dire « un changement s'y verrait le plus souvent », pas « la fonction est juste ».

Trois fonctions ne rendent pas les registres de l'appelant : `__TransferControl` (voulu, exceptions),
`_quick_strcpy1` (morceau écrit à la main) et `chara_model_cache_prefetch_next_part` (8C09C93C, r8). Pour
la dernière, la cause est notre entrée : elle écrit dans sa pile en 60 + 2 × clé, donc sur r8 pour les clés 14 et 15.
Son seul appelant (8C09CA88) ne passe que 0 à 4, et tous les registres sont alors rendus (mesuré). Pas un bogue du jeu.

## 4. Les patchs du dépôt

Les quatre passent avec leur manifeste ; retirer une ligne du manifeste les fait refuser.

| Patch | Fonctions comparées | Fautes | Code nouveau exécuté | Pas vu |
|---|---:|---:|---:|---|
| demo142 | 14 401 | 0 | 112 / 240 | talon de démarrage, réserve du tas, vtable du titre |
| 155 | 14 401 | 0 | 153 / 157 | talon de démarrage, réserve du tas |
| 156 | 14 401 | 0 | 153 / 157 | — |
| 157 + 156 | 14 401 | 0 | 196 / 270 | avis du serveur (lancé, aucun effet vu), choix du fournisseur (jamais lu) |

Pour 157, les deux écrans non vus ici ont leurs propres tests dans `test_code_connexion.py`.

## 5. Trouvaille : la « zone libre » n'est pas tout à fait libre

Nos patchs logent leur code dans des octets nuls, vers 8C296D00. La comparaison a montré que le jeu **lit** cette zone :
elle est dans le dictionnaire de saisie japonaise (8C296674). `comkan_init` appelle `read_index`, qui en copie 0x1000
octets vers 8C4FCD08. Avec un patch, une partie de cet index contient donc notre code.

Effet cherché sur la conversion des kana : 3 180 saisies de 1 à 8 kana, avec les six candidats suivants, sur 156, 157 et
demo142. **Aucune différence avec l'original.** Ce n'est pas une preuve pour toutes les saisies. Seule la saisie en
japonais peut être concernée. C'est déclaré dans les manifestes.

## 6. Les invariants

16 règles, toutes tenues par l'original. Chacune a une mutation témoin qu'elle voit (`tests/test_invariants.py`).
`python3 tests/temoins.py -j 12` mesure leur force : mutations vues dans les fonctions citées.

| Règles | Force |
|---|---|
| PV-1, PV-2, PT-1, MES-1, EXP-1, CRC-1 | toutes les mutations vues |
| CHIF-1 70/77, NIV-1 6/7, SAUV-1 4/5, EXP-2 7/10, ALEA-1 5/7, PV-3 6/9 | bonne |
| OBJET-1 54/159, NIV-2 10/29 | **faible** : à compléter aux lots 2 et 3 |
| TABLE-1, TABLE-2 | règles sur les tables, pas de mesure |

OBJET-1 ne vaut que pour un objet « propre » : octet de réserve nul, et mag au niveau 200 de type inférieur à 0x63.

## 7. Limites

- Un seul état de départ, hors ligne et en ville. Le champ `etats` du manifeste en ajoute (155 à 157 : en ligne).
- Le matériel est factice : lectures à 0. Ni rendu, ni son, ni disque.
- Les enchaînements longs ne sont pas joués (lots 2 à 8), ni le jeu réel (lot 9).
