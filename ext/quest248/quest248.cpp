// @flags -O4
// Phase 248 (docs/dc/363-quete-q201-traduction.md) : opcodes neufs du DC pour q201 « Dream Messenger » (Côte de nuit).
// Entrées F8BD..F8C3 de la table des opcodes 8C3235C8 (libres au DC). Effets relevés dans les gestionnaires GC (adresses) :
//   F8BD push r     (GC 0x42, 801F2290) : empile R[r] ;        F8BE pop r (GC 0x43, 801F2258) : R[r] = dépile.
//   F8BF ftoi a b   (GC F902, 801E8EF8) : R[a] = (long) flottant R[b].
//   F8C0 fadd a b   (GC F908, 801E8EC4) : flottant R[a] += flottant R[b].
//   F8C1 faddi a v  (GC F909, 801E8E90) : flottant R[a] += v (bits du flottant en ligne).
//   F8C2 fsubi a v  (GC F90B, 801E8E28) : flottant R[a] -= v.
//   F8C3 players r  (GC F928, 801E7DDC) : R[r..r+3] = 1 si le joueur 0..3 existe, sinon 0.
//   F8C4 p_dead r q (GC 0x6A, joueur empilé depuis un registre) : qop_6A_p_dead(r, R[q]) ; au DC l'identifiant est en ligne.
// La pile : 16 mots ; au-delà, l'empilement est ignoré et le dépilement rend 0 (le GC n'a pas de garde non plus).
extern "C" {

extern long *quest_registers;                            // 8C4EBF08
void *get_player_by_id(unsigned long id);                // 8C021EF8
void qop_6A_p_dead(unsigned long r, unsigned long id);
// @sym 8C4EBF08 quest_registers

static long stack248[16];
static long depth248;

static float *freg(unsigned char r) { return (float *)&quest_registers[r]; }

void ext248_op_push(unsigned char r) {
    if (depth248 < 16)
        stack248[depth248++] = quest_registers[r];
}

void ext248_op_pop(unsigned char r) {
    quest_registers[r] = depth248 > 0 ? stack248[--depth248] : 0;
}

void ext248_op_ftoi(unsigned char a, unsigned char b) {
    quest_registers[a] = (long)*freg(b);
}

void ext248_op_fadd(unsigned char a, unsigned char b) {
    *freg(a) = *freg(a) + *freg(b);
}

void ext248_op_faddi(unsigned char a, unsigned long v) {
    *freg(a) = *freg(a) + *(float *)&v;
}

void ext248_op_fsubi(unsigned char a, unsigned long v) {
    *freg(a) = *freg(a) - *(float *)&v;
}

void ext248_op_p_dead_reg(unsigned char r, unsigned char q) {
    qop_6A_p_dead(r, quest_registers[q]);
}

void ext248_op_players(unsigned char r) {
    for (long k = 0; k < 4; k++)
        quest_registers[(unsigned char)(r + k)] = get_player_by_id(k) != 0;
}

}
