// @unit eq434
// @flags -O4
// Phase 434 (docs/dc/554-megid.md) : règle GC 41, Megid d'un joueur arrêtée par la première cible touchée (GC 80234D28). Hors ligne.
//   Elle traverse encore avec un gain de Megid : DARK BRIDGE, DEMONIC FORK (eq273.cpp) ou la classe FOnewearl (GC 804C4EA0).
//   Ver.2 8C0B59A4 : elle traverse toujours, une fois par cible.
#include "include/regles.h"

struct Object434 {
    char _pad_0000[0x20];
    unsigned short id;               // +0x20
    char _pad_0022[0x308 - 0x22];
    short kind;                      // +0x308 ; 3 : PNJ allié, que Megid ne touche pas
};
struct Megid434 {
    long _0000;
    unsigned short flags;            // +0x04 ; bit 0 : à détruire
    char _pad_0006[0x20 - 0x06];
    Object434 *owner;                // +0x20
    char _pad_0024[0xD0 - 0x24];
    unsigned short owner_id;         // +0xD0
    char _pad_00D2[0x190 - 0xD2];
    long hit_count;                  // +0x190
};
extern "C" {
long is_sequence_online(void);
void TTecMegid_on_hit_target(Megid434 *t, Object434 *p);     // 8C0B59A4
float ext273_weapon_gain(Object434 *p, long tech);           // eq273.cpp
long ext433_class_bonus(Object434 *p, long tech);            // eq433.cpp
}

extern "C" void ext434_megid_hit(Megid434 *t, Object434 *p) {
    long n = t->hit_count;
    TTecMegid_on_hit_target(t, p);
    if (!regle(41) || is_sequence_online())
        return;
    if (t->hit_count == n || t->owner_id >= 12 || (p->id < 4 && p->kind == 3))
        return;
    if (ext273_weapon_gain(t->owner, 18) == 0.0f && !ext433_class_bonus(t->owner, 18))
        t->flags |= 1;
}
