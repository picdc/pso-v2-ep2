// Phase 193 (docs/dc/313-olga-flow.md) : arène d'Olga Flow, carte GC map_boss06, variante VAR_OLGA de la zone 0x12.
// Le code du boss (ext/enemy193*, module ZONE193_CODE) est chargé ici à l'entrée de l'arène et libéré à la sortie, après
// les objets et les modèles, comme les modules de la phase 192.
// @flags -O4
extern "C" {

struct BmlDesc193 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct AE193 { void (*load)(void); void (*release)(void); };
struct DemoEntry193 { const BmlDesc193 *files; unsigned long flags; };
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern void *demo_camera_models[8];                      // 8C47FBC8, libérés par area_release_demo_camera_models
// @sym 8C45C920 use_ultimate_maps
// @sym 8C480EC0 difficulty
// @sym 8C47FBC8 demo_camera_models

void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_load_shared_assets(void);                      // 8C122EC8
void area_release_shared_assets(void);                   // 8C122F18
void area_create_common_objects(void);                   // 8C122F68
void call_init_table(const AE193 *t, long bytes);        // 8C013620
void call_release_table(const AE193 *t, long bytes);     // 8C01364C
void lights_setup_from_params(const void *entry);        // 8C0142D8
void area_apply_light_params(void);                      // 8C013FC8
// @sym 8C011ECC syMalloc_wrap
// @sym 8C03D954 TBinModel_load_bml
// @sym 8C05FBD8 snd_load_se_bank_file
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122EC8 area_load_shared_assets
// @sym 8C122F18 area_release_shared_assets
// @sym 8C122F68 area_create_common_objects
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table
// @sym 8C0142D8 lights_setup_from_params
// @sym 8C013FC8 area_apply_light_params

// chargeurs DC communs aux boss, les mêmes que dans zone168.cpp
void enemy_common_load_assets(void);                     // 8C1083A0
void enemy_common_release_assets(void);                  // 8C1083EC
void attack_probe_create(void);                          // 8C059EB8
void attack_probe_release168(void);                      // 8C059EF8
void enemy_lookat_camera_init(void);                     // 8C0871E0
void enemy_lookat_camera_release168(void);               // 8C087448
void obj_warp_load_assets(void);                         // 8C0888CC
void obj_warp_release_assets168(void);                   // 8C08892C
// @sym 8C1083A0 enemy_common_load_assets
// @sym 8C1083EC enemy_common_release_assets
// @sym 8C059EB8 attack_probe_create
// @sym 8C059EF8 attack_probe_release168
// @sym 8C0871E0 enemy_lookat_camera_init
// @sym 8C087448 enemy_lookat_camera_release168
// @sym 8C0888CC obj_warp_load_assets
// @sym 8C08892C obj_warp_release_assets168

void ext192_area_init(void);
void ext192_area_release(void);
long ext192_load(const char *name);
void ext192_unload(void);
long ext166_variant(void);
void ext193_load_assets(void);                           // module ZONE193_CODE
void ext193_release_assets(void);
extern const unsigned long *const ext152_light;
extern DemoEntry193 ext174_demo_entries[3];

#define VAR_OLGA 18

static const AE193 boss_assets[5] = {
    { obj_warp_load_assets, obj_warp_release_assets168 },
    { enemy_common_load_assets, enemy_common_release_assets },
    { attack_probe_create, attack_probe_release168 },
    { ext193_load_assets, ext193_release_assets },
    { enemy_lookat_camera_init, enemy_lookat_camera_release168 },
};
// Caméras des démos d'Olga Flow (GC Bo06OpCam.rel, quatre motions, lot 193c) : jeu 1, relatives à l'origine, comme sur GC.
static const char *const op_motions[4] = { "bo06opcam_0.njm", "bo06opcam_1.njm", "bo06opcam_2.njm", "bo06opcam_3.njm" };
static const BmlDesc193 op_cam = { "zone193_opcam.bml", 0, op_motions, 0, 4 };
static const DemoEntry193 olga_demo[3] = { { &op_cam, 0x48 }, { &op_cam, 0x48 }, { &op_cam, 0x48 } };
extern DemoEntry193 ext193_demo_entries[3];
DemoEntry193 ext193_demo_entries[3];
static long boss_on;

static void demo_load(long i) {
    void *m = syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, ext193_demo_entries[i].files, 0, 0, 0);
    demo_camera_models[i] = m;
}

void ext193_area_init(void) {
    long i;
    boss_on = ext166_variant() == VAR_OLGA;
    if (!boss_on) {
        ext192_area_init();
        for (i = 0; i < 3; i++)
            ext193_demo_entries[i] = ext174_demo_entries[i];
        return;
    }
    for (i = 0; i < 3; i++)
        ext193_demo_entries[i] = olga_demo[i];
    ext192_load("ZONE193_CODE.BIN");
    snd_load_se_bank_file("se_boss06.mlt");
    area_load_shared_assets();
    demo_load(1);
    call_init_table(boss_assets, sizeof(boss_assets));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * VAR_OLGA + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
}

void ext193_area_release(void) {
    if (!boss_on) {
        ext192_area_release();
        return;
    }
    boss_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(boss_assets, sizeof(boss_assets));
    area_release_shared_assets();
    ext192_unload();
}

}
