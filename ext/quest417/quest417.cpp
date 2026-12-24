// @flags -O4
// Phase 417 (docs/dc/517-boutique-gallon.md) : opcodes neufs du DC pour q204 « Gallon's Shop ». Le script reste celui du GC.
//   F8E9 item_open 0      (GC F92A) : ouvre la liste du sac.
//   F8E3 item_pick o      (GC F92C) : attend le choix ; R[o] = id de l'objet choisi, -1 si annulé ou sac vide.
//   F8E4 item_info i o    (GC F93A) : R[o..o+11] = data1 de l'objet d'id R[i] ; R[o] = -1 s'il n'existe pas.
//   F8E5 item_remove i    (GC F939) : retire l'objet d'id R[i] (déséquipé d'abord).
//   F8E6 pad_held j o     (GC F8DE) : R[o] = boutons tenus de la manette du joueur local.
//   F8E7 guildcards o     (GC F91E) : R[o] = nombre de cartes de guilde rangées.
// F8E3 attend sans état de plus dans TQuestThread : tant que la liste est ouverte, l'opcode recule quest_pc sur lui-même et
// rend la main (état 1, comme sync). La liste est rangée dans quest_list_window : le contexte du fil la garde et la ferme.
extern "C" {

struct ItemData { unsigned char data1[12]; long id; unsigned char data2[4]; };
struct Menu { char _pad_0000[0x80]; unsigned short flags; };       // +0x80 : 2 validé, 4 annulé
struct Pad { unsigned long on; };
struct GuildCard { char _pad_0000[0x79]; char present; char _pad_007A[6]; };
struct GuildCardList { long f_0000; GuildCard cards[100]; };

extern long *quest_registers;                            // 8C4EBF08
extern Menu *quest_list_window;                          // 8C4EBF14
extern long quest_pc;                                    // 8C4EBF20
extern long quest_thread_state;                          // 8C4EBF28
extern long local_slot;                                  // 8C428D48
extern Pad pad_state0;                                   // 8C42D6C0
extern GuildCardList *guild_card_file;                   // 8C4EC4E8
char *get_player_by_id(unsigned long id);                // 8C021EF8
void *get_item_by_id(long id);                           // 8C074838
long TPlyItem_collect_items(void *ply_item, void **out); // 8C16AB64
Menu *TWindowMenuIconLine_create_list(const char *title, long n);       // 8C1A008C
void TWindowMenuIconLine_add_item_object(Menu *m, void *o, long v);     // 8C1CDC74
void TWindowMenuIconLine_update_scroll_range(Menu *m);                  // 8C1CE1B0
long TWindowMenuIconLine_get_cursor_value(Menu *m);                     // 8C1CE200
void TWindowBase_close_and_destroy(void *w);                            // 8C0DCB58
void player_send_delete_item_6x29(void *p, long id, long n);            // 8C023B3C
void player_send_unequip_item(void *p, long id);                        // 8C022538
void *TObjPlayer_get_equipped_item(void *inv, long slot);               // 8C03B8A0
// @sym 8C4EBF08 quest_registers
// @sym 8C4EBF14 quest_list_window
// @sym 8C4EBF20 quest_pc
// @sym 8C4EBF28 quest_thread_state
// @sym 8C428D48 local_slot
// @sym 8C42D6C0 pad_state0
// @sym 8C4EC4E8 guild_card_file
// @sym 8C021EF8 get_player_by_id
// @sym 8C074838 get_item_by_id
// @sym 8C16AB64 TPlyItem_collect_items
// @sym 8C1A008C TWindowMenuIconLine_create_list
// @sym 8C1CDC74 TWindowMenuIconLine_add_item_object
// @sym 8C1CE1B0 TWindowMenuIconLine_update_scroll_range
// @sym 8C1CE200 TWindowMenuIconLine_get_cursor_value
// @sym 8C0DCB58 TWindowBase_close_and_destroy
// @sym 8C023B3C player_send_delete_item_6x29
// @sym 8C022538 player_send_unequip_item
// @sym 8C03B8A0 TObjPlayer_get_equipped_item

#define PLY_ITEM(p) (*(void **)((p) + 0xBC8))
#define ITEM_ID(o)  (*(long *)((char *)(o) + 0xE8))
#define PICK_SIZE   3                                    /* F8 E3 o */

typedef long (*GetSlot)(void *o);
typedef long (*GetData)(void *o, ItemData *d);
#define VT(o, k) ((*(void ***)((char *)(o) + 0x18))[2 + (k)])   /* table des méthodes : deux mots, puis les slots */

long ext417_ids[31];

// L'ouverture écrase quest_list_window (comme qop_51_list) : un fil peut naître avec une fenêtre périmée dans son contexte.
void ext417_op_open(unsigned char) {
    void *objs[31];
    long n, i;
    Menu *m;
    char *p = get_player_by_id(local_slot);
    quest_list_window = 0;
    n = p ? TPlyItem_collect_items(PLY_ITEM(p), objs) : 0;
    if (n <= 0)
        return;
    m = TWindowMenuIconLine_create_list("Items", n);
    for (i = 0; i < n; i++) {
        ext417_ids[i] = ITEM_ID(objs[i]);
        TWindowMenuIconLine_add_item_object(m, objs[i], i);
    }
    TWindowMenuIconLine_update_scroll_range(m);
    quest_list_window = m;
}

void ext417_op_pick(unsigned char o) {
    long r = -1;
    Menu *m = quest_list_window;
    if (m) {
        if (!(m->flags & 6)) {
            quest_pc -= PICK_SIZE;
            quest_thread_state = 1;
            return;
        }
        if (!(m->flags & 4))
            r = ext417_ids[TWindowMenuIconLine_get_cursor_value(m)];
        TWindowBase_close_and_destroy(m);
        quest_list_window = 0;
    }
    quest_registers[o] = r;
}

void ext417_op_info(unsigned char i, unsigned char o) {
    ItemData d;
    long k;
    void *it = get_item_by_id(quest_registers[i]);
    if (!it || !((GetData)VT(it, 31))(it, &d)) {
        quest_registers[o] = -1;
        return;
    }
    for (k = 0; k < 12; k++)
        quest_registers[(unsigned char)(o + k)] = d.data1[k];
}

void ext417_op_remove(unsigned char i) {
    long id = quest_registers[i];
    char *p = get_player_by_id(local_slot);
    void *it = get_item_by_id(id);
    if (!p || !it)
        return;
    if (TObjPlayer_get_equipped_item(p + 0xBCC, (short)((GetSlot)VT(it, 30))(it)) == it)
        player_send_unequip_item(p, id);
    player_send_delete_item_6x29(p, id, 1);
}

void ext417_op_pad(unsigned char j, unsigned char o) {
    (void)j;                                             // le script n'emploie que la manette 0
    quest_registers[o] = pad_state0.on;
}

void ext417_op_cards(unsigned char o) {
    long k, n = 0;
    if (guild_card_file)
        for (k = 0; k < 100; k++)
            n += guild_card_file->cards[k].present & 1;
    quest_registers[o] = n;
}

}
