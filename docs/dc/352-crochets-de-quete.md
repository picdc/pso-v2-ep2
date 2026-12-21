# 352 — Phase 232 : points d'appel pour les quêtes du Labo

_2026-12-21. Demande de la coordination, pour les quêtes du Labo d'Objets (doc 15). Spec : `specs/232-crochets-de-quete/`._

## Ce qui change

Deux pointeurs de fonction exportés par `ext/zone190/zone190.cpp`, **nuls par défaut** : sans eux, rien ne change.

| Pointeur | Appelé | Usage prévu (Objets) |
|---|---|---|
| `void (*ext190_quest_hook)(long begin)` | en premier dans `ext190_quest_begin` (1) et dans `ext190_quest_end` (0), avant le retour à l'épisode choisi | sauver les drapeaux 0x42..0x63 au début ; écrire « ancien OU actuel » à la fin (sinon une quête Ep2 refermerait le Vaisseau et le Centre en jeu libre) |
| `const char *(*ext190_prompt_name_hook)(long line)` | dans `ext190_open_prompt`, pour les lignes 1 à 10 du téléporteur principal | noms de l'épisode 2 dans une quête Ep2 ; 0 : nom du jeu (ou, en jeu libre Ep2, celui de la phase 175) |

Un module d'Objets pose les pointeurs (une écriture de mot) quand il est chargé, et les remet à 0 avant d'être libéré.

`ext190_open_prompt` copie maintenant toute la table 11 des textes avant de remplacer les lignes : les lignes que le crochet
laisse à 0 gardent le texte du jeu.

## Place

Extension : +96 octets (paquet 322 368 → 322 464), bss +32. Aucun mot de plus.

## Tests

`test_zone190` : `test_crochet_de_quete` (appel en premier, argument 1 ou 0, la suite inchangée), `test_noms_du_crochet` (le
crochet est demandé pour les lignes 1 à 10 ; son nom remplace celui du jeu, 0 le garde). Les essais d'origine passent sans
changement (crochets nuls). Suite : 659 tests, 0 échec, 17 sautés.
