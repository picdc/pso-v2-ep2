# 335 — Phase 217 : quêtes du Labo, séries 5 et 6

_2026-12-21. Suite du doc 334 (phase 216). Spec : `specs/217-quetes-labo-2/`. Cartes _02 : doc 353 (phase 233)._
_Outils : `tools/dc/zone217.py` (image), `tools/dc/quest216.py` (traducteur, étendu) ; tests : `tests/test_zone217.py`._

## Résultat

Les dix quêtes 5-1 à 6-5 (q421 à q430) sont au comptoir du Labo. Image complète construite, « contrôle : OK », les dix
quêtes relues conformes (5 langues, script identique à la traduction et relu, étages, PNJ, sphères, terminaux, menu).
**Pas encore essayé dans Flycast.**

## Choix de découpage

- **Un seul traducteur** : `quest216.py` est étendu, pas copié. Les phases 218 et 219 l'étendront aussi ; la 5-1 suit les
  mêmes règles que les autres (essai : son code ne change que par la question, voir plus bas).
- **`zone217.py` reprend `zone216.py`** (garde des drapeaux, F8BC, crochets de la 232, 0x15) et remplace sa quête unique par
  une chaîne commune aux dix quêtes, 5-1 comprise. `zone216.py` n'est pas modifié.

## Question sans choix (essai Flycast de la 5-1)

Au GC, « Skip conversation? » est un `chat_box`, puis `window_msg_end`, puis `list "Yes\nNo"`. La 216 traduisait le
`chat_box` en fenêtre `window_msg` (5A) : la fenêtre s'est vue, pas le menu. Le format des choix n'est pas en cause :
`qop_51_list` (8C16D7F4) coupe le texte aux `\n` et `\t` (`TDebugListWindow::parse_lines`, 8C032D18), et les octets du GC
sont bien `Yes 0A No`.

Les quêtes du disque posent toutes leurs questions par une **bulle** : `message` (50), `message_end` (5C), puis `list` (51)
(relu dans QUEST01, 03, 04, 08 et 09). Le traducteur fait de même : toute fenêtre (5A ou `chat_box`) refermée par un 5E
suivi d'un `list` devient `message` du joueur local (identifiant 0 hors ligne), et ce 5E devient 5C. Les `add_msg` de la
fenêtre suivent la bulle (`qop_5B_add_msg` passe par `qop_50_message` sans fenêtre). Ailleurs, 5A reste.
Cause exacte du menu invisible après une fenêtre 5A : non trouvée dans le code. Le correctif reprend la forme prouvée.

## Traducteur : ce qui s'ajoute

| GC | DC | Quêtes |
|---|---|---|
| fenêtre puis `list` | bulle 50 / 5C, puis 51 | toutes |
| `map_designate_ex` zone 0x13..0x16, variante 2 | variantes 23 à 26 (phase 233) | 5-3, 6-3 |
| étage 15 | 0x10 : `map_designate_ex`, `set_floor_handler`, `set_switch_flag_sync`, leti de l'étage d'`if_zone_clear` et `go_floor` | 6-5 |
| `scroll_text` (F934) | `leti r, 1` : la boucle qui attend la fin du défilement sort. Texte non montré : les fenêtres du DC attendent un bouton | 5-4, 6-4 |
| `toggle_freeze_enemies`, `unfreeze_enemies` | retirés (le gel ne sert qu'à la fin du temps, juste avant le retour au Labo) | 5-4, 6-4 |
| `particle`, `particle_id` (B) | « L L » : registre, 0 (comme `pl_walk`) | 5-3, 5-4, 6-3, 6-4 |

Défauts d'origine, réparés à la main (tables `LABEL_FIXES`, `REG_HINTS`) :

- 5-3 : le menu des fiches d'ennemis vise l'étiquette 0x8A9 (hors table) pour « Indi Belra » ; son texte est à 0x84F.
- 6-4 : `set_switch_flag_sync 0, r115` sans valeur de r115 dans le bloc ; c'est l'interrupteur 0x73 posé au début (la 5-4
  écrit `leti r115, 0x73` au même endroit).

Tailles : de 4 807 (5-2) à 18 128 octets (5-3) ; 518 à 1 862 instructions.

## Placements

| Quête | Étages DC (variante) | Notes |
|---|---|---|
| 5-1 | 1 (9) | |
| 5-2 | 2 (11) | bloc GC de l'étage 1 laissé (non désigné) |
| 5-3 | 1 (23), 2 (24) | cartes _02 |
| 5-4 | 1 (9), 2 (11) | 6 terminaux, 4 avec étiquette de quête (201, 204, 205, 2000) |
| 5-5 | 1 (10), 2 (12), 0xE (7, Barba Ray) | |
| 6-1 | 3 (13) | |
| 6-2 | 4 (15) | bloc GC de l'étage 3 laissé ; une fiche d'ennemi de type 0 retirée |
| 6-3 | 3 (25), 4 (26) | cartes _02 |
| 6-4 | 3 (13), 4 (16) | terminaux 204, 205 |
| 6-5 | 3 (14), 4 (16), 0x10 (8, Gol Dragon) | Elly (0xF8) au Labo |

- Temple et Vaisseau : règles du jeu libre (`zone190.zone_set`), dans un contexte qui garde 0x15, 0x163, 0x165, 0x1A3
  (types de la table d'objets de la zone 0x12, mêmes codes) et fait des capsules des terminaux.
- **Capsules 0x229 -> 0x8B `TObjComputer`** : terminal de la table d'objets de la zone 0x12 (ressources dans sa liste),
  classe `TObjMesBase` : le bouton d'action lance l'étiquette param4 dans le script de la quête (8C1AB790). Étiquette gardée
  si le script la définit, 0 sinon (décor). L'activation par interrupteur de la capsule (param4 du GC) est perdue. Sans modèle
  chargé, le terminal se retire de lui-même. La 5-1 y gagne un terminal visible à côté de sa sphère.
- Brouillards : Temple, 0x18 retiré ; Vaisseau, gardé (règle de la 182), sauf les entrées >= 64 (le DC n'en a que 64).
- Arènes : placements de la quête, convertis comme ceux du jeu libre (`zone164.route`). Leur sortie (0x280 chez Barba Ray,
  0x0002 chez le Gol Dragon) devient 0x0201 : téléporteur vers l'étage 0, ici le Labo. Fin du boss : `if_zone_clear` de la
  salle 1 de l'arène, comme au GC.

## Menu

Après « Ep.II Control Tower », dans l'ordre 5-1 .. 6-5 (rangs 19 à 28 ; 39 entrées sur 64). 5-1 toujours visible (-1/-1).
La quête k demande le drapeau de fin de la précédente (0x213 + 2(k-1)) et montre le sien (0x213 + 2k) comme fait.
Ordre retenu linéaire : chaque script GC pose son propre drapeau (0x215 à 0x225, relu), seule la 5-1 lit 0x213 ; aucun ne
lit celui d'une autre. 6-1 vient donc après 5-5. L'ordre du BB n'est pas connu (supposé linéaire).

## Place

Extension : 8CF80000 + 323 808 + bss 29 664 = 353 472 sur 523 264 (**marge 169 792**). Mots du talon : 256 (aucun de
plus pour la 217). `/PSO/EP2` : 301/384. Piste 3 : sha1 `7f25fc0ee64bbd33abef7f3fa4f73225d4eb662a`. Plus gros `.dat` :
49 680 octets (5-4) ; le disque en a jusqu'à 65 576.

## Essai Flycast (à faire)

Drapeaux, difficulté Normale, `quest_flags` 8C4EC1E0 (+ 0x80 par difficulté). Fin de la quête k : 0x213 + 2k.

- **Toutes** : « Skip conversation? » dans une bulle, puis le menu Yes / No visible ; BAS change la ligne.
- **5-3** : ouvrir le menu en posant 0x215 (fin de 5-2) : 8C4EC222 |= 0x04. Ligne « 5-3:Test/VR Temple 3 ». Temple Alpha
  puis Beta en cartes _02 (variantes 23, 24). Voir : cartes _02, ennemis, le menu des fiches d'ennemis (8 lignes, dont
  « Indi Belra »), réussite au chef : 0x217 posé (8C4EC222 |= 0x01).
- **6-5** : poser 0x223 (fin de 6-4) : 8C4EC224 |= 0x10. Ligne « 6-5:Test/Spaceship 5 ». Vaisseau Alpha (14), Beta (16),
  téléporteur de boss vers 0x10 : Gol Dragon. Le tuer : la sortie ramène au Labo ; parler au chef : 0x225 posé
  (8C4EC224 |= 0x04).
- Garde (doc 334) : 0x4B, 0x4C, 0x4F, 0x58 (8C4EC1E9, 8C4EC1EB) revenus après chaque quête.

## Reste

Séries 7 et 8. Modèle de la capsule du Labo. Texte défilant des épreuves chronométrées. Activation des capsules par
interrupteur. Récompenses (`item_create2`) non relues contre l'ItemPMT du DC.

## Essais dans Flycast (2026-12-21)

Image `zone217.py` sur master 687daf6 (chaîne 216 → 234 → 217 ; module ZONE215_CODE de 61 344 octets avec le code de Lieux),
« contrôle : OK », marge d'extension 193 856, piste 3 sha1 `92d4d5bc0b7461dcd7cec63fba235f8f6c12d877`.

| Geste | Vu |
|---|---|
| Labo, guilde, drapeau de 5-3 posé en RAM | lignes « 5-1:Test/VR Temple 1 » et « 5-3:Test/VR Temple 3 » ; 5-2 absente (sa condition manque) : menu en chaîne |
| 5-1 acceptée | « Skip conversation? » en bulle ; après A, menu **Yes / No** ; BAS passe à No |

Pas vu : les quêtes 5-2 à 6-5 jouées (cartes _02, Barba Ray, Gol Dragon) : il faut marcher du Labo aux téléporteurs, ce que
le banc ne sait pas faire.
