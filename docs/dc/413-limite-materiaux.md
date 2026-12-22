# 413 — Règle 28 : limite des matériaux (phase 298)

_2026-12-22. Bloc des règles : doc 370. Compteurs : doc 411. Spec : `specs/298-limite-materiaux/`._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 803368C4 | limite par classe : 250 (0, 3, 6, 10, 11), 150 (1, 2, 4, 5, 7, 8, 9) |
| 80336860 | somme de cinq compteurs d'un octet : puissance, esprit, esquive, défense, chance |
| 8033678C | si somme + n ≤ limite, compteur + n ; sinon rien |
| 80336814 | vrai si somme ≥ limite |
| 8010F074 | la même question pour un joueur (compteurs en +0x374) |
| 8010D218 `dc_item_test_usage_flags` | puissance, esprit, esquive, défense, chance : refusé si la stat est au maximum **ou** si la limite est atteinte (bits 0x10001) ; PV et PT : 250 chacun |
| 80116FC0 | effet du matériau ; 801AF040 à 801AF1D0 : stat, puis compteur + 1 |

**Le refus au GC est l'objet grisé, sans message.** C'est le même que pour une stat au maximum.

## Relu au Ver.2

| Adresse | Lecture |
|---|---|
| 8C258BB0 `TItemObjStatusUp_create` | crée seulement l'objet. L'effet est en 8C258C80 (`v42`) |
| 8C258C80 | +2 à la stat (précision : +20, en dixièmes) ; PV et PT bornés à 250 |
| 8C1C93B8 `item_test_usage_flags` | grisé si la stat est au maximum ; pas de limite commune |
| 8C0240F0 `player_send_use_item_6x27` | demande 8C028EF8 `player_can_use_tool` ; à 0, rien n'est envoyé et l'objet reste |
| 8C028EF8 | aucun cas pour les matériaux |

Codes du Ver.2, inchangés : 030B00 puissance, 01 esprit, 02 esquive, 03 PV, 04 PT, 05 défense, 06 précision, 07 chance.

## Patch

- Objet **grisé** à la limite, comme au GC : un test de plus dans la copie de 8C1C93B8 (`ext/items176`).
- **Jamais consommé** : 8C028EF8 refuse aussi. Le menu grisé suffit ; ceci couvre les autres chemins (liste rapide).
- **Compté** à la fin de 8C258C80 : `ext298_compter`, dans `ext296_ext()->materiaux`.
- Limite : `ext296_limite(classe)`, sur la somme de six compteurs.
- Fiche vidée (8C17F34C) : les stats repartent sans matériaux, donc compteurs à 0 (`ext297_vider`).
- Conversion (`ext296_estimer`, doc 411 §5) : la limite porte maintenant sur les six compteurs estimés.
- `--regle-off 28`, ou l'octet 8C2B7D5C à 0 : plus de refus.

Avec `--sauvegarde v2`, il n'y a pas de compteurs. Le mot 8C2B7D60 (zone libre, juste après le bloc des règles) reste
nul et rien n'est refusé. Avec `v25`, le talon y met l'adresse de `ext298_plein`.

## Écart au GC

**La précision compte dans la somme.** Elle n'existe pas au GC (030B06 y est la chance). Hors limite, elle serait le
seul matériau illimité, contre l'esprit de la règle. Donc six compteurs au lieu de cinq.

## Choix

- **Règle à 0 : les compteurs suivent quand même.** La stat gagnée reste dans la fiche. Sans compte, remettre la règle
  à 1 donnerait des matériaux gratuits. À la limite, le compteur ne monte plus (comme au GC), donc un octet suffit.
- **Joueur local seulement.** Le matériau d'un autre joueur passe aussi par 8C258C80 sur notre console. On compare
  l'objet joueur à celui de `local_slot`. Le GC a des compteurs par joueur ; seuls les nôtres servent.
- **Bataille et défi : ni compté, ni refusé.** Les stats n'y sont pas gardées dans la fiche.
- **Esprit sur un androïde** : sans effet, pas compté (comme au GC).
- Un personnage déjà au-dessus de la limite garde ses stats. Il ne peut plus prendre de matériau.

## Piège de l'outil

Un `case` ajouté à 8C028EF8 fait naître une table de saut. `tools/dc/extension.py` ne la reloge pas quand la fonction
d'origine n'en a pas : la copie sautait dans l'original détourné (vu par le test, plantage). Ici : un `if`. Contrôle sur
les images : aucune autre fonction n'est touchée. L'outil n'a pas été modifié.

## Images

| | defaut (gc) | ep |
|---|---|---|
| `track03` (sha1) | dc36dcc5… | ae63bbc2… |
| extension (sur 523 264) | 397 632 | 384 512 |
| marge | 125 632 | 138 752 |

Contrôle : OK pour les deux.

## Tests

`tests/test_regles298.py` : forme ; qemu-sh4 (un compteur par sorte, 249/250 et 149/150 pour les neuf classes, autre
joueur, bataille, défi, androïde, règle à 0, porte nulle, objet pas envoyé) ; banc : `item_test_usage_flags` avec un
vrai joueur. `tests/test_sauve296.py` : estimation bornée sur six compteurs.

## Vu dans Flycast (2026-12-22, image 298 gc)

Hors ligne, vrai menu d'objets ; compteurs de départ écrits en mémoire.

- Puissance : 1er compteur + 1, ATP + 2, un objet de moins. Précision : 6e + 1, ATA + 20 (dixièmes). Chance : 5e + 1, LCK + 2.
- HUmar à 249 : le matériau s'emploie (250). Puissance, esprit, esquive et défense sont alors grisés, « Use » aussi ; rien n'est
  consommé. Le matériau de PV reste permis et ne compte pas.
- RAcast à 149 : 150, puis refus.
- Règle à 0, à la limite : le matériau s'emploie (ATP + 2), le compteur reste à 150.
- Sauvegarde, arrêt, « CONTINUE » : compteur 250 retrouvé.

## Non vérifié

- En jeu : image ep, compteurs estimés d'un personnage converti qui a pris des matériaux.
- En ligne à deux consoles : testé seulement par l'exécution de la fonction avec un autre joueur.
- newserv ne voit pas ces compteurs.
