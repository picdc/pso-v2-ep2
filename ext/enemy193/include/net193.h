// Phase 368 (docs/dc/566) : Olga Flow à deux en ligne. enemy193a et enemy193b y ont un lien.
// Un seul paquet du jeu, 6x19 (16 octets) : sub, taille, identifiant du contrôleur, sorte, 11 octets de contenu.
#ifndef NET193_H
#define NET193_H

extern "C" {

enum { NET_STATE = 0, NET_FORM1 = 1, NET_FORM2 = 2, NET_ROCKS = 3, NET_MINES = 4 };
#define NET_BODY 11                                       // octets de contenu
struct NetBits { unsigned char b[NET_BODY]; long at; };   // champs de n bits, l'un après l'autre

// plot193.cpp
long ext193_online(void);
long ext193_leads(void);                                  // cette console mène le combat (toujours vrai hors ligne)
long ext193_child_at(void *plot, long n);                 // prochain identifiant d'enfant ; n > 0 le change
void ext193_net_send(long kind, void *form, const NetBits *c);    // form : ses points partent avant l'action (0 : non)
// formes
void ext193a_net(void *form, NetBits *c);
void ext193b_net(void *form, long kind, NetBits *c);
void ext193a_repeat(void *form);                          // redit l'action en cours, pour celui qui vient d'arriver
void ext193a_joined(void *form);                          // formes créées en plein combat, points déjà posés
void ext193b_joined(void *form);

static void net_clear(NetBits *c) {
    for (long i = 0; i < NET_BODY; i++)
        c->b[i] = 0;
    c->at = 0;
}
static void net_put(NetBits *c, long v, long n) {
    for (long i = 0; i < n; i++, c->at++)
        if (v >> i & 1)
            c->b[c->at >> 3] |= (unsigned char)(1 << (c->at & 7));
}
static long net_get(NetBits *c, long n) {
    long v = 0;
    for (long i = 0; i < n; i++, c->at++)
        v |= (long)(c->b[c->at >> 3] >> (c->at & 7) & 1) << i;
    return v;
}
static long net_signed(NetBits *c, long n) {
    long v = net_get(c, n), top = 1L << (n - 1);
    return (v ^ top) - top;
}
static float net_round(float v) {                          // la place envoyée, prise aussi par celui qui mène
    return v > 511.0f || v < -511.0f ? v : (float)(long)(v < 0.0f ? v - 0.5f : v + 0.5f);
}
static long net_clamp(float v, long top) {
    long k = (long)(v < 0.0f ? v - 0.5f : v + 0.5f);
    return k > top ? top : k < -top ? -top : k;
}

}

#endif
