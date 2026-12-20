// Phase 174 : interface entre le Gol Dragon (ext/enemy174) et son arène (ext/arena174).
#ifndef BOSS174_H
#define BOSS174_H

struct Vec3f;

extern "C" {
void *ext174_dragon_create(void *rec);       // type 0xCC
void ext174_dragon_load_assets(void);
void ext174_dragon_release_assets(void);
// appelé par les colonnes de l'arène à chaque pas (GC 802FA588) : coup au point `pos`, avec la puissance et la liste de
// touchés du dragon `enemy` (get_enemy_by_id ; 0 ou un autre ennemi : rien). Un joueur n'est touché qu'une fois par choc.
void ext174_dragon_pillar_strike(void *enemy, struct Vec3f *pos, float radius);
// 1 si le boss existe et que sa démo d'entrée (phase 30) est finie (GC 802F2720(0), puis 802FC094)
long ext174_dragon_intro_over(void);
// demandé à l'arène : un choc au sol fait jaillir autour de `pos` quatre anneaux de colonnes hexagonales du sol (pas 0, 5, 10, 15 ;
// GC : TObjBoss8PillerCtrl), qui blessent le joueur ; celles à plus de 373 du centre sont omises. Le boss passe 100 dans
// `radius`, comme le GC. `id` : identifiant du dragon qui frappe.
void ext174_arena_pillar_hit(struct Vec3f *pos, float radius, unsigned short id);
}

#endif
