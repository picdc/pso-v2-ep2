// Phase 143, I2 (docs/248-interface-gc-1.md §3) : trois classes de fenêtres de PSO Ep1&2 GC, réécrites pour
// le DC d'après leur logique (aucun code GC recopié), sur les classes DC prouvées.
//
// TWindowMessageScroll (GC vtable 804F2E98, fille de TWindowMessageQuest) : message qui défile seul vers le
//   haut à vitesse fixe ; un drapeau fourni par l'appelant passe à 1 quand tout le texte est sorti.
//   Sur GC, seul un opcode de script de quête (entrée 0x234 de la table 804C6E78) la crée.
// TWindowMessageYesNo (GC vtable 804DDFD0, fille de TObject) : une question (menu d'une ligne, gelé, sans
//   curseur, largeur imposée) et un menu Oui/Non posé sous son coin droit ; la tâche valide la question
//   quand la réponse est donnée. Sur GC : défi, symbol chat, échange.
// TWindowCost (GC vtable 804E8438, fille de TWindowMeseta) : la fenêtre de meseta qui montre un prix posé
//   par l'appelant au lieu du solde. Sur GC : boutiques, à partir de trois joueurs en écran partagé.
// Ces classes n'ont pas d'appelant dans le jeu DC : demo.cpp et cost_shop.cpp les branchent.
// @flags -O4
#include "include/ui143.h"

extern "C" {
void TWindowMessageQuest_dtor(void *o, short del);       // 8C217C84
void TWindowMessageQuest_render(void *o);                // 8C217CC8
void TObject_render(void *o);                            // 8C0111C8
void TObject_render_shadows(void *o);                    // 8C0111CC
void TObject_log(void *o, const char *s);                // 8C033470
void TWindowAddition_get_draw_rect(void *o);             // 8C1196B0
void *TWindowMeseta_ctor(void *o);                       // 8C1BD3C4
void *TWindowMeseta_dtor(void *o, short del);            // 8C1BD4C0
void TWindowMeseta_render(void *o);                      // 8C1BD558
void TWindowBase_get_draw_rect(void *o);                 // 8C0DC9A0
}

// ---- TWindowMessageScroll ------------------------------------------------------------------------
struct TScroll {
    TMsg m;                          // TWindowMessageQuest (0xA0)
    float speed;                     // +0xA0 : points par image
    long *done;                      // +0xA4 : 1 quand le texte est sorti
    TScroll **owner_ref;             // +0xA8 : remis à 0 à la destruction (ajout DC)
};

extern "C" void ext_scroll_run_task(TScroll *w);
extern "C" void *ext_scroll_dtor(TScroll *w, short del);

static void *scroll_vtable[] = {
    0, 0, (void *)ext_scroll_dtor, (void *)ext_scroll_run_task, (void *)TWindowMessageQuest_render,
    (void *)TObject_render_shadows, (void *)TObject_log, (void *)TWindowAddition_get_draw_rect, 0,
};
static const char scroll_name[] = "TWindowMessageScroll";

extern "C" TScroll *TWindowMessageScroll_create(float *pos, float *size, long *done) {
    // GC : la fenêtre est créée muette (drapeaux de définition 0x23 au lieu de 3), puis remis.
    unsigned long saved = window_message_def.flags;
    window_message_def.flags = saved | 0x20;
    window_message_set_layout(pos, size, 1);
    TScroll *w = (TScroll *)THeap_heap_alloc(obj_heap, sizeof(TScroll));
    if (w) {
        TWindowMessage_ctor(w, 1);
        w->m.w.o.vt = scroll_vtable;
        w->m.w.o.name = scroll_name;
        w->m.w.o.size = sizeof(TScroll);
        w->speed = 0.0f;
        w->done = done;
        *done = 0;
        w->owner_ref = 0;
    }
    window_message_def.flags = saved;
    return w;
}

extern "C" void TWindowMessageScroll_set_owner(TScroll *w, TScroll **owner_ref) {
    w->owner_ref = owner_ref;
}

extern "C" void TWindowMessageScroll_set_speed(TScroll *w, float speed) {
    w->speed = speed;
}

// Texte posé en bas de la fenêtre (0x10), copié (2), une seule étiquette (1 ligne de message).
extern "C" void TWindowMessageScroll_set_text(TScroll *w, const char *s) {
    TWindowMessage_set_text_colored(w, s, 0x13, 0xFFFFFFFF);
}

extern "C" void ext_scroll_run_task(TScroll *w) {
    w->m.shift_y += w->speed;
    TWindowMessage_drop_scrolled_lines(w);
    TWindowBase_update_open_close(w);
    TWindowBase_animate_rect(w);
    window_parts_update(w, &w->m.w.part_count);
    unsigned long f = w->m.w.window_flags;
    if ((f & 1) && !(f & 4) && w->m.shift_y >= w->m.text_cursor_y)
        *w->done = 1;
}

extern "C" void *ext_scroll_dtor(TScroll *w, short del) {
    if (w && w->owner_ref && *w->owner_ref == w)
        *w->owner_ref = 0;
    TWindowMessageQuest_dtor(w, del);
    return w;
}

// ---- TWindowMessageYesNo -------------------------------------------------------------------------
struct TYesNo {
    TObj o;
    TMenu *question;                 // +0x20
    TMenu *answer;                   // +0x24
};

extern "C" void ext_yesno_run_task(TYesNo *y);
extern "C" void *ext_yesno_dtor(TYesNo *y, short del);

static void *yesno_vtable[] = {
    0, 0, (void *)ext_yesno_dtor, (void *)ext_yesno_run_task, (void *)TObject_render,
    (void *)TObject_render_shadows, (void *)TObject_log, 0,
};
static const char yesno_name[] = "TWindowMessageYesNo";

extern "C" TYesNo *TWindowMessageYesNo_create(void *parent) {
    TYesNo *y = (TYesNo *)THeap_heap_alloc(obj_heap, sizeof(TYesNo));
    if (y) {
        TObject_ctor(y, parent);
        y->o.vt = yesno_vtable;
        y->o.name = yesno_name;
        y->o.size = sizeof(TYesNo);
        y->question = 0;
        y->answer = 0;
    }
    return y;
}

// Largeur imposée, hauteur selon le texte (logique GC ; marges du DC : 18 de côté, 26 de haut).
static void menu_wrap_to_width(TMenu *m, float width) {
    float h = 0.0f;
    WPart **l = m->w.parts;
    for (long i = 0; i < m->item_capacity; i++) {
        if (l[i]->text && l[i]->height > 0.0f) {
            window_text_measure(l[i], width - 18.0f);
            h += l[i]->height + 2.0f;
        }
    }
    h -= 2.0f;
    if (m->w.window_flags & 0x40)
        h += 6.0f;
    m->w.target_w = width;
    m->w.target_h = h + 26.0f;
    m->content_height = h;
    TWindowBase_snap_rect(m);
    m->half_w = m->w.rect_w * 0.5f;
    m->half_h = m->w.rect_h * 0.5f;
}

static void yesno_open_question(TYesNo *y, float width, const char *label, const char *text, float *pos) {
    if (label)
        y->question = TWindowMenu_create_with_label(pos, 1, label);
    else
        y->question = TWindowMenu_create(pos, 1);
    TWindowMenu_add_item(y->question, text, 0x21, 0);   // copie, validation muette, pas sélectionnable
    y->question->menu_flags |= 0x40 | 0x80;              // gelé, sans curseur
    menu_wrap_to_width(y->question, width);
}

// Question seule (GC : message d'information sans réponse).
extern "C" void TWindowMessageYesNo_open_info(TYesNo *y, float width, const char *text, float *pos) {
    yesno_open_question(y, width, 0, text, pos);
}

// Question et menu Oui/Non sous son coin inférieur droit (111 à gauche du bord droit, 10 au-dessus du bas).
extern "C" void TWindowMessageYesNo_open(TYesNo *y, float width, const char *label, const char *text, float *pos) {
    yesno_open_question(y, width, label, text, pos);
    float p[2];
    p[0] = y->question->w.target_x + y->question->w.target_w - 111.0f;
    p[1] = y->question->w.target_y + y->question->w.target_h - 10.0f;
    y->answer = TWindowMenu_create_yes_no(p);
}

extern "C" long TWindowMessageYesNo_is_answered(TYesNo *y) {
    return y->answer ? (y->answer->menu_flags >> 1) & 1 : 0;
}

extern "C" long TWindowMessageYesNo_is_cancelled(TYesNo *y) {
    return y->answer ? (y->answer->menu_flags >> 2) & 1 : 0;
}

// 0 Oui, 1 Non ; -1 sans menu.
extern "C" long TWindowMessageYesNo_get_answer(TYesNo *y) {
    return y->answer ? TWindowMenu_get_selected_value(y->answer) : -1;
}

extern "C" void TWindowMessageYesNo_set_cursor(TYesNo *y, long i) {
    if (y->answer)
        TWindowMenu_set_cursor(y->answer, i);
}

// Fin : l'objet est marqué pour la boucle des tâches (bit 1 de TObject), qui appelle le destructeur.
extern "C" void TWindowMessageYesNo_release(TYesNo *y) {
    y->o.flags |= 1;
}

extern "C" void ext_yesno_run_task(TYesNo *y) {
    if (TWindowMessageYesNo_is_answered(y))
        TWindowMenu_confirm(y->question);
}

extern "C" void *ext_yesno_dtor(TYesNo *y, short del) {
    if (y) {
        if (y->answer) {
            TWindowBase_close_and_destroy(y->answer);
            y->answer = 0;
        }
        if (y->question) {
            TWindowBase_close_and_destroy(y->question);
            y->question = 0;
        }
        y->o.vt = TObject_vtable;
        TObject_dtor(y, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, y);
    }
    return y;
}

// ---- TWindowCost ---------------------------------------------------------------------------------
struct TCost {
    TWin w;                          // TWindowMeseta (0x70)
    float width;                     // +0x68 : largeur du cadre
    unsigned long shown;             // +0x6C : prix montré
    TCost **owner_ref;               // +0x70 : remis à 0 à la destruction (ajout DC)
};

extern "C" void ext_cost_run_task(TCost *c);
extern "C" void *ext_cost_dtor(TCost *c, short del);

static void *cost_vtable[] = {
    0, 0, (void *)ext_cost_dtor, (void *)ext_cost_run_task, (void *)TWindowMeseta_render,
    (void *)TObject_render_shadows, (void *)TObject_log, (void *)TWindowBase_get_draw_rect, 0,
};
static const char cost_name[] = "TWindowCost";

// Construite comme TWindowMeseta (définition 8C333934, (26, 308) 178 x 53), puis déplacée en (x, y),
// avec l'étiquette label à la place du nom de la monnaie (même mise en page que 8C1BD3C4).
extern "C" TCost *TWindowCost_create(float x, float y, const char *label, TCost **owner_ref) {
    TCost *c = (TCost *)THeap_heap_alloc(obj_heap, sizeof(TCost));
    if (c == 0)
        return 0;
    TWindowMeseta_ctor(c);
    c->w.o.vt = cost_vtable;
    c->w.o.name = cost_name;
    c->w.o.size = sizeof(TCost);
    c->owner_ref = owner_ref;
    WPart *number = c->w.parts[0];
    WPart *text = c->w.parts[1];
    float tw = (float)text_get_max_line_width(label);
    c->width = text_width_overflow_160(tw + 72.0f + 9.0f);
    text->x = c->width + 160.0f - 8.0f - tw;
    window_text_set_string(text, label, 0);
    number->x = text->x - 9.0f;
    c->shown = 0;
    TWindowMeseta_counter_init(number, 0);
    c->w.target_x = x;
    c->w.target_y = y;
    TWindowBase_snap_rect(c);
    return c;
}

extern "C" void TWindowCost_set(TCost *c, unsigned long v) {
    c->shown = v;
    TWindowMeseta_counter_init(c->w.parts[0], v);
}

extern "C" void ext_cost_run_task(TCost *c) {
    TWindowBase_update_open_close(c);
    window_parts_update(c, &c->w.part_count);
}

extern "C" void *ext_cost_dtor(TCost *c, short del) {
    if (c && c->owner_ref && *c->owner_ref == c)
        *c->owner_ref = 0;
    return TWindowMeseta_dtor(c, del);
}
