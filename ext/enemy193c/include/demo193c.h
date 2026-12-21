// Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : déclarations propres aux démos d'Olga Flow (demos193c.cpp).
// À inclure après olga193.h (lien vers ext/enemy193/include/olga193.h). Symboles exportés : préfixe ext193c_.
#ifndef DEMO193C_H
#define DEMO193C_H

extern "C" {

// ---- objets du jeu ------------------------------------------------------------------------------------------------
struct DemoObj193 {                 // TObject : champs communs (DC)
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire)
    char _pad_0006[0x08 - 0x06];
    DemoObj193 *prev, *next, *parent, *child;   // +0x008
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20
struct DemoPlayer193 {              // joueur DC : champs lus (TObjEneDD et joueurs ont la même tête)
    DemoObj193 o;
    char _pad_0020[0x34 - 0x20];
    unsigned long entity_flags;     // +0x034 (GC +0x30) : 0x200 coup, 0x400 gros coup (renversé)
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x03C (GC +0x38)
};

// ---- particules ---------------------------------------------------------------------------------------------------
// Genres GC de la ligne « @part193c » de demos193c.cpp (particleentrya31.dat, sauf 0x0A4 : particleentry.dat), 0x98
// octets chacun, au format DC. tools/dc/enemy193c.py génère gc_data193c.cpp ; sans disque, ptcl_dc.cpp (0 : repli).
#define EXT193C_PTCL_N 16
#define EXT193C_PTCL_WORDS 38
extern const unsigned long *const ext193c_ptcl_table;

// ---- sons ---------------------------------------------------------------------------------------------------------
// Ids DC à partir de EXT193C_SE, dans l'ordre de la ligne « @se193c » de demos193c.cpp.
#define EXT193C_SE 0x30023
#define EXT193C_SE_N 18

// ---- aides attendues du contrôleur (absentes de olga193.h ; doublures dans common_stub.cpp) -------------------------
void ext193_mag_reequip(void);                          // GC 802ABC6C : rééquipe le mag des joueurs à l'état 0x1F
void *ext193_zanzo_create(void *parent, long points, long length);   // GC 8031FE3C : traîne TBoss6Zanzo
void ext193_zanzo_set(void *z, const Vec3f *pts, const unsigned long *colors);   // GC 8031F814 : points de l'image

}

#endif
