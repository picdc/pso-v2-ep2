// Phase 168 (docs/dc/281-arene-gryphon.md) : arène du Gal Gryphon, carte GC map_boss05, variante VAR_BOSS de la zone 0x12.
//
// Cette variante ne charge rien de la jungle ni du Temple : ses propres listes, sa banque de sons, sa musique et ses
// deux caméras de démo. Les autres variantes gardent ext152_area_init et la libération d'origine.
// @flags -O4

extern "C" {

struct AE168 { void (*load)(void); void (*release)(void); };
struct BmlDesc168z { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct DemoEntry168 { const BmlDesc168z *files; unsigned long flags; };

int snd_load_se_bank_file(const char *name);              // 8C05FBD8
void snd_play_bgm(const char *name);                      // 8C100798
void snd_stop_bgm(void);                                  // 8C100894
void snd_stop_se_streams(void);                           // 8C100998
void area_load_shared_assets(void);                       // 8C122EC8
void area_release_shared_assets(void);                    // 8C122F18
void area_create_common_objects(void);                    // 8C122F68
void area_versus2_release(void);                          // 8C256A78, celle de la zone 0x11
void call_init_table(const AE168 *t, long bytes);         // 8C013620
void call_release_table(const AE168 *t, long bytes);      // 8C01364C
void lights_setup_from_params(const void *entry);         // 8C0142D8
void area_apply_light_params(void);                       // 8C013FC8
long get_current_map_area(void);                          // 8C032B10
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
extern unsigned long use_ultimate_maps;                   // 8C45C920
extern unsigned long difficulty;                          // 8C480EC0
extern void *demo_camera_models[8];                       // 8C47FBC8, libérés par area_release_demo_camera_models
// @sym 8C100798 snd_play_bgm
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122F18 area_release_shared_assets
// @sym 8C256A78 area_versus2_release
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table
// @sym 8C032B10 get_current_map_area
// @sym 8C47FBC8 demo_camera_models

// chargeurs DC communs aux boss (listes de la zone 0x0B)
void enemy_common_load_assets(void);                      // 8C1083A0
void enemy_common_release_assets(void);                   // 8C1083EC
void attack_probe_create(void);                           // 8C059EB8
void attack_probe_release168(void);                       // 8C059EF8
void enemy_lookat_camera_init(void);                      // 8C0871E0
void enemy_lookat_camera_release168(void);                // 8C087448
void TObjComputer_load_assets(void);                      // 8C086184
// @sym 8C086184 TObjComputer_load_assets
void TObjComputer_release_assets(void);                   // 8C0861E0
// @sym 8C0861E0 TObjComputer_release_assets
void obj_warp_load_assets(void);                          // 8C0888CC
void obj_warp_release_assets168(void);                    // 8C08892C
// @sym 8C1083A0 enemy_common_load_assets
// @sym 8C1083EC enemy_common_release_assets
// @sym 8C059EB8 attack_probe_create
// @sym 8C059EF8 attack_probe_release168
// @sym 8C0871E0 enemy_lookat_camera_init
// @sym 8C087448 enemy_lookat_camera_release168
// @sym 8C0888CC obj_warp_load_assets
// @sym 8C08892C obj_warp_release_assets168

void ext168_gryphon_load_assets(void);
void ext168_gryphon_release_assets(void);
void ext152_area_init(void);
long ext166_variant(void);
extern const unsigned long *const ext152_light;

#define VAR_BOSS 6
#define VAR_OLGA 18
#define ZONE_EP2 0x12

static const AE168 boss_assets[6] = {
    { obj_warp_load_assets, obj_warp_release_assets168 },
    { enemy_common_load_assets, enemy_common_release_assets },
    { attack_probe_create, attack_probe_release168 },
    { ext168_gryphon_load_assets, ext168_gryphon_release_assets },
    { enemy_lookat_camera_init, enemy_lookat_camera_release168 },
    { TObjComputer_load_assets, TObjComputer_release_assets },     // terminal des quêtes du Labo (phase 379)
};

static const char *const op_motions[] = { "bo05opcam.njm" };
static const char *const en_motions[] = { "bo05encam.njm" };
static const BmlDesc168z op_cam = { "zone168_opcam.bml", 0, op_motions, 0, 1 };
static const BmlDesc168z en_cam = { "zone168_encam.bml", 0, en_motions, 0, 1 };
// entrées de area_load_demo_camera_models_table, zone 0x12 (nombre 0 : rien n'est chargé par le jeu, donc rien dans la
// jungle) ; drapeaux du GC (80488F20, les mêmes que pour le Dragon) :
// 0x0C pour l'entrée, 0x48 pour la mort (caméra relative au boss)
extern const DemoEntry168 ext168_demo_entries[3] = { { &op_cam, 0x0C }, { &op_cam, 0x0C }, { &en_cam, 0x48 } };

static long boss_on;

static void demo_load(long i) {
    void *m = syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, ext168_demo_entries[i].files, 0, 0, 0);
    demo_camera_models[i] = m;
}

void ext168_area_init(void) {
    boss_on = ext166_variant() == VAR_BOSS;
    if (!boss_on) {
        ext152_area_init();
        return;
    }
    snd_load_se_bank_file("se_boss05.mlt");
    area_load_shared_assets();
    demo_load(1);
    demo_load(2);
    call_init_table(boss_assets, sizeof(boss_assets));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * VAR_BOSS + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    snd_play_bgm("gryphon.adx");
}

void ext168_area_release(void) {
    if (!boss_on) {
        area_versus2_release();
        return;
    }
    boss_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(boss_assets, sizeof(boss_assets));
    area_release_shared_assets();
}

// is_boss_area (8C032B3C) : zones 0x0B à 0x0E, plus les arènes de boss de la zone 0x12 (télépipe et pièges interdits, butin de boss)
long ext168_is_boss_area(void) {
    long a = get_current_map_area();
    if (a == ZONE_EP2) {
        long v = ext166_variant();
        return (unsigned long)(v - VAR_BOSS) < 3 || v == VAR_OLGA; // 7 : Barba Ray (173), 8 : Gol Dragon (174) ; 18 : Olga Flow (193)
    }
    return (unsigned long)(a - 0xB) < 4;
}

// Phase 369 (doc 567). Zone vue par quatre fonctions du jeu qui ne connaissent que l'épisode 1 : une arène de la zone 0x12
// devient la zone 0x0B (pas d'expérience volée, pas de changement de joueur suivi), le reste la zone 0x10 (sons des pièges :
// les banques de l'épisode 2 viennent des siennes).
long ext168_area(void) {
    long a = get_current_map_area();
    if (a != ZONE_EP2)
        return a;
    return ext168_is_boss_area() ? 0xB : 0x10;
}

}
