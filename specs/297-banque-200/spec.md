# Phase 297 — Banque à 200 places

_2026-12-22. Doc : `docs/dc/412-banque-200.md`. Socle : phase 296 (doc 411). Étude : doc 410 §4.1._

## Exigences

1. Tableau de 200 places en mémoire, dans l'extension. Recompter les lecteurs du tableau d'origine, les bornes 60 et
   les copies de 0x5A0.
2. Places 1 à 60 dans l'image d'origine, 61 à 200 et nombre total dans le bloc de la phase 296.
3. Rien de perdu, rien en double : sauvegarde, rechargement, sauvegarde coupée, fichier converti, bloc refait.
4. `bank_take_item_by_code` : compte faux (doc 271), à regarder.
5. Mesurer le coût mémoire d'une liste de retrait de 200 lignes.
6. Tests qemu-sh4 et banc ; invariants BANQUE et FICHE pour les deux tailles ; guide Flycast.
7. Images `defaut` et `ep` : « contrôle : OK » ; suite sans échec.

## Fait

Voir le doc 412 et `docs/journal.md`.
