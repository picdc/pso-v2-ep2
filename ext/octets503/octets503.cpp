// @flags -O4
// Phase 503 (docs/dc/649-garde-fous-alignement.md) : accès octet par octet, sûrs à toute adresse. Règle : include/octets.h.
// Hors ligne exprès : une copie en ligne coûte 52 octets par lecture de 32 bits.
#include "include/octets.h"

extern "C" {

unsigned long ext_rd16(const void *p) {
    const unsigned char *b = (const unsigned char *)p;
    return b[0] | ((unsigned long)b[1] << 8);
}

unsigned long ext_rd32(const void *p) {
    const unsigned char *b = (const unsigned char *)p;
    return b[0] | ((unsigned long)b[1] << 8) | ((unsigned long)b[2] << 16) | ((unsigned long)b[3] << 24);
}

void ext_wr16(void *p, unsigned long v) {
    unsigned char *b = (unsigned char *)p;
    b[0] = (unsigned char)v;
    b[1] = (unsigned char)(v >> 8);
}

void ext_wr32(void *p, unsigned long v) {
    unsigned char *b = (unsigned char *)p;
    b[0] = (unsigned char)v;
    b[1] = (unsigned char)(v >> 8);
    b[2] = (unsigned char)(v >> 16);
    b[3] = (unsigned char)(v >> 24);
}

}
