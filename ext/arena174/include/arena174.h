// Phase 174 (docs/dc/289-arene-gol-dragon.md) : déclarations de arena174.cpp.
#ifndef ARENA174_H
#define ARENA174_H
#include "include/boss174.h"

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { void *vlist, *plist; Vec3f center; float radius; };
struct CnkObject {                  // NJS_CNK_OBJECT, 0x34
    unsigned long evalflags;
    CnkModel *model;
    Vec3f pos;                      // +0x08
    long ang[3];                    // +0x14
    Vec3f scale;                    // +0x20
    CnkObject *child, *sibling;     // +0x2C, +0x30
};
struct NjMotion { void *mdata; unsigned long nb_frame; unsigned short type, inp_fn; };
struct BmlEntry { long flags, f_0004; CnkObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc174 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct AE174 { void (*load)(void); void (*release)(void); };
struct DemoEntry174 { const BmlDesc174 *files; unsigned long flags; };

struct Obj174 {                     // TObject, 0x20
    const char *name;
    unsigned short flags;           // bit 0 : à détruire
    char _pad_0006[0x18 - 0x06];
    void **vt;
    unsigned short task_time, size;
};
struct Monitor174 {                 // TObjLiveMonitor, TObjLiveMonitorSmall
    Obj174 o;
    CnkObject *object;
    long image;                     // suite d'images : 1, 2 ou 3
    long timer;
};
struct Pillar174 {                  // TObjBoss8Piller
    Obj174 o;
    Vec3f pos;
    float frame;
    unsigned short id;              // dragon qui frappe
};
struct Ring174 {                    // TObjBoss8PillerCtrl
    Obj174 o;
    Vec3f pos;
    long step;
    unsigned short id;
};

}

#endif
