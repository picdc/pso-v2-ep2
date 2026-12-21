// Phase 215 : doublures des fonctions appelées par zone215.cpp (tests/test_zone215.py). Jamais dans une image.
// Chaque appel note un code dans ext215t_log ; les créations rendent un repère.
// @flags -O4
extern "C" {
long ext215t_variant;
long ext215t_n;
long ext215t_log[16];
const char *ext215t_name;

static void note(long c) {
    if (ext215t_n < 16)
        ext215t_log[ext215t_n++] = c;
}

long ext166_variant(void) { return ext215t_variant; }
long ext192_load(const char *name) { ext215t_name = name; note(1); return 1; }
void ext192_unload(void) { note(2); }
void ext230_area_init(void) { note(3); }
void ext230_area_release(void) { note(4); }
void ext213_zoa_load_assets(void) { note(5); }
void ext213_zoa_release_assets(void) { note(6); }
void ext214_deldepth_load_assets(void) { note(7); }
void ext214_deldepth_release_assets(void) { note(8); }
void *ext184c_epsilon_create(void *rec) { note(0x184C); return (char *)rec + 0x184C; }
void *ext213_zoa_create(void *rec) { note(0x213); return (char *)rec + 0x213; }
void *ext214_deldepth_create(void *rec) { note(0x214); return (char *)rec + 0x214; }
}
