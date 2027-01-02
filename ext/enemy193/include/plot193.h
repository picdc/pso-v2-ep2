// Phase 193 (docs/dc/313-olga-flow.md) : structures DC du contrôleur d'Olga Flow (plot193.cpp), du tube et des aides
// (olga_common.cpp). À inclure après olga193.h. Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units).
#ifndef PLOT193_H
#define PLOT193_H

extern "C" {

struct OlgaObj {                    // TObject : champs communs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire)
    char _pad_0006[0x08 - 0x06];
    OlgaObj *prev, *next, *parent, *child;  // +0x008
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20

struct OlgaEnemy {                  // partie commune aux TObjEneDD du DC (joueurs compris jusqu'à +0x334)
    OlgaObj o;
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x2C - 0x22];
    short room;                     // +0x02C
    char _pad_002E[0x30 - 0x2E];
    short set_index;                // +0x030 : rang dans map_enemy_states
    short f_0032;
    unsigned long entity_flags;     // +0x034
    void *model;                    // +0x038
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x60 - 0x48];
    long angle_x, angle_y, angle_z; // +0x060
    char _pad_006C[0x30A - 0x6C];
    short phase;                    // +0x30A
    char _pad_030C[0x330 - 0x30C];
    short current_hp;               // +0x330
    char _pad_0332[0x3DC - 0x332];
};                                  // TObjEneDD_ST : 0x3DC

struct OlgaTube {                   // TBoss6Tube (GC 0x30)
    OlgaObj o;
    long mode;                      // GC +0x1C : 0 attente, 1 descente, 2 freinage
    long count;                     // GC +0x20
    long speed;                     // GC +0x24
    long scroll;                    // GC +0x28
    void *plot;                     // GC +0x2C
};

struct OlgaPlot {
    OlgaEnemy e;
    long state;                     // GC +0x378
    long remote;                    // GC +0x374 : 1 si la console ne mène pas l'étage (toujours 0 hors ligne)
    long variant;                   // GC +0x37C
    long timer;                     // GC +0x3CC
    long quake;                     // GC +0x3D0
    long quake_wait;                // GC +0x3D4
    long quake_level;               // GC +0x3D8
    long child_next;                // GC +0x3C8
    void *demo15;                   // GC +0x3DC
    OlgaTube *tube;                 // GC +0x384
    void *ending;                   // GC +0x380 : fin de l'épisode (TObjDFEnding)
    long defeated;                  // déjà vaincu à la création
    long rec[0x40 / 4];             // sa fiche, pour créer les formes
    long child_state;               // child_next à l'entrée de l'état, pour celui qui arrive
    long net_beat;                  // images depuis le dernier paquet d'état
};

// Sons du contrôleur et du tube : ligne « @se193 » de plot193.cpp, dans l'ordre (ids DC 0x30020 à 0x30027).
#define EXT193_SE 0x30020
enum { SE_TUBE_START = 0, SE_TUBE_LOOP = 1, SE_ARRIVE = 2 };

// plot193.cpp
extern OlgaPlot *ext193_plot_obj;
extern void *ext193_form1, *ext193_form2;     // GC DAT_805D2920, DAT_805D2924
extern BinModel *ext193_model;                // BML de la forme en cours
void ext193_set_state(OlgaPlot *p, long s);   // GC 802AAA4C
OlgaTube *ext193_tube_create(void *plot);     // GC 802B0E50
void ext193_tube_load(void);
void ext193_tube_release(void);
void ext193_tube_setup(void);

}

#endif
