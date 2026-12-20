// Phase 172 (docs/dc/285-decor-arene-gryphon.md) : déclarations de arena172.cpp. L'interface avec le boss (Arena168,
// entrées de particules) est celle de ext/enemy168/include/enemy168.h, recopiée ici car une source ne lit que son dossier.
#ifndef ARENA172_H
#define ARENA172_H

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
struct BmlDesc172 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

struct AttackDesc168 { long type; float power; float radius; float push; unsigned long flags; };
struct Arena168 {
    void (*push)(Vec3f *at, AttackDesc168 *d);
    void (*pillars)(Vec3f *at, AttackDesc168 *d);
    void (*pillar_demo)(void);
};
extern Arena168 ext168_arena;
const unsigned long *ext168_ptcl(void);   // entrées GC 0x200..0x225, 38 mots chacune ; 0 : absentes (phase 192)

struct Obj172 {                     // TObject, 0x20
    const char *name;
    unsigned short flags;           // bit 0 : à détruire
    char _pad_0006[0x18 - 0x06];
    void **vt;
    unsigned short task_time, size;
};
#define PIECES 16                   // débris d'un pilier : 14
struct Pillar172 {
    Obj172 o;
    long state;                     // 0 debout, 1 tombe, 2 dernières fumées, 3 socle seul
    float frame, speed;
    long wait, slot, pieces;
    Vec3f pos;
    CnkObject *top, *base;
    NjMotion *top_motion, *base_motion;
    void *smoke[2][PIECES];
};

}

#endif
