// Phase 143 (docs/248-interface-gc-1.md) : déclarations communes des sources de ext/ui143/.
// Structures du jeu DC lues dans les preuves (tests/mwshc/units/TWindowBase.cpp, TWindowMessage.cpp,
// TWindowMenu.cpp, TWindowMeseta.cpp, TWindowSimpleStatus.cpp, TWindowStatus.cpp). Les objets du jeu
// sont manipulés par leurs champs et leurs vtables, sans classe C++ : une vtable DC a un en-tête de
// deux mots, le slot n est en vtable + 8 + 4 n (docs/arch/37-menus.md §4.3).
// Les fonctions du jeu sont appelées par leur nom de symbols/functions.csv (this en premier argument,
// comme une méthode). Les lignes @sym ci-dessous valent pour les noms absents ou ambigus.
#ifndef UI143_H
#define UI143_H

extern "C" {

// ---- TObject (0x20 octets) -------------------------------------------------------------------
struct TObj {
    const char *name;                // +0x00
    unsigned short flags;            // +0x04 (1 détruire, 4 pas de run_task, 0x10 pas de rendu)
    unsigned short id;               // +0x06
    TObj *prev, *next, *up, *down;   // +0x08..+0x14
    void **vt;                       // +0x18
    unsigned short task_time;        // +0x1C
    unsigned short size;             // +0x1E
};
typedef void (*Slot)(void *);
#define VSLOT(o, n) (((TObj *)(o))->vt[2 + (n)])

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
TObj *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
extern void *TObject_vtable[];                           // 8C26CAA4
// @sym 8C26CAA4 TObject_vtable

// ---- TWindowBase (0x68) ----------------------------------------------------------------------
struct WPart {
    unsigned long flags;             // +0x00 (2 : cachée, pas dessinée)
    void **vt;                       // +0x04
    float x, y;                      // +0x08
    float width, height;             // +0x10
    char _pad_0018[0x20 - 0x18];
    char *text;                      // +0x20 (partie texte)
    unsigned long color;             // +0x24
};
struct TWin {
    TObj o;
    float priority;                  // +0x20
    long transition_frames;          // +0x24
    float f_0028;                    // +0x28
    long part_count;                 // +0x2C
    WPart **parts;                   // +0x30
    unsigned long window_flags;      // +0x34 (1 ouverte, 2 transition, 4 inversion)
    float target_x, target_y, target_w, target_h;   // +0x38
    float rect_x, rect_y, rect_w, rect_h;           // +0x48
    long rect_anim_frames;           // +0x58
    float depth;                     // +0x5C
    float f_0060;                    // +0x60
    long open_frames;                // +0x64
};
struct WinDef {                      // définition de fenêtre (0x20, docs/arch/37-menus.md §5.1)
    float x, y, w, h;
    float priority;
    const void *parts;
    void *open_offset;
    unsigned long flags;
};
extern TObj *window_root;                                // 8C4F36A0
extern TObj *hud_window_root;                            // 8C4F36A4
void TWindowBase_update_open_close(void *w);             // 8C0DB670
void TWindowBase_animate_rect(void *w);                  // 8C0DB794
void TWindowBase_render(void *w);                        // 8C0DB630
void TWindowBase_close_and_destroy(void *w);             // 8C0DCB58
void TWindowBase_snap_rect(void *w);                     // 8C0DCBB8
void window_parts_update(void *w, void *parts);          // 8C0E1F6C
void window_text_set_string(void *part, const char *s, long mode);   // 8C0E25DC
void window_text_measure(void *part, float width);       // 8C0E268C

// ---- TWindowMessage (0xA0), TWindowMessageQuest ------------------------------------------------
struct TMsg {
    TWin w;
    float half_w, half_h;            // +0x68
    float scale_w, scale_h;          // +0x70
    float shift_x, shift_y;          // +0x78 (shift_y : défilement du texte)
    long first_line;                 // +0x80
    long first_unfinished_line;      // +0x84
    long line_hold_frames;           // +0x88
    float text_cursor_y;             // +0x8C (ordonnée sous la dernière ligne posée)
    void *line_entries;              // +0x90
    float scroll_target_y;           // +0x94
    long current_line;               // +0x98
    long line_capacity;              // +0x9C
};
extern WinDef window_message_def;                        // 8C31C080
// @sym 8C31C080 window_message_def
extern void *TWindowMessageQuest_vtable[];               // 8C2837F8
// @sym 8C2837F8 TWindowMessageQuest_vtable
void window_message_set_layout(float *pos, float *size, long n);   // 8C119A08
TMsg *TWindowMessage_ctor(void *o, unsigned long n);     // 8C119838
long TWindowMessage_set_text_colored(void *w, const char *s, long flags, unsigned long color);  // 8C119B38
void TWindowMessage_drop_scrolled_lines(void *w);        // 8C119D94

// ---- TWindowMenu (0x9C) ------------------------------------------------------------------------
struct TMenu {
    TWin w;
    float half_w, half_h;            // +0x68
    float scale_w, scale_h;          // +0x70
    float scroll_x, scroll_y;        // +0x78
    unsigned short menu_flags;       // +0x80 (2 validé, 4 annulé, 0x10 croix seule, 0x40 gelé, 0x80 sans curseur)
    short item_count;                // +0x82
    short scan_index;                // +0x84
    short item_capacity;             // +0x86
    short cursor;                    // +0x88
    short marked_item;               // +0x8A
    float content_height;            // +0x8C
};
TMenu *TWindowMenu_create(float *pos, long n);           // 8C157008
TMenu *TWindowMenu_create_with_label(float *pos, long n, const char *label);   // 8C156FBC
TMenu *TWindowMenu_create_yes_no(float *pos);            // 8C157050
long TWindowMenu_add_item(void *m, const char *s, long flags, long value);    // 8C157114
void TWindowMenu_confirm(void *m);                       // 8C1578B0
void TWindowMenu_set_cursor(void *m, long i);            // 8C1575B8
long TWindowMenu_get_selected_value(void *m);            // 8C1575D8

// ---- joueur, textes, divers ----------------------------------------------------------------------
extern unsigned long local_slot;                         // 8C428D48
extern char ***language_text;                            // 8C477C80
void *get_player_by_id(long id);                         // 8C021EF8
unsigned long text_get_max_line_width(const char *s);    // 8C04BC38
float text_width_overflow_160(float w);                  // 8C19A604
void TWindowMeseta_counter_init(void *part, unsigned long v);   // 8C0FD128

}
#endif
