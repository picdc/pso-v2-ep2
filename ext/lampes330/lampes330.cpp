// Phase 330 (docs/dc/490-joueur-sombre.md) : lampes posées dans les cartes de l'épisode 2 (TObjLight, type 4).
//
// La lampe mêle sa direction à celle de la zone, dans le repère de la caméra. Ce repère a Y et Z opposés entre le GC et le
// DC. Dans l'épisode 1, le GC retourne Z pour garder le réglage du DC. Dans l'épisode 2, il garde la direction telle quelle :
// ici, il faut donc retourner Y et Z. Sans cela, le joueur est éclairé de face et la caméra voit son dos noir.
// Appelée à la place de njUnitVector (littéral 8C0EE074, TObjLight_run_task), direction de la lampe en argument.
// @flags -O4

extern "C" {
void njUnitVector_330(float *v);
long get_current_map_area(void);
// @sym 8C388570 njUnitVector_330
// @sym 8C032B10 get_current_map_area

void ext330_lamp_direction(float *v) {
    njUnitVector_330(v);
    if (get_current_map_area() == 0x12) {
        v[1] = -v[1];
        v[2] = -v[2];
    }
}
}
