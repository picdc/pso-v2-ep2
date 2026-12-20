// Phase 171 : structures des fenêtres du jeu DC, reprises de ext/ui143/include/ui143.h (preuves TWindowBase.cpp,
// TWindowStatus.cpp). L'outil ne lit que le dossier include/ de la source : d'où cette copie réduite.
#ifndef UI171_H
#define UI171_H

struct WPart {
    unsigned long flags;             // +0x00 (2 : cachée, pas dessinée)
    void **vt;                       // +0x04
    float x, y;                      // +0x08
    float width, height;             // +0x10
};
struct TWin {
    char _pad_0000[0x18];
    void **vt;                       // +0x18 (slot n en vt[2 + n])
    char _pad_001C[0x2C - 0x1C];
    long part_count;                 // +0x2C
    WPart **parts;                   // +0x30
    char _pad_0034[0x48 - 0x34];
    float rect_x, rect_y, rect_w, rect_h;           // +0x48
    char _pad_0058[0x5C - 0x58];
    float depth;                     // +0x5C
};
#define VSLOT(o, n) ((o)->vt[2 + (n)])
struct WinDef {                      // définition de fenêtre (0x20, docs/arch/37-menus.md §5.1)
    float x, y, w, h;
    float priority;
    const void *parts;
    void *open_offset;
    unsigned long flags;
};
#endif
