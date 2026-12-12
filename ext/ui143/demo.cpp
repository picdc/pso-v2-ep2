// Phase 143, I2 (docs/248-interface-gc-1.md §3.5) : démonstration de TWindowMessageScroll et de
// TWindowMessageYesNo à l'écran titre. Sur GC, ces fenêtres ne servent qu'à du contenu absent du DC
// (opcode de quête, défi GC, échange) : la démonstration est un usage DC choisi pour les voir, pas un
// comportement GC.
//
// Branchement : slot 1 (run_task) de la vtable TAdTitleMenu 8C26D0DC (mot 8C26D0E8, 8C03F678).
// Au premier passage, un objet TExtDemo143 est créé comme enfant de l'écran titre ; il meurt avec lui.
//   1. après 3 s, une fenêtre défilante montre un texte de bas en haut ;
//   2. quand le texte est sorti, une question Oui/Non : Oui relance le défilement, Non ou B termine ;
//   3. pendant la question, la tâche de l'écran titre n'est pas appelée (son menu ne lit pas la manette).
// @flags -O4
#include "include/ui143.h"

extern "C" {
void TAdTitleMenu_run_task(void *t);                     // 8C03F678
void TObject_render(void *o);                            // 8C0111C8
void TObject_render_shadows(void *o);                    // 8C0111CC
void TObject_log(void *o, const char *s);                // 8C033470

struct TScroll;
struct TYesNo;
TScroll *TWindowMessageScroll_create(float *pos, float *size, long *done);
void TWindowMessageScroll_set_owner(TScroll *w, TScroll **owner_ref);
void TWindowMessageScroll_set_speed(TScroll *w, float speed);
void TWindowMessageScroll_set_text(TScroll *w, const char *s);
TYesNo *TWindowMessageYesNo_create(void *parent);
void TWindowMessageYesNo_open(TYesNo *y, float width, const char *label, const char *text, float *pos);
long TWindowMessageYesNo_is_answered(TYesNo *y);
long TWindowMessageYesNo_is_cancelled(TYesNo *y);
long TWindowMessageYesNo_get_answer(TYesNo *y);
void TWindowMessageYesNo_set_cursor(TYesNo *y, long i);
void TWindowMessageYesNo_release(TYesNo *y);
}

enum { DEMO_WAIT, DEMO_SCROLL, DEMO_ASK, DEMO_IDLE };

struct TDemo {
    TObj o;
    long state;                      // +0x20
    long timer;                      // +0x24
    TScroll *scroll;                 // +0x28
    TYesNo *ask;                     // +0x2C
    long done;                       // +0x30 : drapeau de fin du défilement
};

static TDemo *demo;                  // l'objet vivant, ou 0

extern "C" void ext_demo_run_task(TDemo *d);
extern "C" void *ext_demo_dtor(TDemo *d, short del);

static void *demo_vtable[] = {
    0, 0, (void *)ext_demo_dtor, (void *)ext_demo_run_task, (void *)TObject_render,
    (void *)TObject_render_shadows, (void *)TObject_log, 0,
};
static const char demo_name[] = "TExtDemo143";

static const char scroll_text[] =
    "PSO EXT 143\n"
    "Interface PSO Ep1&2 GC sur DC\n"
    "\n"
    "TWindowMessageScroll :\n"
    "ce texte defile seul,\n"
    "comme le message de quete GC.\n"
    "\n"
    "TWindowMessageYesNo :\n"
    "la question qui suit.\n"
    "\n"
    "TWindowPartyStatus :\n"
    "fenetres d'equipe en jeu.\n"
    "\n"
    "TWindowCost :\n"
    "prix a la boutique d'outils.\n"
    "\n"
    "docs/248-interface-gc-1.md";
static const char ask_text[] = "Revoir le defilement ?";

static float scroll_pos[2] = {140.0f, 96.0f};
static float scroll_size[2] = {360.0f, 200.0f};
static float ask_pos[2] = {140.0f, 316.0f};

extern "C" void ext_demo_run_task(TDemo *d) {
    switch (d->state) {
    case DEMO_WAIT:
        if (++d->timer >= 180) {
            d->scroll = TWindowMessageScroll_create(scroll_pos, scroll_size, &d->done);
            if (d->scroll) {
                TWindowMessageScroll_set_owner(d->scroll, &d->scroll);
                TWindowMessageScroll_set_text(d->scroll, scroll_text);
                TWindowMessageScroll_set_speed(d->scroll, 0.75f);
                d->state = DEMO_SCROLL;
            } else {
                d->state = DEMO_IDLE;
            }
        }
        break;
    case DEMO_SCROLL:
        if (d->done || d->scroll == 0) {
            if (d->scroll) {
                TWindowBase_close_and_destroy(d->scroll);
                d->scroll = 0;
            }
            d->ask = TWindowMessageYesNo_create(d);
            if (d->ask) {
                TWindowMessageYesNo_open(d->ask, 360.0f, 0, ask_text, ask_pos);
                TWindowMessageYesNo_set_cursor(d->ask, 1);   // curseur sur Non, comme le défi GC
                d->state = DEMO_ASK;
            } else {
                d->state = DEMO_IDLE;
            }
        }
        break;
    case DEMO_ASK: {
        long again = -1;
        if (TWindowMessageYesNo_is_answered(d->ask))
            again = TWindowMessageYesNo_get_answer(d->ask) == 0;
        else if (TWindowMessageYesNo_is_cancelled(d->ask))
            again = 0;
        if (again >= 0) {
            TWindowMessageYesNo_release(d->ask);   // détruite par la boucle des tâches ; ferme ses menus
            d->ask = 0;
            d->timer = 150;
            d->state = again ? DEMO_WAIT : DEMO_IDLE;
        }
        break;
    }
    default:
        break;
    }
}

extern "C" void *ext_demo_dtor(TDemo *d, short del) {
    if (d) {
        if (demo == d)
            demo = 0;
        if (d->scroll) {
            TWindowBase_close_and_destroy(d->scroll);
            d->scroll = 0;
        }
        d->o.vt = TObject_vtable;
        TObject_dtor(d, 0);              // détruit aussi la question (enfant)
        if (del > 0)
            THeap_heap_free(obj_heap, d);
    }
    return d;
}

extern "C" void ext_title_run_task(void *title) {
    if (demo == 0) {
        TDemo *d = (TDemo *)THeap_heap_alloc(obj_heap, sizeof(TDemo));
        if (d) {
            TObject_ctor(d, title);
            d->o.vt = demo_vtable;
            d->o.name = demo_name;
            d->o.size = sizeof(TDemo);
            d->state = DEMO_WAIT;
            d->timer = 0;
            d->scroll = 0;
            d->ask = 0;
            d->done = 0;
            demo = d;
        }
    }
    if (demo && demo->state == DEMO_ASK)
        return;                          // la question a seule la manette
    TAdTitleMenu_run_task(title);
}
