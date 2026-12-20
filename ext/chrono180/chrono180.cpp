// Phase 180, lot 1 : temps de calcul affichés à l'écran, pour une vraie console. Outil de mesure, pas une optimisation.
//
// njWaitVSync (8C38D456) attend la fin du rendu précédent (_nj_eor_flag_), lance kmRender, puis attend l'écran. On sépare :
//   CPU    du retour de njWaitVSync à son appel suivant (logique, dessin, son, réseau)
//   WAIT   attente de la puce graphique, après le travail du processeur
//   GPU    durée du dernier rendu, mesurée par le pilote Kamui lui-même : départ réel 8C5B92B4
//          (kmi_vblank_start_render), durée 8C5B92B8 (kmiInterruptHandlerSH, fin de rendu)
// Branchements (tools/dc/chrono180.py), deux mots de données :
//   8C38D590 mot du pool de njWaitVSync, kmRender        -> chrono_km_render
//   8C280B70 vtable de TWindowCtrlMain, render           -> chrono_window_render
// L'état est à une adresse fixe, hors du code : le chargeur newserv compare le code au fichier.
// @flags -O4

typedef unsigned long u32;
typedef unsigned short u16;

struct Sum { u32 total, max; };
enum { LOGIC, DRAW, CPU, WAIT, GPU, FRAME, KINDS };

struct State {                           // 8C298E80, à zéro au départ
    u32 start;                           // dernier kmRender
    u32 frames, late;                    // mesure en cours
    Sum sum[KINDS];
    u32 shown_frames, shown_late;        // dernière mesure finie
    Sum shown[KINDS];
    u32 worst_frame, worst_cpu, worst_gpu;   // pires moyennes sur une mesure, dans la zone
    long floor;
};

struct MainTask { char _pad[0x1C]; u16 task_us, render_us; };

extern "C" {
void kmRender(long a, long b, long c, long d);
void TWindowCtrlMain_render(void *w);
void draw_text_at(float x, float y, const char *s, u32 color);
int sprintf(char *dst, const char *fmt, ...);
u32 syTmrGetCount(void);
extern State chrono_state;
extern MainTask main_task;
extern volatile u32 nj_wait_in, nj_wait_out, km_render_time;
extern long current_floor;
extern long entity_count;
}
// @sym 8C3C57C0 kmRender
// @sym 8C1BF30C TWindowCtrlMain_render
// @sym 8C04B58C draw_text_at
// @sym 8C12B410 sprintf
// @sym 8C37B636 syTmrGetCount
// @sym 8C298E80 chrono_state
// @sym 8C45C9C8 main_task
// @sym 8C58D144 nj_wait_in
// @sym 8C58D148 nj_wait_out
// @sym 8C5B92B8 km_render_time
// @sym 8C45C904 current_floor
// @sym 8C18ECD0 _l_divs
// @sym 8C18ED70 _l_divu
// @sym 8C18EEBC _l_modu
// @sym 8C478370 entity_count

#define PERIOD 30                        // images par mesure : une seconde
#define LATE   28500                     // 36,5 ms en pas de 1,28 us : une image perdue
#define HUGE   400000                    // une demi-seconde : chargement, pas compté

static void add(Sum *s, u32 v) {
    s->total += v;
    if (v > s->max)
        s->max = v;
}

// Appelée par njWaitVSync quand la puce graphique a fini l'image précédente.
extern "C" void chrono_km_render(long a, long b, long c, long d) {
    State *s = &chrono_state;
    u32 now = syTmrGetCount();
    u32 frame = now - s->start;
    if (current_floor != s->floor) {
        s->floor = current_floor;
        s->worst_frame = s->worst_cpu = s->worst_gpu = 0;
        s->frames = 0;
    }
    if (frame < HUGE) {
        if (s->frames == 0) {
            s->late = 0;
            for (long i = 0; i < KINDS; i++)
                s->sum[i].total = s->sum[i].max = 0;
        }
        s->frames++;
        add(&s->sum[LOGIC], main_task.task_us * 100 / 128);
        add(&s->sum[DRAW], main_task.render_us * 100 / 128);
        add(&s->sum[CPU], nj_wait_in - nj_wait_out);
        add(&s->sum[WAIT], now - nj_wait_in);
        add(&s->sum[GPU], km_render_time);
        add(&s->sum[FRAME], frame);
        if (frame > LATE)
            s->late++;
        if (s->frames >= PERIOD) {
            for (long i = 0; i < KINDS; i++)
                s->shown[i] = s->sum[i];
            s->shown_frames = s->frames;
            s->shown_late = s->late;
            if (s->sum[FRAME].total > s->worst_frame)
                s->worst_frame = s->sum[FRAME].total;
            if (s->sum[CPU].total > s->worst_cpu)
                s->worst_cpu = s->sum[CPU].total;
            if (s->sum[GPU].total > s->worst_gpu)
                s->worst_gpu = s->sum[GPU].total;
            s->frames = 0;
        }
    } else
        s->frames = 0;
    s->start = syTmrGetCount();
    kmRender(a, b, c, d);
}

// total de PERIOD images (1,28 us) -> dixièmes de ms par image
static u32 mean(u32 total) { return total / (PERIOD * 78); }
static u32 fps10(u32 total) { return total ? PERIOD * 7812500 / total : 0; }
#define D(x) (x) / 10, (x) % 10

extern "C" void chrono_window_render(void *w) {
    char t[96];
    State *s = &chrono_state;
    TWindowCtrlMain_render(w);
    if (s->shown_frames == 0)
        return;
    u32 f = fps10(s->shown[FRAME].total);
    sprintf(t, "\tEFPS %lu.%lu  LOST %lu  OBJ %ld", D(f), s->shown_late, entity_count);
    draw_text_at(24.0f, 250.0f, t, s->shown_late ? 0xFFFF6060 : 0xFF60FF60);
    u32 a = mean(s->shown[CPU].total), b = s->shown[CPU].max / 78, c = mean(s->shown[LOGIC].total), d = mean(s->shown[DRAW].total);
    sprintf(t, "\tECPU %lu.%lu  MAX %lu.%lu  (%lu.%lu + %lu.%lu)", D(a), D(b), D(c), D(d));
    draw_text_at(24.0f, 268.0f, t, 0xFFFFFFFF);
    a = mean(s->shown[GPU].total);
    b = s->shown[GPU].max / 78;
    c = mean(s->shown[WAIT].total);
    sprintf(t, "\tEGPU %lu.%lu  MAX %lu.%lu  WAIT %lu.%lu", D(a), D(b), D(c));
    draw_text_at(24.0f, 286.0f, t, 0xFFFFFFFF);
    f = fps10(s->worst_frame);
    a = mean(s->worst_cpu);
    b = mean(s->worst_gpu);
    sprintf(t, "\tEWORST  FPS %lu.%lu  CPU %lu.%lu  GPU %lu.%lu", D(f), D(a), D(b));
    draw_text_at(24.0f, 304.0f, t, 0xFFFFFF60);
}
