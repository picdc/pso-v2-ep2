// @flags -O4 -cw_inline noauto
// Phase 248 (docs/dc/363-quete-q201-traduction.md) : opcodes neufs du DC pour q201 « Dream Messenger » (Côte de nuit).
// Entrées F8BD..F8C3 de la table des opcodes 8C3235C8 (libres au DC). Effets relevés dans les gestionnaires GC (adresses) :
//   F8BD push r     (GC 0x42, 801F2290) : empile R[r] ;        F8BE pop r (GC 0x43, 801F2258) : R[r] = dépile.
//   F8BF ftoi a b   (GC F902, 801E8EF8) : R[a] = (long) flottant R[b].
//   F8C0 fadd a b   (GC F908, 801E8EC4) : flottant R[a] += flottant R[b].
//   F8C1 faddi a v  (GC F909, 801E8E90) : flottant R[a] += v (bits du flottant en ligne).
//   F8C2 fsubi a v  (GC F90B, 801E8E28) : flottant R[a] -= v.
//   F8C3 players r  (GC F928, 801E7DDC) : R[r..r+3] = 1 si le joueur 0..3 existe, sinon 0. Phase 381 : si R[r] vaut HUMANS à l'appel
//                     (posé par quest216 dans les seules boucles d'attente), un PNJ (type 3) compte pour absent : il ne répond jamais.
//   F8C4 p_dead r q (GC 0x6A, joueur empilé depuis un registre) : qop_6A_p_dead(r, R[q]) ; au DC l'identifiant est en ligne.
//   F8E8 path a o l (GC F8DB, 801E98B0 -> 8034CB84, phase 305, doc 425) : point d'un trajet. Table à l'étiquette l : points {x, y, z,
//                     longueur du segment suivant}. R[a] = nombre de points, flottants R[a+1] = vitesse, R[a+2] = temps, R[a+3] =
//                     boucle. Flottants R[o..o+2] = point ; R[o+3] = 1 une fois au bout (sans boucle), sinon 0.
// La pile : 16 mots ; au-delà, l'empilement est ignoré et le dépilement rend 0 (le GC n'a pas de garde non plus).
extern "C" {

extern long *quest_registers;                            // 8C4EBF08
extern unsigned char *quest_bytecode;                    // 8C4EBF00
extern unsigned long *quest_label_offsets;               // 8C4EBF04
void *get_player_by_id(unsigned long id);                // 8C021EF8
void qop_6A_p_dead(unsigned long r, unsigned long id);
// @sym 8C4EBF08 quest_registers
// @sym 8C4EBF00 quest_bytecode
// @sym 8C4EBF04 quest_label_offsets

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

#define HUMANS 0x504E4A                                   // = quest216.HUMANS
#define PLAYER_TYPE(p) (*(short *)((char *)(p) + 0x308))  // 1 local, 2 distant, 3 PNJ de cette console

void ext248_op_players(unsigned char r) {
    long humans = quest_registers[r] == HUMANS;
    for (long k = 0; k < 4; k++) {
        void *p = get_player_by_id(k);
        quest_registers[(unsigned char)(r + k)] = p && !(humans && PLAYER_TYPE(p) == 3);
    }
}

// Mot d'une table du script : le bloc de données n'est pas aligné au DC (lecture par octets).
static float path_word(unsigned char *table, long i) {
    unsigned char *p = table + 4 * i;
    unsigned long v = p[0] | p[1] << 8 | (unsigned long)p[2] << 16 | (unsigned long)p[3] << 24;
    return *(float *)&v;
}

void ext248_op_path(unsigned char a, unsigned char o, unsigned long label) {
    unsigned char *t = quest_bytecode + quest_label_offsets[(unsigned short)label];
    long n = quest_registers[a], loop = quest_registers[(unsigned char)(a + 3)], k, i, j, laps, whole;
    float total = 0.0f, dist, len;
    long *end = &quest_registers[(unsigned char)(o + 3)];
    *end = 0;
    if (n < 2)
        return;
    for (k = 0; k < n; k++)
        total += path_word(t, 4 * k + 3);
    whole = (long)(loop ? total : total - path_word(t, 4 * n - 1));
    if (whole <= 0)
        return;
    dist = *freg((unsigned char)(a + 1)) * (float)(long)*freg((unsigned char)(a + 2));
    laps = (long)dist / whole;
    if (!loop && laps) {
        for (k = 0; k < 3; k++)
            *freg((unsigned char)(o + k)) = path_word(t, 4 * (n - 1) + k);
        *end = 1;
        return;
    }
    dist -= (float)laps * total;
    for (i = 0; i < n - 1; i++) {
        len = path_word(t, 4 * i + 3);
        if (dist <= len)
            break;
        dist -= len;
    }
    j = i == n - 1 ? 0 : i + 1;
    len = path_word(t, 4 * i + 3);
    for (k = 0; k < 3; k++) {
        float from = path_word(t, 4 * i + k);
        *freg((unsigned char)(o + k)) = len > 0.0f ? from + (path_word(t, 4 * j + k) - from) * dist / len : from;
    }
}

}
