# Phase 152 — Première zone de l'Episode II jouable sur DC (Z4, lot 1)

Demande de l'utilisateur (2026-12-12) : « Continue le plan quand les phases 145 et 146 sont finies » (elles le sont,
essai Flycast mis à part). Étape Z4 de `docs/00-plan.md`, ordre de `docs/11-etude-ram.md` §8.

## Critères

- Une carte GC de l'Episode II (jungle04 ou jungle06/07 : tas 3,0 à 3,3 Mo, conversion GSL réussie ; justifier)
  convertie (`tools/convert/cli.py map`, F7) et chargée dans une zone nouvelle (0x12 ou suivante, par
  `tools/dc/relocate.py` et `ext/zones148/` ; tampon `d.rel` : réutiliser ou agrandir, mesuré).
- Ressources de zone : textures (PVM), collisions, animations de textures, ciel, lumière, brouillard, musique.
- Placements GC (`e.dat`/`o.dat` identiques entre versions) : objets et ennemis ; ceux que le DC ne connaît pas
  sont remplacés (Ep1 ou Dolmolm, phase 145) ou retirés, liste chiffrée. Portes, téléporteurs, interrupteurs.
- Sons : banque de la zone (F8, `se-add`, 11 kHz si besoin) ; sons du Dolmolm branchés.
- Atteinte par une quête hors ligne (`tools/dc/zone144.py`, classe `Quest`), retour à la ville.
- Budget mesuré : tas, VRAM, RAM son, comparé à `docs/11-etude-ram.md`.
- Sortie **GDI** de référence (`tools/dc/gdi_build.py`) hors dépôt ; CDI facultatif. Contrôles sans émulateur
  (extension liée, références relues, quête relue, `qemu-sh4` pour ce qui est pur). Procédure d'essai.
- Doc `docs/dc/255-zone-ep2-1.md` ; README, `docs/journal.md`, plan (ligne Z4).
