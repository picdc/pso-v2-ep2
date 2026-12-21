// @unit keep206
// @flags -O4
// Phase 206 (docs/dc/324-objets-collection.md) : Photon Drop au butin de l'épisode 2. Dans les tables d'outils, la classe 0x1A
// est l'id de fiche d'un outil. Le GC la remplace par Photon Drop avant la recherche ; la Ver.2 n'en fait rien et trouve
// Cell of MAG 502 (id 26). Avec les tables GC de l'épisode 2 (phase 202), on fait comme le GC.
extern "C" {
extern long ext202_loot_loaded;                         // loot202.cpp : décalage des tables chargées
}

enum { GC_PHOTON_DROP_CLASS = 0x1A, PHOTON_DROP_ID = 0x2FF, EP2_TABLES = 40 };

extern "C" long ext206_tool_class(long c) {
    if (c == GC_PHOTON_DROP_CLASS && ext202_loot_loaded == EP2_TABLES)
        return PHOTON_DROP_ID;
    return c;
}
