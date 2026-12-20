// @unit units177
// @flags -O4
// Phase 177 (docs/dc/293-unites-cure.md) : unités Cure/… du GC. Elles gardent leur porteur d'un état : les six méthodes
// « infliger un état » de TObjPlayer passent ici (mots de sa vtable, core.json), et l'état est ignoré si l'unité est portée.
struct Unit {
    char _pad_0000[0x1D8];
    short effect_type;               // +0x1D8
};
struct Player {
    char _pad_0000[0xBCC];
    void *equipped[13];              // +0xBCC ; unités : 9 à 12
};
extern "C" {
void *TObjPlayer_get_equipped_item(void **items, long slot);     // 8C03B8A0
void base_inflict_poison(Player *p);                             // 8C046A14
void base_inflict_paralysis(Player *p);                          // 8C046AD8
void base_inflict_slow(Player *p);                               // 8C046BE8
void base_inflict_confusion(Player *p);                          // 8C046CE0
void base_inflict_freeze(Player *p, void *sphere);               // 8C046DC8
void base_inflict_shock(Player *p);                              // 8C046F74
}
// @sym 8C03B8A0 TObjPlayer_get_equipped_item
// @sym 8C046A14 base_inflict_poison
// @sym 8C046AD8 base_inflict_paralysis
// @sym 8C046BE8 base_inflict_slow
// @sym 8C046CE0 base_inflict_confusion
// @sym 8C046DC8 base_inflict_freeze
// @sym 8C046F74 base_inflict_shock

// Effets des fiches, comme sur GC.
enum { CURE_POISON = 22, CURE_PARALYSIS, CURE_SHOCK, CURE_SLOW, CURE_CONFUSE, CURE_FREEZE };

static long wears(Player *p, long effect) {
    long i;
    for (i = 9; i < 13; i++) {
        Unit *u = (Unit *)TObjPlayer_get_equipped_item(p->equipped, i);
        if (u && u->effect_type == effect)
            return 1;
    }
    return 0;
}

extern "C" void ext177_poison(Player *p) {
    if (!wears(p, CURE_POISON))
        base_inflict_poison(p);
}
extern "C" void ext177_paralysis(Player *p) {
    if (!wears(p, CURE_PARALYSIS))
        base_inflict_paralysis(p);
}
extern "C" void ext177_slow(Player *p) {
    if (!wears(p, CURE_SLOW))
        base_inflict_slow(p);
}
extern "C" void ext177_confusion(Player *p) {
    if (!wears(p, CURE_CONFUSE))
        base_inflict_confusion(p);
}
extern "C" void ext177_freeze(Player *p, void *sphere) {
    if (!wears(p, CURE_FREEZE))
        base_inflict_freeze(p, sphere);
}
extern "C" void ext177_shock(Player *p) {
    if (!wears(p, CURE_SHOCK))
        base_inflict_shock(p);
}
