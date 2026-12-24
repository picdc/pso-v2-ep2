// @flags -O4 -cw_inline noauto
// Phase 323 (docs/dc/443-quete-q222.md) : opcodes neufs du DC pour q222 « Seat of the Heart » (quête « vr » du GC). Entrées
// F8D7..F8E0 de la table des opcodes 8C3235C8 (libres au DC). Effets relevés dans les gestionnaires GC (adresses seulement) ;
// le code ci-dessous est écrit pour le DC.
//   F8D7 fmuli a f      (GC F90D, 801E8DC0) : flottant R[a] *= f (bits du flottant en ligne).
//   F8D8 call1 n a      (registre empilé connu à l'exécution) : gestionnaire de l'opcode DC n, argument R[a].
//   F8D9 call2 n a b    (idem) : gestionnaire de l'opcode DC n, arguments R[a], R[b].
//   F8DA message a s    (GC 0x50, locuteur dans un registre) : qop_50_message(R[a], s).
//   F8DB bubble a s     (GC F931, 801E7A44) : bulle s du joueur R[a], sans attente (drapeaux 0x0F, comme le GC). Locuteur >= 100
//                       (PNJ de carte) : non porté, rien ne s'affiche (q222 ne nomme que des joueurs 0..3).
//   F8DC run a          (GC F8C9, 801E9ED8) : le joueur R[a+3] court vers x = R[a], z = R[a+2] (6x42).
//   F8DD status a k     (GC F8CC..F8D5, 801E9E40.. -> 8034CE94) : joueur R[a] ; k = 0..5 : bit d'état posé (poison 1, paralysie
//                       2, choc 4, gel 0x20, lenteur 8, confusion 0x10) dans entity_flags, comme le GC (sans minuteur) ;
//                       k = 8 Jellen, 9 Zalure : effet 0x0B, 0x0C de force 20 (sous-commande 6x0C).
//   F8DE lockcam a r    (GC F8D7, 801E9A3C, 8006CE48) : œil = flottants R[r..r+2], cible = joueur R[a] + 19,8 en y. Le GC suit la
//                       cible à chaque image ; ici elle est relue à chaque exécution (le script la répète à chaque image).
//   F8DF freeze e       (GC F8E1 e = 1, F8E2 e = 0 ; 80228FEC, 80229088) : bit 8 (gel) des couches tl_03..tl_07 et tl_particle,
//                       basculé (1) ou effacé (0). tl_01 et tl_02 ne sont pas gelées : tl_01 du DC porte la caméra et les
//                       fenêtres, que le GC range dans des couches à part.
//   F8E0 npc_line c s l (GC F8DC, 801E9740, 8034CE2C) : réplique s du PNJ joueur R[c], texte à l'étiquette l ; s = R[s]. Six au plus
//                       par PNJ, comme le GC. Le DC n'a qu'une table commune (npc_texts, 25 textes de 64 octets) : elle reçoit
//                       aussi le texte, et ext323_say_ai_line dit celui du bon PNJ.
extern "C" {

struct TObj323 { char pad[4]; unsigned short flags; };   // TObject : +4 drapeaux (0x08 gel de couche)

extern long *quest_registers;                            // 8C4EBF08
extern unsigned char *quest_bytecode;                    // 8C4EBF00
extern unsigned long *quest_label_offsets;               // 8C4EBF04
extern unsigned long quest_opcode_table[0x400];          // 8C3235C8 : {décodeur, gestionnaire}
extern char npc_texts[25][64];                           // 8C318298
extern TObj323 *tl_03, *tl_04, *tl_05, *tl_06, *tl_07, *tl_particle;
unsigned char *get_player_by_id(unsigned long id);       // 8C021EF8
void camera_set_fixed_view(float *eye, float *target);   // 8C0A4E4C
void qop_50_message(unsigned long speaker, char *text);  // 8C16D6E8
void *show_message_window(unsigned long id, char *text, unsigned long flags);   // 8C0DDF34
void window_ctrl_set_message_speaker(unsigned short s);  // 8C0DE150
void send_or_dispatch_subcommand(void *cmd);             // 8C036B84
void TNpcPlayer_say_ai_line(unsigned char *npc);         // 8C110680
// @sym 8C4EBF08 quest_registers
// @sym 8C4EBF00 quest_bytecode
// @sym 8C4EBF04 quest_label_offsets
// @sym 8C3235C8 quest_opcode_table
// @sym 8C318298 npc_texts
// @sym 8C45C990 tl_03
// @sym 8C45C994 tl_04
// @sym 8C45C998 tl_05
// @sym 8C45C99C tl_06
// @sym 8C45C9A0 tl_07
// @sym 8C45C9A4 tl_particle
// @sym 8C021EF8 get_player_by_id
// @sym 8C0A4E4C camera_set_fixed_view
// @sym 8C16D6E8 qop_50_message
// @sym 8C0DDF34 show_message_window
// @sym 8C0DE150 window_ctrl_set_message_speaker
// @sym 8C036B84 send_or_dispatch_subcommand
// @sym 8C110680 TNpcPlayer_say_ai_line

#define ENTITY_FLAGS 0x34
#define POS_X 0x3C
#define POS_Y 0x40
#define POS_Z 0x44
#define EYE_Y 19.8f                                      // hauteur visée par la caméra du GC (8006CE48)
#define FREEZE 8
#define LINES 6                                          // répliques par PNJ (table 805446D8 du GC)
#define STATES 0x19
#define TEXT 64

#define AI_STATE 0x28                                    // TNpcPlayer (docs/arch/38 de decomp), lus par 8C110680
#define AI_CTRL 0x7C                                     // -> contrôleur ; +0x94 : son joueur
#define CTRL_PLAYER 0x94
#define ENTITY_ID 0x20

typedef void (*Handler1)(long);
typedef void (*Handler2)(long, long);

struct Line323 { long state; char text[TEXT]; };
static Line323 lines323[4][LINES];                       // state : état + 1, 0 = libre

static long *R(unsigned char r) { return &quest_registers[r]; }
static float *F(unsigned char r) { return (float *)&quest_registers[r]; }
static unsigned long handler(unsigned char op) { return quest_opcode_table[2 * op + 1]; }

void ext323_op_fmuli(unsigned char a, unsigned long bits) { *F(a) = *F(a) * *(float *)&bits; }

void ext323_op_call1(unsigned char op, unsigned char a) { ((Handler1)handler(op))(*R(a)); }

void ext323_op_call2(unsigned char op, unsigned char a, unsigned short b) {
    ((Handler2)handler(op))(*R(a), *R((unsigned char)b));
}

void ext323_op_message(unsigned char a, char *text) { qop_50_message(*R(a), text); }

void ext323_op_bubble(unsigned char a, char *text) {
    long id = *R(a);
    if (id < 100) {
        show_message_window((unsigned short)id, text, 0x0F);
        window_ctrl_set_message_speaker((unsigned short)id);
    }
}

void ext323_op_run(unsigned char a) {
    struct { unsigned char op, size; unsigned short id; float x, z; } c;
    c.id = (unsigned short)*R((unsigned char)(a + 3));
    if (!get_player_by_id(c.id))
        return;
    c.op = 0x42;
    c.size = 3;
    c.x = (float)*R(a);
    c.z = (float)*R((unsigned char)(a + 2));
    send_or_dispatch_subcommand(&c);
}

void ext323_op_status(unsigned char a, unsigned char k) {
    static const unsigned char bit[6] = {1, 2, 4, 0x20, 8, 0x10};
    unsigned short id = (unsigned short)*R(a);
    unsigned char *p = get_player_by_id(id);
    if (!p)
        return;
    if (k < 6) {
        *(unsigned long *)(p + ENTITY_FLAGS) |= bit[k];
    } else if (k == 8 || k == 9) {
        struct { unsigned char op, size; unsigned short id; unsigned long type; float power; } c;
        c.op = 0x0C;
        c.size = 3;
        c.id = id;
        c.type = k + 3;                                  // 0x0B Jellen, 0x0C Zalure
        c.power = 20.0f;
        send_or_dispatch_subcommand(&c);
    }
}

void ext323_op_lockcam(unsigned char a, unsigned char r) {
    unsigned char *p = get_player_by_id((unsigned short)*R(a));
    float eye[3], at[3];
    if (!p)
        return;
    for (long k = 0; k < 3; k++)
        eye[k] = *F((unsigned char)(r + k));
    at[0] = *(float *)(p + POS_X);
    at[1] = *(float *)(p + POS_Y) + EYE_Y;
    at[2] = *(float *)(p + POS_Z);
    camera_set_fixed_view(eye, at);
}

static void layer(TObj323 *t, unsigned char on) {
    if (on)
        t->flags = t->flags ^ FREEZE;
    else
        t->flags = t->flags & ~FREEZE;
}

void ext323_op_freeze(unsigned char on) {
    layer(tl_03, on);
    layer(tl_04, on);
    layer(tl_05, on);
    layer(tl_06, on);
    layer(tl_07, on);
    layer(tl_particle, on);
}

static long same(const char *a, const char *b) {
    for (long k = 0; k < TEXT; k++) {
        if (a[k] != b[k])
            return 0;
        if (!a[k])
            return 1;
    }
    return 1;
}

static void copy(char *d, const char *s) {
    long k = 0;
    for (; k < TEXT - 1 && s[k]; k++)
        d[k] = s[k];
    d[k] = 0;
}

void ext323_op_npc_line(unsigned char c, unsigned char s, unsigned short label) {
    unsigned long who = (unsigned short)*R(c);
    long state = *R(s), k;
    const char *text = (const char *)quest_bytecode + quest_label_offsets[label];
    if (who > 3 || state < 0 || state >= STATES)
        return;
    for (k = 0; k < STATES && !npc_texts[k][0]; k++)
        ;
    if (k == STATES)                                     // table commune vidée (arrivée sur un étage, 8C10BE6C) : on repart
        for (long i = 0; i < 4; i++)
            for (long j = 0; j < LINES; j++)
                lines323[i][j].state = 0;
    for (k = 0; k < LINES; k++) {
        Line323 *l = &lines323[who][k];
        if (!l->state || l->state == state + 1) {
            l->state = state + 1;
            copy(l->text, text);
            copy(npc_texts[state], text);
            return;
        }
    }
}

// Texte de l'état pour ce PNJ : 1 = le sien (out), 0 = la table commune fait foi, -1 = réplique d'un autre PNJ.
static long line_of(unsigned long who, long state, char **out) {
    long ours = 0;
    for (long i = 0; i < 4; i++)
        for (long k = 0; k < LINES; k++)
            if (lines323[i][k].state == state + 1 && same(lines323[i][k].text, npc_texts[state]))
                ours = 1;
    if (!ours)
        return 0;
    if (who < 4)
        for (long k = 0; k < LINES; k++)
            if (lines323[who][k].state == state + 1) {
                *out = lines323[who][k].text;
                return 1;
            }
    return -1;
}

// Appelée par 8C10D7F4 TNpcPlayer_execute_mode (mot 8C10DA00 de son pool) à la place de 8C110680. La fonction d'origine lit
// npc_texts[état] ; le temps de l'appel, on y met la réplique du PNJ (ou rien, si l'état n'a que celle d'un autre). La bulle
// copie le texte.
void ext323_say_ai_line(unsigned char *npc) {
    long state = *(long *)(npc + AI_STATE);
    char keep[TEXT], *text = 0;
    long own = 0;
    if ((unsigned long)state < STATES) {
        unsigned char *p = *(unsigned char **)(*(unsigned char **)(npc + AI_CTRL) + CTRL_PLAYER);
        own = line_of(*(unsigned short *)(p + ENTITY_ID), state, &text);
    }
    if (own) {
        copy(keep, npc_texts[state]);
        if (own > 0)
            copy(npc_texts[state], text);
        else
            npc_texts[state][0] = 0;
    }
    TNpcPlayer_say_ai_line(npc);
    if (own)
        copy(npc_texts[state], keep);
}

}
