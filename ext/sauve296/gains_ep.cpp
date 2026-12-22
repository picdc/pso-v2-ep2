// Phase 296 (docs/dc/411-sauvegarde-socle.md) : table des gains pour l'estimation des compteurs, construction en ep.
// 0 : ext296_estimer prend la table chargée par le jeu (celle du disque). En gc, tools/dc/sauve296.py remplace ce fichier
// par gains_dc.cpp (dossier de travail), copie de la table du disque, car la table chargée est alors celle du GC.
// @flags -O4
extern "C" {
const unsigned char *ext296_gains = 0;
}
