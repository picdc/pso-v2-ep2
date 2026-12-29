// @flags -O4 -cw_inline noauto
// Phase 449 (docs/dc/621-voiles-de-couleur.md) : voile de couleur plein écran des quêtes GC (opcode GC F92D, 801E7C2C). Au DC : F8F3 voile r,
// r..r+4 = rouge, vert, bleu, alpha, durée en images. Effets relevés au GC (adresses seulement) ; le code est écrit pour le DC.
// - 800F85B8, 800F84AC : la couleur va de l'actuelle à la nouvelle, puis reste jusqu'au voile suivant ;
// - 8024C2A4 : le voile est dessiné avant toutes les fenêtres, à la profondeur -10. Ici aussi : HUD et dialogues restent devant ;
// - 8024C0BC : la couleur repart de zéro quand les fenêtres sont refaites, à chaque étage. Ici, le voile a le même parent qu'elles (tl_01).
extern "C" {

struct P2 { float x, y; };
struct P2C { P2 *p; unsigned long *col; void *tex; long num; };
struct Veil { char _pad_00[0x18]; void **vt; char _pad_1C[4]; };

extern long *quest_registers;                            // 8C4EBF08
extern void *obj_heap;                                   // 8C4EA2E0
extern void *tl_01;                                      // 8C45C988
extern void *const TObject_vtable[7];                    // 8C26CAA4
void *THeap_heap_alloc(void *h, unsigned long n);        // 8C122AC8
void THeap_heap_free(void *h, void *p);                  // 8C122B3C
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
void camera_screen_save_disable_clip(void);              // 8C0A3094
void camera_screen_restore(void);                        // 8C0A30E4
void njFadeDisable(void);                                // 8C39EBD4
void njFadeEnable(void);                                 // 8C39EC04
void njColorBlendingMode(long target, long mode);        // 8C38D9F8
void njDrawPolygon2D(P2C *p, long n, float pri, unsigned long attr);        // 8C39BE6C
// @sym 8C4EBF08 quest_registers
// @sym 8C45C988 tl_01
// @sym 8C26CAA4 TObject_vtable
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor

#define DEPTH -10.0f                                     // comme au GC ; la plus lointaine des fenêtres est vers -5

static void *vt[7];
static Veil *veil;
unsigned long ext449_color = 0;                          // ARVB affiché ; nommé pour les bancs d'essai
#define now ext449_color
static unsigned long from, to;
static long step, steps;

static void veil_dtor(Veil *o, short del) {
    veil = 0;
    now = 0;
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}

static void veil_run(Veil *) {
    if (step > steps)
        return;
    if (step == steps)
        now = to;
    else {
        float k = (float)step / (float)steps;
        now = 0;
        for (long s = 0; s < 32; s += 8) {
            long a = from >> s & 255, b = to >> s & 255;
            now |= (unsigned long)(long)(k * (float)(b - a) + (float)a) << s;
        }
    }
    step++;
}

static void veil_render(Veil *) {
    if (now >> 24 == 0)
        return;
    static const P2 corner[4] = { { 0.0f, 0.0f }, { 640.0f, 0.0f }, { 640.0f, 480.0f }, { 0.0f, 480.0f } };
    unsigned long c[4];
    P2C q = { (P2 *)corner, c, 0, 4 };
    c[0] = c[1] = c[2] = c[3] = now;
    camera_screen_save_disable_clip();
    njFadeDisable();                                     // pas de brouillard sur le voile, comme pour les fenêtres
    njColorBlendingMode(0, 8);
    njColorBlendingMode(1, 6);
    njDrawPolygon2D(&q, 4, DEPTH, 0x62);                 // comme le fondu du jeu (8C0C5194)
    njFadeEnable();
    camera_screen_restore();
}

void ext449_op_veil(unsigned char r) {
    long *a = quest_registers + r;
    if (!veil) {
        Veil *o = (Veil *)THeap_heap_alloc(obj_heap, sizeof(Veil));
        if (!o)
            return;
        TObject_ctor(o, tl_01);
        for (long i = 0; i < 7; i++)
            vt[i] = TObject_vtable[i];
        vt[2] = (void *)veil_dtor;
        vt[3] = (void *)veil_run;
        vt[4] = (void *)veil_render;
        o->vt = vt;
        veil = o;
    }
    from = now;
    to = (a[3] & 255) << 24 | (a[0] & 255) << 16 | (a[1] & 255) << 8 | a[2] & 255;
    steps = a[4] > 0 ? a[4] : 0;
    step = 0;
}

}
