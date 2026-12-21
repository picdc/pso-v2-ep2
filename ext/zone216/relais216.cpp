// @flags -O4
// Phase 216, avant la phase 232 : relais de début et de fin de quête. tools/dc/zone216.py retarget, dans sa copie de travail
// du manifeste de ext/zone190, les mots 8C0E82BC (game_mode_offline_start_quest) et 8C0E846C (offline_quest_restart_area)
// vers ces deux fonctions, qui appellent celles de la phase 190 puis la garde (zone216.cpp). Après la 232, ce fichier ne sert
// plus : zone190 appelle elle-même ext190_quest_hook.
extern "C" {
void ext190_quest_begin(void);
void ext190_quest_end(void);
void ext216_quest_hook(long begin);

void ext216_quest_begin(void) {
    ext190_quest_begin();
    ext216_quest_hook(1);
}

void ext216_quest_end(void) {
    ext216_quest_hook(0);
    ext190_quest_end();
}
}
