// @unit eq435
// @flags -O4
// Phase 435 (docs/dc/555-techniques-interdites.md) : règle GC 43, techniques interdites à une classe, même déjà apprises
//   (GC 804C4E70, même table que les disques : eq272.cpp). Hors ligne.
//   get_technique_level 8C252C54 n'est pas détournée : TItemProUnit relit ce niveau pour le réécrire dans la fiche, et y perdrait
//   les techniques apprises. Seules trois lectures passent par ici : palette d'action (8C1ACC6C), curseur (8C0DAFF4) et condition de
//   lancer (8C1ECE98). -1 y veut dire « pas apprise ». La fiche ne change pas.
#include "include/regles.h"

struct Object435 {
    char _pad_0000[0x20];
    unsigned short id;               // +0x20
    char _pad_0022[0x308 - 0x22];
    short kind;                      // +0x308 ; 3 : PNJ allié
};
extern "C" {
long is_sequence_online(void);
signed char get_technique_level(void *techs, short tech);        // 8C252C54
long ext272_refused(Object435 *p, long tech, long level);        // eq272.cpp
}
// @sym 8C252C54 get_technique_level

// techs : toujours le +0x3BC d'un joueur, aux trois endroits.
extern "C" signed char ext435_technique_level(char *techs, short tech) {
    Object435 *p = (Object435 *)(techs - 0x3BC);
    if (regle(43) && !is_sequence_online() && p->id < 4 && p->kind != 3 && ext272_refused(p, tech, 0))
        return -1;
    return get_technique_level(techs, tech);
}
