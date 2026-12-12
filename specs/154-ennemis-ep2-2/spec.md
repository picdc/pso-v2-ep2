# Phase 154 — Vrais ennemis de l'Episode II dans la Montagne (Z4, lot 2)

Demande de l'utilisateur (2026-12-12) : importer les ennemis au lieu de les remplacer par ceux de l'Ep1
(« Si je comprends bien, tu n'es pas capable d'importer les ennemis ? » ; « Oui » au lancement).

Familles de `jungle04` (docs/dc/255 §4) : 0xD7 Ul/Zol Gibbon (52), 0xD5 Merillia/Meriltas (10), 0xD9 Gee (4),
0xD4 Sinow Berill (2), 0xD8 Gibbles (1). Méthode de la phase 145 (Dolmolm, docs/dc/250) : classe réécrite en
C++ mwshc d'après le code GC décompilé et `analysis/gc-dc-fields.tsv`, parent DC prouvé, modèle et mouvements
convertis (F5/F6), sons (F8), essai de la classe sous `qemu-sh4`.

## Lots

- **Lot A** (worktree `wt/ep2-en-a`) : 0xD7 Gibbon (deux variantes), 0xD8 Gibbles → `ext/enemy154a/`.
- **Lot B** (worktree `wt/ep2-en-b`) : 0xD5 Merillia/Meriltas, 0xD9 Gee, 0xD4 Sinow Berill → `ext/enemy154b/`.
- **Intégration** (après A et B) : zone 0x12 de la phase 152 avec les vrais ennemis ; GDI ; budget mesuré.

## Critères

- Chaque classe : comportement GC complet (déplacement, attaques, dégâts, mort, objets lâchés, variantes,
  attributs par difficulté), écarts listés ; parent et vtable justifiés ; `qemu-sh4` sur les cas purs.
- Données : modèles, mouvements, textures, sons convertis à la construction (rien du disque dans le dépôt).
- Paramètres de combat (BattleParam Ep2 → entrées DC) et expérience ; id de nom et texte.
- Mémoire mesurée (tas par famille, code dans l'extension) contre `docs/11-etude-ram.md`.
- GDI hors dépôt ; procédure d'essai ; docs `docs/dc/256-ennemis-ep2-2.md`.
