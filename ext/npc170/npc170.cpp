// Phase 170 (docs/dc/290-pnj.md) : PNJ équipiers. Trois comportements ajoutés à l'IA d'origine (TNpcPlayer,
// decomp/docs/arch/38-pnj-equipiers.md) :
//   1. de retour en ville (zone 0), le PNJ retrouve ses mates, ses fluids et ses atomiseurs lunaires ;
//   2. si le meneur meurt, un PNJ vivant qui a un atomiseur lunaire court vers lui et l'utilise (6x33, la commande du jeu) ;
//   3. empoisonné, paralysé ou confus, il prend quand même ses mates (PV bas) et ses fluids (PT bas).
//
// Branchements (tools/dc/npc170.py), trois mots de données :
//   8C275084 vtable de TNpcPlayer, run_task          -> npc170_run_task
//   8C10CA0C mot du pool de TNpcPlayer_run_task       -> npc170_decide_mode (au lieu de TNpcPlayer_decide_mode)
//   8C2F9178 table des sous-commandes, 6x69           -> npc170_sub6x69 (atomiseurs à la création)
// Le code n'écrit jamais dans sa propre zone : le chargeur newserv la compare au fichier à chaque connexion.
// @flags -O4

struct Vec3f { float x, y, z; };
struct ItemData { unsigned char data1[12]; unsigned long id; unsigned long data2; };          // 0x14 octets
struct InvItem { signed char a, b; unsigned char equipped, _3; unsigned long c; ItemData data; };   // 0x1C octets

struct TItem {
    char _pad_0000[0x144];
    unsigned long count_xor;             // +0x144 : nombre ^ adresse du champ
};

struct Player {                          // TObjPlayer
    char _pad_0000[0x20];
    unsigned short client_id;            // +0x20
    char _pad_0022[0x34 - 0x22];
    unsigned long entity_flags;          // +0x34 : 0x800 = mort
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                           // +0x3C
    char _pad_0048[0x308 - 0x48];
    short player_type;                   // +0x308 : 3 = PNJ dirigé par cette console
    char _pad_030A[0x310 - 0x30A];
    unsigned long phase_mask;            // +0x310 : 2 = debout
    char _pad_0314[0x350 - 0x314];
    unsigned long player_flags;          // +0x350 : 0x4000 = retour en ville demandé
    char _pad_0354[0x508 - 0x354];
    void *death_task;                    // +0x508 : posé quand la chute est finie
    char _pad_050C[0x5F8 - 0x50C];
    unsigned short npc_leader_client_id; // +0x5F8 : 0xFFFF = PNJ arrêté
    char _pad_05FA[2];
    long npc_param;                      // +0x5FC : modèle, 0 à 63
    char _pad_0600[0xBC4 - 0x600];
    long f_0BC4;                         // +0xBC4
    void *ply_item;                      // +0xBC8
};

struct NpcCtrl {
    char _pad_0000[0x8A];
    unsigned short client_id;            // +0x8A
    unsigned long frame_flags;           // +0x8C
    unsigned long frame_flags2;          // +0x90 : 2 = état, 8 = PV bas, 0x10 = PT bas
    Player *player;                      // +0x94
};

struct TNpcPlayer {
    char _pad_0000[0x38];
    unsigned long ai_param_flags;        // +0x38 : 0x40 = aucune technique
    char _pad_003C[0x66 - 0x3C];
    short dead_frames;                   // +0x66
    char _pad_0068[0x78 - 0x68];
    NpcCtrl *leader_ctrl;                // +0x78
    NpcCtrl *self_ctrl;                  // +0x7C
    long ai_mode;                        // +0x80
    unsigned long ai_flags;              // +0x84
    long busy;                           // +0x88 : 1 = PNJ hostile
};

struct Pkt6x69 {
    unsigned char cmd, size;
    unsigned short id;
    unsigned short leader;               // +0x04
    unsigned short client;               // +0x06
    short mode;                          // +0x08
    short model;                         // +0x0A
};

extern "C" {
void TNpcPlayer_run_task(TNpcPlayer *n);
void TNpcPlayer_decide_mode(TNpcPlayer *n);
void sub6x69_handler(void *pkt);
long TNpcPlayer_refresh_player(NpcCtrl *c);
void TNpcPlayer_reset_frame_flags(TNpcPlayer *n);
void TNpcPlayer_watch_self(TNpcPlayer *n);
long npc_update_anchor_from_leader(TNpcPlayer *n);
void TNpcPlayer_set_mode(TNpcPlayer *n, unsigned long m);
long TNpcPlayer_update(TNpcPlayer *n);
void TNpcPlayer_execute_mode(TNpcPlayer *n);
long get_current_map_area(void);
Player *get_player_by_id(long id);
long player_find_item_id_by_type(Player *p, long a, long b);
long player_can_cast_technique(Player *p, long tech);
void player_send_delete_inventory_item(Player *p, unsigned long id, long n);
void send_6x33_revive_player(unsigned short client, short target);
void *TPlyItem_find_item_by_id(void *inv, unsigned long id);
TItem *TItemList_get_item(void *entry);
void ItemData_clear(ItemData *d);
long alloc_item_id(unsigned short slot);
TItem *item_create_from_item_data(ItemData *d);
void *TObjPlayer_pick_up_item(Player *p, TItem *it);
extern long difficulty;
extern InvItem *npc_items_normal[64];
extern InvItem *npc_items_hard[64];
extern InvItem *npc_items_very_hard[64];
extern InvItem *npc_items_ultimate[64];
}
// @sym 8C10C8C0 TNpcPlayer_run_task
// @sym 8C10CA18 TNpcPlayer_decide_mode
// @sym 8C110984 sub6x69_handler
// @sym 8C10F054 TNpcPlayer_refresh_player
// @sym 8C10DEA0 TNpcPlayer_reset_frame_flags
// @sym 8C10DFCC TNpcPlayer_watch_self
// @sym 8C10D234 npc_update_anchor_from_leader
// @sym 8C110E3C TNpcPlayer_set_mode
// @sym 8C10CECC TNpcPlayer_update
// @sym 8C10D7F4 TNpcPlayer_execute_mode
// @sym 8C032B10 get_current_map_area
// @sym 8C021EF8 get_player_by_id
// @sym 8C02445C player_find_item_id_by_type
// @sym 8C1ECF7C player_can_cast_technique
// @sym 8C02330C player_send_delete_inventory_item
// @sym 8C1ED474 send_6x33_revive_player
// @sym 8C16A5B8 TPlyItem_find_item_by_id
// @sym 8C1698EC TItemList_get_item
// @sym 8C1C833C ItemData_clear
// @sym 8C1952C8 alloc_item_id
// @sym 8C1635AC item_create_from_item_data
// @sym 8C0230E4 TObjPlayer_pick_up_item
// @sym 8C480EC0 difficulty
// @sym 8C319CF8 npc_items_normal
// @sym 8C31B218 npc_items_hard
// @sym 8C31B318 npc_items_very_hard
// @sym 8C31B418 npc_items_ultimate

#define DEAD          0x800
#define AI_REFILLED   0x40000000         // bit libre de ai_flags : réserve déjà refaite par cette IA
#define REACH_SQ      (45.0f * 45.0f)    // le PNJ s'arrête de lui-même entre 25 et 40 du meneur
#define REVIVE_DELAY  60                 // images après la chute

// Atomiseurs lunaires par PNJ (mot écrit par l'outil ; non nul, donc en .data ; 0 se règle dans l'outil par -1).
extern "C" long npc170_atomizers = 3;

// Pile d'outils (3, kind) du PNJ remise à n ; recréée si elle a été vidée (le jeu détruit une pile à zéro).
static void set_stack(Player *p, const ItemData *model, long n) {
    long id = player_find_item_id_by_type(p, 3, model->data1[1]);
    if (id != -1) {
        void *e = TPlyItem_find_item_by_id(p->ply_item, id);
        TItem *it = e ? TItemList_get_item(e) : 0;
        if (it)
            it->count_xor = (unsigned long)&it->count_xor ^ n;
        return;
    }
    ItemData d = *model;
    d.data1[5] = n;
    d.id = alloc_item_id(p->client_id);
    TItem *it = item_create_from_item_data(&d);
    if (it)
        TObjPlayer_pick_up_item(p, it);
}

static void give_atomizers(Player *p) {
    if (npc170_atomizers > 0) {
        ItemData d;
        ItemData_clear(&d);
        d.data1[0] = 3;
        d.data1[1] = 4;
        set_stack(p, &d, npc170_atomizers);
    }
}

static void refill(Player *p) {
    unsigned long model = p->npc_param;
    if (model < 64) {
        InvItem *e;
        switch (difficulty) {
        case 1: e = npc_items_hard[model]; break;
        case 2: e = npc_items_very_hard[model]; break;
        case 3: e = npc_items_ultimate[model]; break;
        default: e = npc_items_normal[model]; break;
        }
        for (long i = 0; i < 5; i++, e++)
            if (e->data.data1[0] == 3 && e->data.data1[5] != 0)
                set_stack(p, &e->data, e->data.data1[5]);
    }
    give_atomizers(p);
}

// Meneur mort : vrai si ce PNJ s'en occupe (l'IA d'origine ne ferait rien cette image).
static long rescue(TNpcPlayer *n, Player *leader, Player *self) {
    if (leader->death_task == 0 || (leader->player_flags & 0x4004))
        return 0;
    long id = player_find_item_id_by_type(self, 3, 4);
    if (id == -1)
        return 0;
    TNpcPlayer_reset_frame_flags(n);
    if (n->dead_frames < 0x7F00)
        n->dead_frames++;
    float dx = leader->pos.x - self->pos.x;
    float dz = leader->pos.z - self->pos.z;
    if (dx * dx + dz * dz <= REACH_SQ) {
        TNpcPlayer_set_mode(n, 0);
        // un PNJ à la fois : chaque place a son image, toutes les 32 (un seul atomiseur dépensé)
        if (n->dead_frames >= REVIVE_DELAY && (self->phase_mask & 2)
            && (n->dead_frames & 31) == ((self->client_id & 3) << 3)) {
            send_6x33_revive_player(self->client_id, leader->client_id);
            player_send_delete_inventory_item(self, id, 1);
        }
        return 1;
    }
    TNpcPlayer_watch_self(n);
    npc_update_anchor_from_leader(n);
    TNpcPlayer_set_mode(n, 1);
    TNpcPlayer_update(n);
    TNpcPlayer_execute_mode(n);
    return 1;
}

extern "C" void npc170_run_task(TNpcPlayer *n) {
    if (n->leader_ctrl && n->self_ctrl && !n->busy
        && !TNpcPlayer_refresh_player(n->leader_ctrl) && !TNpcPlayer_refresh_player(n->self_ctrl)) {
        Player *self = n->self_ctrl->player;
        Player *leader = n->leader_ctrl->player;
        if (self->player_type == 3 && self->f_0BC4 == 0 && self->npc_leader_client_id != 0xFFFF) {
            if (!(n->ai_flags & AI_REFILLED)) {
                n->ai_flags |= AI_REFILLED;
                if (get_current_map_area() == 0)
                    refill(self);
            }
            if ((leader->entity_flags & DEAD) && !(self->entity_flags & DEAD) && rescue(n, leader, self))
                return;
        }
    }
    TNpcPlayer_run_task(n);
}

// L'IA d'origine traite l'état d'abord et, sans Anti, s'arrête là. Ici : mate si les PV sont bas, fluid si les PT
// sont bas et qu'Anti est impossible ; le bit « état » de cette image est retiré, la suite est celle d'origine.
extern "C" void npc170_decide_mode(TNpcPlayer *n) {
    NpcCtrl *c = n->self_ctrl;
    unsigned long f = c->frame_flags2;
    if (f & 2) {
        long item = 0;
        if (f & 8)
            item = player_find_item_id_by_type(c->player, 3, 0) != -1;
        if (!item && (f & 0x18) == 0x10
            && ((n->ai_param_flags & 0x40) || !player_can_cast_technique(c->player, 16)))
            item = player_find_item_id_by_type(c->player, 3, 1) != -1;
        if (item)
            c->frame_flags2 = f & ~2;
    }
    TNpcPlayer_decide_mode(n);
}

extern "C" void npc170_sub6x69(Pkt6x69 *pkt) {
    sub6x69_handler(pkt);
    if (pkt->mode == 0 && pkt->leader != 0xFFFF && pkt->client < 4) {
        Player *p = get_player_by_id(pkt->client);
        if (p && p->player_type == 3)
            give_atomizers(p);
    }
}
