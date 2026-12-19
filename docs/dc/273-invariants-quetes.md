# 273 — Invariants des quêtes (phase 160, lot 6)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

17 règles de plus (`tests/invariants_quetes.py`). Elles tournent en 3 secondes
sur un cœur et ne lisent que l'exécutable et `pso-ram.bin`.

| Règles | Sujet |
|---|---|
| OPC-1 | les 369 opcodes : le traitant reçoit les bons arguments, `pc` avance juste, textes et listes au maximum compris |
| OPC-2, 3 | affectations, arithmétique, sauts : contre un modèle, registres 0 et 255 compris |
| OPC-4 | 16 niveaux d'appels, pile gardée d'une image à l'autre, aller et retour du contexte |
| OPC-5, 6 | drapeaux de quête (hors ligne) et drapeaux d'événement |
| OPC-7 | en ligne, deux consoles : `sync_register`, `sync_register2`, `send_regwork`, `gset`, `grev`, `glet` |
| OPC-8 | 334 opcodes comparés à l'original : registres, octets écrits, état du fil, dans six situations |
| OPC-10 | donner, chercher, reprendre un objet ; sac plein ; meseta |
| OPC-11 | positions, angle et numéros arrivent à la bonne fonction ; envois 6x67 et 6x40 ; tableau de quête ; PV |
| OPC-9 | défauts d'origine, constatés |
| FIL-1, 2 | un `sync` par image, registres partagés, fin des fils, mémoire rendue |
| FIL-3, 4 | dialogues, menu, fondus, avec les vraies fenêtres et la manette ; menus bloqués puis rendus |
| QUETES-2 | charger, démarrer, sortir, trois fois de suite : mémoire et état rendus |
| TEXTE-1 | balises : registres, couleurs, nom, métier, heure |

OPC-8 **compare à l'original** : changer exprès l'effet d'un opcode la casse. C'est son rôle.

## 2. Les quêtes du disque, jouées à blanc

`tests/test_quetes_jouees.py` joue les 21 quêtes en 26 secondes (un cœur). Il est sauté si le disque manque.

- Le vrai code charge le script et le placement, puis les images du jeu passent. Le joueur est celui du vidage, en ville.
- L'essai appuie sur le bouton et choisit dans les menus. Il lance lui-même les fils que lanceraient un changement
  d'étage, un PNJ ou une zone.
- **Les 21 quêtes atteignent leur réussite** (R255 = 1), sans faute mémoire. Leur fil de réussite finit.
- À la sortie, la mémoire libre est la même à l'octet près que sans quête. Plus aucun fil ne reste.
- Pour un exécutable modifié, sans segment ajouté :
  `PSO_EXE_ESSAI=fichier PYTHONPATH=tests python3 -m unittest test_quetes_jouees`.
  Essayé avec un mutant (`set` écrit 2 au lieu de 1) : les 21 quêtes échouent.

Ce n'est pas une partie : l'ordre des fils est le nôtre, et rien ne dit qu'un joueur peut suivre ce chemin.

## 3. Opcodes couverts

Le disque utilise 119 opcodes (quêtes et scripts de zone). Tous passent dans au moins une règle. Les quêtes jouées en
exécutent 112 ; manquent 04, 68, 6D, 91, B3, CF, D5, vus par les règles.

Sans test de leur effet (arguments seulement, OPC-1) : A0 (essai), F823 et F89B (mode défi), F8B1 et F8B2 (lecture
mémoire), F8B6 (anti-triche). Aucun n'est utilisé par le disque.

## 4. Ce que fait l'original, vu en l'exécutant

**Une erreur dans le doc 36 de pso-v2-decomp** (§7, donnée là comme hypothèse). `thread_stg` (B1) ne survit **pas** au
changement d'étage. Son fil est rangé sous `tl_00`, que 8C033878 `TMainTask_tl_delete_children` vide ; 8C115660
`game_mode_online_change_floor` l'appelle. C'est le fil de `thread` (04), rangé sous la quête, qui survit. Vérifié par
FIL-2. Les pièges 1, 2, 5, 6 et 8 du §16 sont confirmés par exécution ; le 7 (étiquette -1, boucle
sans fin) est seulement lu dans le code.

**Défauts d'origine.** OPC-9, ou la règle citée, les constate ; rien n'est corrigé.

- Entrée vide de la table : le fil plante.
- 17e appel : le retour s'écrit sur 8C4EBF74 `quest_pl_name`.
- Étage 18 et plus : boucle sans fin. Étage négatif : 8C173924 écrit avant la table (comparaison signée).
- `>` isolé dans un texte : boucle sans fin. Une balise qui commence par « r » sans nombre (`<rue>`) donne R0 (TEXTE-1).
- `write1/2/4` ignorent leur premier argument.
- `gget` d'un drapeau au-delà de 1023 rend 1 : le -1 de 8C177D48 est lu comme vrai (OPC-5).
- `gclear` n'est jamais envoyé en ligne : le drapeau reste posé chez les autres (OPC-7).
- `pl_add_meseta` avec un nombre négatif retire sans borne basse : le meseta devient négatif (8C04ACF8, OPC-10).
- Un fil de `thread_stg` continue après la fin de la quête, jusqu'au changement d'étage. Il lit alors un script déjà
  rendu au système (FIL-2).

**Faits à connaître.**

- Un fil créé par `thread` part à l'image suivante. Un fil fini disparaît deux images après son `ret`.
- Les registres sont dans l'image de la quête, juste après les étiquettes : 0x400 octets de plus à réserver.
- Un objet repris par une quête reste trouvable jusqu'à la fin de l'image.
- 8C0E84AC `quest_session_reset` remet aussi les numéros d'objets au début. Dans une ville déjà chargée, un objet créé
  ensuite peut porter le numéro d'un autre, et ne pas entrer dans le sac.
- 8C3958E4 `njMemCopy` avec une taille de 0 déborde jusqu'à la faute. Vu en chargeant un fichier de placement vide.

## 5. Force des règles

Mutations vues (`python3 tests/temoins.py`) : **1 491 sur 1 772**.

| Règle | Vues | Règle | Vues |
|---|---:|---|---:|
| OPC-1 | 195 / 209 | OPC-10 | 85 / 105 |
| OPC-2 | 79 / 79 | OPC-11 | 234 / 304 |
| OPC-3 | 134 / 134 | FIL-1 | 18 / 23 |
| OPC-4 | 73 / 74 | FIL-2 | 29 / 56 |
| OPC-5 | 77 / 84 | FIL-3 | 49 / 91 |
| OPC-6 | 67 / 68 | FIL-4 | 79 / 119 |
| OPC-7 | 21 / 21 | QUETES-2 | 95 / 113 |
| OPC-8 | 171 / 195 | TEXTE-1 | 75 / 82 |
| OPC-9 | 10 / 15 | | |

Non vues, d'après une relecture partielle : tests de pointeurs jamais nuls (joueur, contrôle des fenêtres), tailles et
branches d'allocation, position des fenêtres, états 9 à 11 de 8C173C68 (saisie d'un nom d'objet, hors du disque).

## 6. Limites

- Le rendu n'est pas joué. L'essai pose lui-même la marque « texte affiché » des bulles.
- Les étages autres que la ville ne sont pas chargés. Leurs fils tournent, leurs monstres et leurs portes non.
- Quête 21 : un étage vient des cartes ordinaires ; son fichier est donné comme absent.
- Le mode défi, le combat et les quêtes téléchargées ne sont pas joués. En ligne, seuls registres et drapeaux le sont.
- OPC-8 essaie trois jeux d'arguments par départ : un opcode sans cible (PNJ absent, objet absent) ne montre rien.
- Le second interpréteur, celui des événements d'étage (table 8C3255A0), n'a pas de règle.
