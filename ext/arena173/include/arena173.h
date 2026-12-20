// Phase 173 (docs/dc/287-arene-barba-ray.md) : déclarations de arena173.cpp.
#ifndef ARENA173_H
#define ARENA173_H
#include "include/barba173.h"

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
struct BmlDesc173 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct AE173 { void (*load)(void); void (*release)(void); };
struct DemoEntry173 { const BmlDesc173 *files; unsigned long flags; };

struct Obj173 {                     // TObject, 0x20
    const char *name;
    unsigned short flags;           // bit 0 : à détruire
    char _pad_0006[0x18 - 0x06];
    void **vt;
    unsigned short task_time, size;
};
struct Profile173 { char _pad_0000[0x2C]; };             // TObjBoss2TunnelPart du jeu (8C042E38)

#define SEGMENTS 7                  // tronçons vivants : portée 2 x RANGE, un de plus pendant le défilement
struct Segment173 { long type; float z; };               // type -1 : place libre
struct Tunnel173 {
    Obj173 o;
    long state;                     // 0 défile, 1 ralentit, 2 arrêté
    long step;                      // rang dans la suite de tronçons
    float x, speed, offset;         // déport latéral, vitesse, distance depuis le dernier tronçon
    long strafe_state;
    float strafe_dir;
    Profile173 part;
    Segment173 seg[SEGMENTS];
    long dust;
    float sky[3];                   // image courante des trois calottes de ciel
    void *splash[2];
    Obj173 *wall;
};
struct CollSphere173 { Vec3f local; float r0, r1; long shape; unsigned long flags; Vec3f world; float r2; };
struct Wall173 {                    // TObjColli, 0xE4
    Obj173 o;
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0xE4 - 0x48];
    CollSphere173 box;
};

}

#endif
