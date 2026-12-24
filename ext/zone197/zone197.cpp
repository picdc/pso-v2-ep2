// Phase 197 (docs/dc/317-ressources-par-etage.md) : en jeu libre de l'épisode 2, ne charger que les ennemis de l'épisode 1
// dont l'étage a besoin. Phase 315 (docs/dc/435-tas-quetes-jungle.md) : aussi dans les quêtes de l'épisode 2.
//
// La zone 0x12 charge sept classes d'ennemis de l'épisode 1 (recopiées de la zone 0x11 du DC : Hildebear, Grass Assassin et
// son ombre, Evil Shark, Sinow Beat, Delsaber, Chaos Bringer), puis les nôtres (liste ext154_enemy_assets). Hors Temple et
// Vaisseau, aucun étage ne s'en sert : leurs modèles prennent ~0,9 Mo de tas (doc 317a). Les placements de l'étage, déjà en
// mémoire (map_enemy_sets, rangés par étage), disent lesquelles garder ; les autres paires sont sautées.
// En quête, quest_dat_load a recopié les placements du .dat avant le premier étage ; tout ennemi de la zone (vagues .evt,
// opcode 8B) naît d'un placement de l'étage courant (doc 435 §2).
// Ailleurs (épisode 1, bataille, défi, autres zones) : la fonction du jeu, telle quelle.
// Levier D (fin du fichier) : hors ligne, plus de tampon d'enregistrement des démos (128 Ko).
// @flags -O4 -cw_inline noauto

extern "C" {

struct Pair197 { void (*load)(void); void (*release)(void); };

extern const Pair197 ext154_enemy_assets[];              // liste de la zone 0x12 (entrée 18 de area_enemy_asset_lists)
struct EnemySet197 { unsigned short type; char _pad[0x46]; };
extern EnemySet197 *map_enemy_sets;                      // 8C47F754 : placements de tous les étages, à la suite
extern unsigned long map_enemy_set_counts[18];           // 8C47F7A0
// @sym 8C47F754 map_enemy_sets
// @sym 8C47F7A0 map_enemy_set_counts
extern long quest_floor_maps_active;                     // 8C527F44
extern unsigned long current_floor;                      // 8C45C904
// @sym 8C527F44 quest_floor_maps_active
// @sym 8C45C904 current_floor

void area_load_enemy_assets(long area);                  // 8C03C730
void area_release_enemy_assets(long area);               // 8C03C758
// @sym 8C03C730 area_load_enemy_assets
// @sym 8C03C758 area_release_enemy_assets

#define ZONE_EP2 0x12
#define FREE_EP2 3
#define QUEST_EP2 2                                      // quête à zones >= 0x12 (phase 148)
#define MAX 48

// chargement des classes de l'épisode 1 -> bit de ext197_keep
static const unsigned long ep1_loads[7] = {
    0x8C0387FC,                                          // 0 TObjEneMoja (Hildebear)
    0x8C04CE34, 0x8C0548A8,                              // 1 TObjGrass, TObjCGrass (Grass Assassin)
    0x8C03769C,                                          // 2 TObjEneShark (Evil Shark)
    0x8C0D46F4,                                          // 3 TObjEneMe3Shinowa (Sinow Beat ; aussi Sinow Berill)
    0x8C0BCD04,                                          // 4 TObjEneSaver (Delsaber)
    0x8C0F491C,                                          // 5 TObjEneDf2Bringer (Chaos Bringer)
};
static const unsigned char ep1_bits[7] = { 0, 1, 1, 2, 3, 4, 5 };

// type d'ennemi DC (table de création de la zone 0x12) -> bit
static long type_bit(unsigned long t) {
    switch (t) {
    case 0x40: return 0;                                 // Hildebear
    case 0x60: return 1;                                 // Grass Assassin
    case 0x63: return 2;                                 // Evil Shark
    case 0x82: case 0xD4: return 3;                      // Sinow Beat ; Sinow Berill (méthodes de Sinow Beat)
    case 0xA0: return 4;                                 // Delsaber
    case 0xA4: return 5;                                 // Chaos Bringer
    }
    return -1;
}

unsigned long ext197_keep(unsigned long floor) {        // bits des classes que les placements de l'étage emploient
    unsigned long first = 0, keep = 0;
    for (unsigned long f = 0; f < floor; f++)
        first += map_enemy_set_counts[f];
    for (unsigned long i = 0; i < map_enemy_set_counts[floor]; i++) {
        long b = type_bit(map_enemy_sets[first + i].type);
        if (b >= 0)
            keep |= 1 << b;
    }
    return keep;
}

Pair197 ext197_lean[MAX];                                // liste réduite en cours (lue par les tests)
long ext197_lean_n = -1;                                // -1 : pas de liste réduite en cours

long ext197_bit(unsigned long load) {                    // bit de la classe, -1 si elle n'est pas de l'épisode 1
    for (long i = 0; i < 7; i++)
        if (ep1_loads[i] == load)
            return ep1_bits[i];
    return -1;
}

void ext197_load(long area) {
    if (area != ZONE_EP2 || (quest_floor_maps_active != FREE_EP2 && quest_floor_maps_active != QUEST_EP2)
        || current_floor >= 18) {
        area_load_enemy_assets(area);
        return;
    }
    unsigned long keep = map_enemy_sets ? ext197_keep(current_floor) : 0x3F;
    long n = 0;
    for (const Pair197 *p = ext154_enemy_assets; p->load && n < MAX; p++) {
        long b = ext197_bit((unsigned long)p->load);
        if (b < 0 || keep >> b & 1)
            ext197_lean[n++] = *p;
    }
    ext197_lean_n = n;
    for (long i = 0; i < n; i++)
        ext197_lean[i].load();
}

void ext197_release(long area) {
    if (area != ZONE_EP2 || ext197_lean_n < 0) {
        area_release_enemy_assets(area);
        return;
    }
    for (long i = ext197_lean_n - 1; i >= 0; i--)
        if (ext197_lean[i].release)
            ext197_lean[i].release();
    ext197_lean_n = -1;
}

// ---- levier D : tampon d'enregistrement des démos (0x20000 octets), alloué par offline_game_init_table[42] ----------------
// Il ne sert qu'aux démos par paquets (modes 20 à 25 : aucun fichier PSO_DEMO sur le disque) et à l'enregistrement en ligne
// (paquets reçus). Hors ligne (séquence 15), on ne l'alloue plus ; en ligne, la fonction du jeu.
extern void *demo_record_buffer;                         // 8C47F720
extern unsigned long demo_record_size;                   // 8C47F724
extern unsigned long demo_playback_active;               // 8C47F728
extern unsigned long demo_mode;                          // 8C47F72C
// @sym 8C47F720 demo_record_buffer
// @sym 8C47F724 demo_record_size
// @sym 8C47F728 demo_playback_active
// @sym 8C47F72C demo_mode
long get_current_sequence(void);                         // 8C01C25C
void demo_record_buffer_init(void);                      // 8C09CE50
void demo_record_buffer_release(void);                   // 8C09CE98
// @sym 8C01C25C get_current_sequence
// @sym 8C09CE50 demo_record_buffer_init
// @sym 8C09CE98 demo_record_buffer_release

#define OFFLINE 15

void ext197_demo_init(void) {
    if (get_current_sequence() != OFFLINE) {
        demo_record_buffer_init();
        return;
    }
    demo_record_buffer = 0;                              // ce que l'init du jeu remet aussi à zéro, sans l'allocation
    demo_record_size = 0;
    demo_playback_active = 0;
    demo_mode = 0;
}

void ext197_demo_release(void) {
    if (demo_record_buffer)
        demo_record_buffer_release();
    demo_record_buffer = 0;
}

}
