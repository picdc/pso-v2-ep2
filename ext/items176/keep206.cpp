// @unit keep206
// @flags -O4
// Phase 206 (docs/dc/324-objets-collection.md) : Photon Drop au butin. Dans les tables d'outils, la classe 0x1A est l'id de
// fiche d'un outil. Le GC la remplace par Photon Drop avant la recherche ; la Ver.2 n'en fait rien et trouve Cell of MAG 502
// (id 26). Phase 411 (docs/dc/511-butin-ep1-corrige.md) : toujours, car les tables du disque ne tirent jamais cette classe
// (poids nuls) ; seules celles du GC la tirent, en épisode 2 (202) et en épisode 1 (258).
enum { GC_PHOTON_DROP_CLASS = 0x1A, PHOTON_DROP_ID = 0x2FF, };

extern "C" long ext206_tool_class(long c) {
    return c == GC_PHOTON_DROP_CLASS ? PHOTON_DROP_ID : c;
}
