# Phase 149 — Image GDI (GD-ROM) comme sortie de référence

Remarque de l'utilisateur (2026-12-12) : « La Dreamcast accepte des GDI, donc tu peux te baser dessus pour
la taille du disque. » Un GDI imite un GD-ROM : zone haute densité de LBA 45000 à ~549150 (~1 Go), contre
~700 Mo pour le CD-R de l'EP.

## Critères

- `tools/gdi_build.py` : à partir du CDI de l'EP (et des fichiers ajoutés ou remplacés), produit un GDI
  (`disc.gdi`, piste 1 données basse densité, piste 2 audio, piste 3 haute densité depuis LBA 45000 avec
  `IP.BIN` et l'ISO9660 recalé ; pistes supplémentaires si utile), avec tous les fichiers des deux sessions
  du CDI (musiques, film) dans la zone haute densité.
- `1ST_READ.BIN` en clair si le CDI le contient brouillé (format MIL-CD) ; `IP.BIN` valide pour un GD-ROM.
- Contrôles : relecture de l'ISO de la piste 3, chaque fichier identique à celui du CDI (sha1) ; place libre.
- Les outils de construction (`extension.py`, `zone144.py`, `enemy145.py`, `weapon146.py`, `zone148.py`,
  options de `cdi_iso.py`) peuvent sortir un GDI (option `--gdi` ou chaîne CDI → GDI) ; sorties CDI inchangées.
- GDI de base et GDI de démonstration hors dépôt ; procédure d'essai (Flycast, émulateur de lecteur).
- Doc `docs/254-gdi-1.md` ; README, journal, CLAUDE.md ; risque « place » du plan de pso-v2-ep2 mis à jour.
