// Phase 152 (docs/dc/255-zone-ep2-1.md) : champs DC de l'ennemi lus par zone152.cpp (mêmes déplacements que
// ext/enemy145/include/enemy145.h : TObjEnePackBase, preuve TObjEnePackBase_8C0E3A94.cpp).
#ifndef ZONE152_H
#define ZONE152_H

extern "C" {

struct Vec3f { float x, y, z; };
struct Ene152 {
    char _pad_0000[0x18];
    void **vt;                      // +0x018
    char _pad_001C[0x3C - 0x1C];
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x30A - 0x48];
    short phase;                    // +0x30A
};

}

#endif
