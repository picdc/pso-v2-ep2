// Phase 173 (specs/173-barba-ray/spec.md) : interface entre le boss (ext/enemy173) et son arène (ext/arena173).
#ifndef BARBA173_H
#define BARBA173_H

extern "C" {
// boss
void *ext173_barba_create(void *rec);
void ext173_barba_load_assets(void);
void ext173_barba_release_assets(void);
// tunnel
void ext173_tunnel_stop_scroll(void);
void ext173_tunnel_stop_spin(void);
void ext173_tunnel_spin_positive(void);
void ext173_tunnel_spin_negative(void);
}

#endif
