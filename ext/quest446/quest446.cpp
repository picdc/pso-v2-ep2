// @flags -O4 -cw_inline noauto
// Phase 446 (docs/dc/607-opcodes-gc.md) : derniers opcodes du GC que des quêtes en ligne emploient et que le DC n'a pas. Entrées F8EA..F8EE de
// la table des opcodes 8C3235C8 (libres au DC). Effets relevés dans les gestionnaires GC (adresses seulement) ; le code est écrit pour le DC.
//   F8EA sincos a b c   (GC F946 c = 0, 801E8D0C ; F947 c = 1, 801E8CC0) : flottant R[a] = sin ou cos de R[b] (65536 = un tour).
//   F8EB restore_tp j   (GC F8E4, 801E9C30 -> 8034CE94 cas 11) : PT = PT max du joueur R[j].
//   F8EC meseta o       (GC F91F, 801E83B8) : R[o] = mésètas du joueur local, -1 sans joueur ; R[o+1] = -1 (coffre : non lu, aucune quête
//                       ne s'en sert).
//   F8ED xbtn_call j l  (GC F914, 801E8A7C) : étiquette lancée par le bouton X, si R[j] est le joueur local.
//   F8EE xbtn_set j m   (GC F915..F918, 801E8A50, 801E8A24, 801E89F8, 801E89CC) : bits du bouton X. 1 : pris par la quête (icône 7) ;
//                       2 : permis (icône claire). m = 1 : |= 1 ; 3 : |= 3 ; 0x13 : &= ~3 ; 0x12 : &= ~2.
//   F8EF image n l      (GC F8EE, 801EBBE8 -> 80198494) : image PVR de n octets à l'étiquette l, pour les panneaux de la ville (objet 0x1A,
//                       TObjSinBoard). Le DC a ce panneau et un chargeur qui lit la VMU (8C22B17C) : mêmes variables, l'image vient du
//                       script. Le jeu la libère en quittant la ville (8C22AFA8).
//   F8F0 keyword d s    (GC F940, 801E74C4 -> 8015AD9C) : R[d] = 1 si le dernier message du joueur local contient le mot s (jusqu'à un saut
//                       de ligne), envoyé il y a moins de 120 images (GC 8015AE60). Même recherche que le capteur de message du DC.
// Le bouton X de la palette (GC 801B40DC, 801AF3B4) : pris par la quête et page 0 de la palette, il ne lance plus l'action du
// joueur ; permis, sur le terrain et sans fenêtre, il crée un fil à l'étiquette. Il ne sert pas non plus aux enchaînements.
// L'état tombe avec la quête (quest_data nul).
extern "C" {

extern long *quest_registers;                            // 8C4EBF08
extern void *quest_data;                                 // 8C4EC020
extern unsigned long local_slot;                         // 8C428D48
unsigned char *get_player_by_id(unsigned long id);       // 8C021EF8
float njSin(long angle);                                 // 8C38BA4C
float njCos(long angle);                                 // 8C399094
void *TQuestThread_create(long label);                   // 8C1739D4
long local_player_has_window_lock(void);                 // 8C026508
long TObjPlayer_is_in_field(unsigned char *p);           // 8C02A980
long player_execute_palette_slot(unsigned char *p, long slot, void *target);   // 8C028860
long player_palette_slot_is_disabled(unsigned char *p, long slot);             // 8C0261F8
unsigned short player_palette_get_active_type(unsigned char *p, long slot);    // 8C025FE8
void TWindowActionPalette_update_slot(void *w, unsigned long k, unsigned short type, unsigned short id);   // 8C103C3C
// @sym 8C4EBF08 quest_registers
// @sym 8C4EC020 quest_data
// @sym 8C428D48 local_slot
// @sym 8C021EF8 get_player_by_id
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C1739D4 TQuestThread_create
// @sym 8C026508 local_player_has_window_lock
// @sym 8C02A980 TObjPlayer_is_in_field
// @sym 8C028860 player_execute_palette_slot
// @sym 8C0261F8 player_palette_slot_is_disabled
// @sym 8C025FE8 player_palette_get_active_type
// @sym 8C103C3C TWindowActionPalette_update_slot

#define MAX_TP 0x19A
#define TP 0x332
#define STATS 0x184
#define MESETA 0x20
#define PALETTE_PAGE 0x4C0                               // premier mot de action_palette : 0, ou 1 quand R est tenu
#define X_SLOT 2
#define TAKEN 1
#define ALLOWED 2

extern unsigned char *quest_bytecode;                    // 8C4EBF00
extern unsigned long *quest_label_offsets;               // 8C4EBF04
extern void *sin_board_texture;                          // 8C516DA0
extern unsigned long sin_board_texname[3];               // 8C516DA4
extern unsigned long sin_board_texlist[2];               // 8C516DB0
extern unsigned long sin_board_texinfo[11];              // 8C516DB8
void *get_current_map_area(void);                        // 8C032B10
void *syMalloc_wrap_8C011E9C(unsigned long n);                    // 8C011E9C
void *memcpy(void *d, const void *s, unsigned long n);   // 8C12BB60
void njSetTextureInfo(void *info, void *tex, long type, long w, long h);              // 8C38B8E8
void njSetTextureName(void *name, void *info, unsigned long index, unsigned long attr);   // 8C38B8F6
void psoLoadTexture_if_set(void *list);                  // 8C033C4C
// @sym 8C4EBF00 quest_bytecode
// @sym 8C4EBF04 quest_label_offsets
// @sym 8C516DA0 sin_board_texture
// @sym 8C516DA4 sin_board_texname
// @sym 8C516DB0 sin_board_texlist
// @sym 8C516DB8 sin_board_texinfo
// @sym 8C032B10 get_current_map_area
// @sym 8C011E9C syMalloc_wrap_8C011E9C
// @sym 8C12BB60 memcpy
// @sym 8C38B8E8 njSetTextureInfo
// @sym 8C38B8F6 njSetTextureName
// @sym 8C033C4C psoLoadTexture_if_set

extern unsigned long frame_counter;                      // 8C428D44
extern long language;                                    // 8C477C88
long chat_find_keyword_in_text(char *text, char *keys, long lang);   // 8C206FF4 : clés de 32 octets, la dernière vide
void chat_send_check_sensors(char *text);                // 8C172FB4
// @sym 8C428D44 frame_counter
// @sym 8C477C88 language
// @sym 8C206FF4 chat_find_keyword_in_text
// @sym 8C172FB4 chat_send_check_sensors

void *TParticleCtrl_spawn_counted_flags(void *pos, long kind, long delay, long limit, unsigned short flags);   // 8C0A809C
// @sym 8C0A809C TParticleCtrl_spawn_counted_flags

#define CHAT_FRAMES 120
static char chat446[200];                                // la recherche recopie le texte dans 256 octets de pile
static unsigned long chat446_frame;
static unsigned long bits446;
static long label446;

static long *R(unsigned char r) { return &quest_registers[r]; }

void ext446_op_sincos(unsigned char a, unsigned char b, unsigned short c) {
    long x = *R(b);
    *(float *)R(a) = c ? njCos(x) : njSin(x);
}

// r..r+2 : position (flottants), r+3 : genre, r+4 : nombre d'émissions (flottant) ; drapeau 0x40 comme au GC (801F0EE8)
void ext446_op_fparticle(unsigned char r) {
    TParticleCtrl_spawn_counted_flags(R(r), (short)*R((unsigned char)(r + 3)), 0, (long)*(float *)R((unsigned char)(r + 4)), 0x40);
}

void ext446_op_restore_tp(unsigned char j) {
    unsigned char *p = get_player_by_id((unsigned short)*R(j));
    if (p)
        *(short *)(p + TP) = *(short *)(p + MAX_TP);
}

void ext446_op_meseta(unsigned char o) {
    unsigned char *p = get_player_by_id(local_slot);
    *R(o) = p ? *(long *)(*(unsigned char **)(p + STATS) + MESETA) : -1;
    *R((unsigned char)(o + 1)) = -1;
}

void ext446_op_xcall(unsigned char j, unsigned long l) {
    if (*R(j) == (long)local_slot)
        label446 = l;
}

void ext446_op_xset(unsigned char j, unsigned long m) {
    if (*R(j) != (long)local_slot)
        return;
    if (m & 0x10)
        bits446 &= ~(m & 3);
    else
        bits446 |= m;
}

void ext446_op_image(unsigned long n, unsigned long l) {
    if (get_current_map_area() || sin_board_texture)
        return;
    void *t = syMalloc_wrap_8C011E9C(n);
    if (!t)
        return;
    memcpy(t, quest_bytecode + quest_label_offsets[l], n);
    sin_board_texture = t;
    sin_board_texlist[0] = (unsigned long)sin_board_texname;
    sin_board_texlist[1] = 1;
    njSetTextureInfo(sin_board_texinfo, t, 0, 0, 0);
    njSetTextureName(sin_board_texname, sin_board_texinfo, 0, 0x40000000);
    psoLoadTexture_if_set(sin_board_texlist);
}

// chat_send_text : seul appelant de chat_send_check_sensors
void ext446_chat(char *text) {
    int i;
    for (i = 0; i < 199 && text[i]; i++)
        chat446[i] = text[i];
    chat446[i] = 0;
    chat446_frame = frame_counter;
    chat_send_check_sensors(text);
}

void ext446_op_keyword(unsigned char d, char *s) {
    char key[64];
    int i;
    for (i = 0; i < 64; i++)
        key[i] = 0;
    for (i = 0; i < 31 && s[i] && s[i] != '\n' && s[i] != '\v'; i++)
        key[i] = s[i];
    *R(d) = chat446[0] && frame_counter - chat446_frame < CHAT_FRAMES && chat_find_keyword_in_text(chat446, key, language) >= 0;
}

static long taken(unsigned char *p) {
    if (!quest_data)
        bits446 = 0;
    return (bits446 & TAKEN) && *(long *)(p + PALETTE_PAGE) == 0;
}

// player_handle_palette_buttons : seul appelant, joueur local
long ext446_execute(unsigned char *p, long slot, void *target) {
    if (slot != X_SLOT || !taken(p))
        return player_execute_palette_slot(p, slot, target);
    if ((bits446 & ALLOWED) && !local_player_has_window_lock() && TObjPlayer_is_in_field(p))
        TQuestThread_create(label446);
    return 0;
}

// TWindowActionPalette_update_slot : 1 = icône claire (comme le jeu)
long ext446_lit(unsigned char *p, long slot) {
    if (slot != X_SLOT || !taken(p))
        return player_palette_slot_is_disabled(p, slot);
    return (bits446 & ALLOWED) != 0;
}

// enchaînement d'attaques : X pris ne compte pas comme une attaque
unsigned short ext446_type(unsigned char *p, long slot) {
    return slot == X_SLOT && taken(p) ? 0 : player_palette_get_active_type(p, slot);
}

// TWindowActionPalette_run_task : case 1 de la fenêtre = bouton X
void ext446_icon(void *w, unsigned long k, unsigned short type, unsigned short id) {
    unsigned char *p = get_player_by_id(local_slot);
    if (k == 1 && p && taken(p))
        type = id = 7;
    TWindowActionPalette_update_slot(w, k, type, id);
}

}
