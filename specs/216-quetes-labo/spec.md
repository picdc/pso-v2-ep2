# Phase 216 — Traducteur de quêtes GC -> DC et quête 5-1 du Labo

_2026-12-21. Doc : docs/dc/334-quetes-labo-1.md. Étude : pso/scratch/p216/etude-labo.md et incertitudes.md (hors dépôt)._

## But

Traduire les scripts des quêtes du Labo (GC, newserv q421 à q438) pour la Ver.2 DC. Mettre la première, 5-1 « Test/VR
Temple 1 », au comptoir du Labo, sans abîmer la progression de l'épisode 2 du jeu libre.

## Exigences

1. `tools/dc/quest216.py` lit un `.bin` GC (PRS, en-tête 0x1D4) et produit le `.bin` DC : arguments empilés mis en ligne au
   format de la table DC de l'image ; opcodes du GC seul remplacés ou retirés ; rapport (traduits, remplacés, retirés, neufs,
   ajoutés). Un opcode inconnu, un registre empilé de valeur inconnue, une zone sans équivalent : refus (`SystemExit`).
2. Relecture : aucun opcode absent de la table (avec l'opcode neuf), aucune étiquette hors d'une instruction, aucun saut vers
   une étiquette vide.
3. Cinq `.bin` (copies de l'anglais, octet de langue propre), un `.dat` : Labo à l'étage 0 (PNJ de quête parlants, autres
   muets), Temple Alpha à l'étage 1 (règles du jeu libre ; 0x2B8 -> 0x15 `TObjQuestColA`).
4. Menu hors ligne : 5-1 après la Tour, toujours visible. Drapeau de fin 0x213 ajouté à la réussite (défaut d'origine).
5. `ext/zone216` : opcode F8BC `get_player_room` ; garde des drapeaux 0x42..0x63 au début, à la fin et à chaque sauvegarde
   de la fiche pendant la quête. Juste avec `ext/progress155` chargé aussi.
6. Début et fin de quête : relais dans la copie de travail du manifeste de zone190 tant que la phase 232 n'est pas là
   (`HOOK232 = False`) ; pointeurs de la 232 sinon. Aucun fichier de Lieux modifié.
7. `tools/dc/zone216.py` reprend `zone215.py` : image complète, « contrôle : OK ».
8. Tests : `tests/test_zone216.py` (traducteur sur des cas écrits à la main, sans disque ; outil ; extension sous qemu, seule
   et avec progress155 ; 5-1 si la copie de newserv est là).

## Hors de cette phase

Les 17 autres quêtes (phases 217 à 219). Capsules de 5-4 et 6-4, gel des ennemis, `scroll_text`, `va_*`, compteurs, Gol
Dragon à l'étage 15. Script de zone du Labo. L'essai dans Flycast (fait par l'utilisateur).
