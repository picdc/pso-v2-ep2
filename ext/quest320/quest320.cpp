// @flags -O4 -cw_inline noauto
// Phases 320 à 322 (docs/dc/440-q216.md, 441-q239.md, 442-q494.md) : opcodes neufs du DC pour q216, q239 et q494 (Côte de nuit,
// quêtes « events » et « vr » du GC). Entrées F8C5..F8D6 de la table des opcodes 8C3235C8 (libres au DC). Effets relevés
// dans les gestionnaires GC (adresses seulement) ; le code ci-dessous est écrit pour le DC.
//   F8C5 modi r v      (GC 0x27, 801F278C) : R[r] = R[r] % v, non signé.
//   F8C6 pushm r n     (GC 0x44, 801F2204) : empile R[r..r+n-1] ;  F8C7 popm r n (GC 0x45, 801F21B0) : dépile dans R[r+n-1..r].
//                      Pile propre (64 mots) : ces quêtes n'emploient pas 0x42/0x43 (pile de ext/quest248). Sert aussi à
//                      va_call quand le script n'a pas de registres libres (q494 : sauvegarde de r1..rn, comme le GC).
//   F8C8 itof a b      (GC F901, 801E8F24) : flottant R[a] = (float) R[b].
//   F8C9 fsub, F8CA fmul, F8CB fdiv a b (GC F90A, F90C, F90E) : flottant R[a] op= flottant R[b].
//   F8CC item_count r o (GC F911, 801E8B0C) : R[o] = nombre d'objets R[r+1..r+3] (octets 0..2) du joueur R[r]
//                      (TPlyItem_count_matching_items : pile pour un outil, nombre d'objets sinon) ; R[o] inchangé sans joueur.
//   F8CD level j o     (GC F920, 801E8338) : R[o] = niveau + 1 du joueur R[j] (PlayerStats +0x18), -1 sans joueur.
//   F8CE section j o   (GC F921, 801E8298) : R[o] = section ID du joueur R[j] (octet +0x814, avant la classe +0x815), -1.
//   F8CF hp_tp j o     (GC F922, 801E81A0) : R[o..o+3] = PV max, PV, PT max, PT du joueur R[j] ; -1 sans joueur.
//   F8D0 detect r o    (GC F924, 801E7FF8) : R[o+k] = 1 si le joueur k (0..3) est à moins de R[r+2] du point (R[r], R[r+1])
//                      dans le plan x z ; sinon 0.
//   F8D1 invincible j e (GC F8CA, 801E9EA0) : joueur R[j] invincible si R[e] (minuteur +0x5C8 au maximum), sinon minuteur 0.
//   F8D2 damage j n    (GC F938, 801E87D8) : PV du joueur R[j] -= R[n], borné à 0 (le jeu traite la mort à PV <= 0).
//   F8D3 restore_hp j  (GC F8E3, 801E9C60 -> 8034CE94 cas 10) : PV = PV max.
//   F8D4 fcam r m      (GC F8D6 fleti_fixed_camera) : caméra fixe, œil R[r..r+2], cible R[r+3..r+5] ; bit k de m : R[r+k] tient
//                      les bits d'un flottant, sinon un entier (comme F1). 8C0A4E4C camera_set_fixed_view.
//   F8D5 meseta j n    (GC 0xB0, joueur et somme dans des registres) : qop_B0_pl_add_meseta(R[j], R[n]).
//   F8D6 room j r      (GC F923, joueur dans un registre) : comme F8BC (ext/zone216) avec l'identifiant R[j].
extern "C" {

extern long *quest_registers;                            // 8C4EBF08
extern unsigned long current_floor;                      // 8C45C904
unsigned char *get_player_by_id(unsigned long id);       // 8C021EF8
long TPlyItem_count_matching_items(void *items, void *data);   // 8C16A950
void camera_set_fixed_view(float *eye, float *target);   // 8C0A4E4C
void qop_B0_pl_add_meseta(unsigned long id, unsigned long amount);   // 8C16F3D4
long player_find_room_id(unsigned short id);             // 8C032A2C
// @sym 8C4EBF08 quest_registers
// @sym 8C45C904 current_floor
// @sym 8C021EF8 get_player_by_id
// @sym 8C16A950 TPlyItem_count_matching_items
// @sym 8C0A4E4C camera_set_fixed_view
// @sym 8C16F3D4 qop_B0_pl_add_meseta
// @sym 8C032A2C player_find_room_id

#define MAX_HP 0x198
#define MAX_TP 0x19A
#define HP 0x330
#define TP 0x332
#define LEVEL 0xC18                                      // PlayerStats (+0xC00) +0x18, 0 pour le niveau 1
#define SECTION 0x814
#define POS_X 0x3C
#define POS_Z 0x44
#define INVINCIBLE 0x5C8
#define ITEMS 0xBC8
#define STACK 64

static long stack320[STACK];
static long depth320;

static long *R(unsigned char r) { return &quest_registers[r]; }
static float *F(unsigned char r) { return (float *)&quest_registers[r]; }
static short *s16(unsigned char *p, long off) { return (short *)(p + off); }
static unsigned char *player(unsigned char r) { return get_player_by_id((unsigned short)*R(r)); }

void ext320_op_modi(unsigned char r, unsigned long v) {
    if (v)
        *R(r) = (unsigned long)*R(r) % v;
}

void ext320_op_pushm(unsigned char r, unsigned long n) {
    for (unsigned long k = 0; k < n; k++)
        if (depth320 < STACK)
            stack320[depth320++] = *R((unsigned char)(r + k));
}

void ext320_op_popm(unsigned char r, unsigned long n) {
    while (n--)
        *R((unsigned char)(r + n)) = depth320 > 0 ? stack320[--depth320] : 0;
}

void ext320_op_itof(unsigned char a, unsigned char b) { *F(a) = (float)*R(b); }
void ext320_op_fsub(unsigned char a, unsigned char b) { *F(a) = *F(a) - *F(b); }
void ext320_op_fmul(unsigned char a, unsigned char b) { *F(a) = *F(a) * *F(b); }
void ext320_op_fdiv(unsigned char a, unsigned char b) { *F(a) = *F(a) / *F(b); }

void ext320_op_item_count(unsigned char r, unsigned char o) {
    unsigned char *p = player(r);
    unsigned char data[0x14];
    if (!p)
        return;
    for (long k = 0; k < 0x14; k++)
        data[k] = 0;
    for (long k = 0; k < 3; k++)
        data[k] = (unsigned char)*R((unsigned char)(r + 1 + k));
    *R(o) = TPlyItem_count_matching_items(*(void **)(p + ITEMS), data);
}

void ext320_op_level(unsigned char j, unsigned char o) {
    unsigned char *p = player(j);
    *R(o) = p ? *(long *)(p + LEVEL) + 1 : -1;
}

void ext320_op_section(unsigned char j, unsigned char o) {
    unsigned char *p = player(j);
    *R(o) = p ? (long)(signed char)p[SECTION] : -1;
}

void ext320_op_hp_tp(unsigned char j, unsigned char o) {
    unsigned char *p = player(j);
    static const short at[4] = {MAX_HP, HP, MAX_TP, TP};
    for (long k = 0; k < 4; k++)
        *R((unsigned char)(o + k)) = p ? *s16(p, at[k]) : -1;
}

void ext320_op_detect(unsigned char r, unsigned char o) {
    float x = (float)*R(r), z = (float)*R((unsigned char)(r + 1)), d = (float)*R((unsigned char)(r + 2));
    for (long k = 0; k < 4; k++) {
        unsigned char *p = get_player_by_id(k);
        long in = 0;
        if (p) {
            float dx = *(float *)(p + POS_X) - x, dz = *(float *)(p + POS_Z) - z;
            in = dx * dx + dz * dz < d * d;
        }
        *R((unsigned char)(o + k)) = in;
    }
}

void ext320_op_invincible(unsigned char j, unsigned char e) {
    unsigned char *p = player(j);
    if (p)
        *(long *)(p + INVINCIBLE) = *R(e) ? 0x3FFFFFFF : 0;
}

void ext320_op_damage(unsigned char j, unsigned char n) {
    unsigned char *p = player(j);
    if (p) {
        long hp = *s16(p, HP) - *R(n);
        *s16(p, HP) = (short)(hp < 0 ? 0 : hp);
    }
}

void ext320_op_restore_hp(unsigned char j) {
    unsigned char *p = player(j);
    if (p)
        *s16(p, HP) = *s16(p, MAX_HP);
}

void ext320_op_fixed_camera(unsigned char r, unsigned char m) {
    float v[6];
    for (long k = 0; k < 6; k++)
        v[k] = (m >> k) & 1 ? *F((unsigned char)(r + k)) : (float)*R((unsigned char)(r + k));
    camera_set_fixed_view(v, v + 3);
}

void ext320_op_add_meseta(unsigned char j, unsigned char n) {
    qop_B0_pl_add_meseta(*R(j), *R(n));
}

void ext320_op_player_room(unsigned char j, unsigned char r) {
    *R(r) = current_floor;
    *R((unsigned char)(r + 1)) = player_find_room_id((unsigned short)*R(j));
}

}
