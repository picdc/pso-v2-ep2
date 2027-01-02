// Phases 406 à 408 (docs/dc/505-guichet-pnj.md, 508) : recruter un PNJ équipier au guichet de la guilde.
// Phase 492 (docs/dc/638-pnj-places-reservees.md) : pendant une quête, jamais sur une place que son script prend pour ses PNJ.
//
// THunterGuildSeqOnline_Server (8C2088F8, le chef de l'équipe) : trois mots du pool de update_state.
//   8C208AB8 open_member_check -> ext406_ouvrir    remise à zéro du menu, une fois par séquence
//   8C208AC0 open_quest_list   -> ext406_liste     « Quests / Recruit a partner » avant la liste
//   8C208ACC ask_cancel_quest  -> ext406_annuler   le même menu pendant une quête
//   8C208CE4, 8C21DE84 quest_counter_members_ready -> ext406_prets   un PNJ éloigné ne bloque plus les quêtes
// Le choix envoie au serveur le texte « $npc N », comme au clavier ; le serveur répond par 6x69.
// Hors ligne, THunterGuildSeqOffline (8C159600) ; le 6x69 est créé ici, comme le font les quêtes.
//   8C159798 open_counter      -> ext408_ouvrir
//   8C1597A4 open_quest_list   -> ext408_liste
//   8C1597A0 ask_cancel_quest  -> ext408_annuler   pendant une quête (phase 492)
// Place : la dernière libre de 3 vers 1, hors des places de la quête (ext492_places) ; en ligne, envoyée au serveur (« $npc N P »).
//   8C110B74 npc_prepare_template (sub6x69_handler) -> ext407_modele   niveau du joueur pour le PNJ demandé ici
//   8C110B78 TObjPlayer_create (sub6x69_handler)    -> ext407_creer    il arrive derrière le joueur
// Phase 499 (docs/dc/645-pnj-equipement.md) : arme, armure et bouclier selon le niveau, lus dans l'ItemPMT ; techniques selon le
// niveau ; douze PNJ, dont trois modèles réécrits en HUcaseal, RAmarl et FOmar par tools/dc/guichet406.py.
// @flags -O4 -cw_inline noauto

struct Vec2 { float x, y; };
struct ItemData { unsigned char data1[12]; unsigned long id; unsigned long data2; };                  // 0x14 octets
struct InvItem { signed char a, b; unsigned char equipped, _3; unsigned long c; ItemData data; };     // 0x1C octets
struct ChatOpt { unsigned long a, b; };

struct Fenetre {
    char _pad_0000[0x80];
    unsigned short state;                // +0x80 : 2 validé, 4 annulé
};
struct Stats { char _pad_0000[0x18]; long level; };
struct Player {                          // TObjPlayer
    char _pad_0000[0x3C];
    float x, y, z;                       // +0x3C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                        // +0x64
    char _pad_0068[0x184 - 0x68];
    Stats *stats;                        // +0x184
    char _pad_0188[0x308 - 0x188];
    short player_type;                   // +0x308 : 2 = joueur distant, 3 = PNJ dirigé par cette console
    char _pad_030A[0x37C - 0x30A];
    long floor;                          // +0x37C
    char _pad_0380[0x3A4 - 0x380];
    float fx, fy, fz;                    // +0x3A4 : direction du regard
};
struct Sequence {                        // THunterGuildSeqOnline_Server
    char _pad_0000[0x24];
    long state;                          // +0x24
    char _pad_0028[0x34 - 0x28];
    long outcome;                        // +0x34
    char _pad_0038[4];
    long exit_action;                    // +0x3C : THunterGuildSeqOffline
};
struct Pkt6x69 {
    unsigned char cmd, size;
    unsigned short _2, leader, client;   // +0x04, +0x06
    short mode, model;                   // +0x08, +0x0A
};
struct QuestData { char _pad_0000[0xAC]; unsigned char *entete; };   // TQuestData : +0xAC, en-tête du script chargé
struct Place492 { unsigned short numero, masque; };                  // numéro de l'en-tête (+0x12), bit k : place k
struct Reglage {                         // npc_ai_params_table, 0x28 octets
    unsigned short _0, level;
    unsigned long flags;                 // +0x04 : 4 Foie, 8 Barta, 0x10 Zonde, 0x40 aucune technique
    char _pad_0008[0x20 - 0x08];
    unsigned char tech_level;            // +0x20 : attaque, copiée par le constructeur de TNpcPlayer (à chaque étage)
    unsigned char support_level;         // +0x21 : Resta et Anti
    char _pad_0022[0x28 - 0x22];
};
struct Stats7 { short atp, mst, evp, hp, dfp, ata, lck; };
struct ArmePmt { unsigned long id; short equip; unsigned short atp_min, atp_max, atp_req, mst_req, ata_req; };   // ItemPMT, arme
struct ArmurePmt { unsigned long id; unsigned short dfp, evp; unsigned char _8, _9; short equip; unsigned char niveau; };
struct TablePmt { long count; char *entries; };
struct RacinePmt { char _pad_0000[8]; TablePmt *armures; };   // +0x08 : armures (1), boucliers (2)

extern "C" {
void srv_open_member_check(Sequence *s);
void srv_open_quest_list(Sequence *s);
void srv_ask_cancel_quest(Sequence *s);
void off_open_counter(Sequence *s);
void off_open_quest_list(Sequence *s);
void off_ask_cancel_quest(Sequence *s);
void send_subcommand(void *p);
void shop_message_show_guild(long id, long a);
void shop_message_show_text(const char *s, long a);
long shop_message_window_is_idle(void);
Fenetre *TWindowMenuIconLine_create_list_64(const char *title);
void TWindowMenuIconLine_add_icon_item(Fenetre *w, long icon, const char *text, long value);
void TWindowMenuIconLine_update_scroll_range(Fenetre *w);
long TWindowMenuIconLine_get_cursor_value(Fenetre *w);
Fenetre *TWindowMessage_create(Vec2 *pos, Vec2 *size, long a);
void TWindowMessage_set_text(Fenetre *w, const char *text, long n);
void TWindowBase_close_and_destroy(Fenetre *w);
void TProtocol_send_chat(void *p, const char *text, ChatOpt o);
Player *get_player_by_id(long id);
void item_get_display_name(ItemData *d, char *buf);
long sprintf(char *d, const char *f, ...);
unsigned char *npc_prepare_template(long model);
void *item_get_pmt_entry(ItemData *d);
long item_is_rare(ItemData *d);
void class_stats_add_level_gains(signed char cls, long level, Stats7 *out);
extern RacinePmt *item_pmt_root;
void char_file_set_level(signed char cls, unsigned char *d, long level);
void *TObjPlayer_create(unsigned long id, unsigned long type, void *data);
void player_set_spawn_point(unsigned short client, long angle, float x, float y, float z);
long quest_counter_members_ready(void);
extern void *root_protocol;
extern QuestData *quest_data;
extern long is_in_quest, difficulty, local_slot, leader_slot;
extern unsigned long language;
extern InvItem *npc_items_normal[64], *npc_items_hard[64], *npc_items_very_hard[64], *npc_items_ultimate[64];
extern Reglage npc_ai_params_table[64];
}
// @sym 8C208B00 srv_open_member_check
// @sym 8C209008 srv_open_quest_list
// @sym 8C208DD0 srv_ask_cancel_quest
// @sym 8C1597D4 off_open_counter
// @sym 8C159A50 off_open_quest_list
// @sym 8C159918 off_ask_cancel_quest
// @sym 8C036BEC send_subcommand
// @sym 8C2210D4 shop_message_show_guild
// @sym 8C22107C shop_message_show_text
// @sym 8C221174 shop_message_window_is_idle
// @sym 8C1A0080 TWindowMenuIconLine_create_list_64
// @sym 8C1A0148 TWindowMenuIconLine_add_icon_item
// @sym 8C1CE1B0 TWindowMenuIconLine_update_scroll_range
// @sym 8C1CE200 TWindowMenuIconLine_get_cursor_value
// @sym 8C119A9C TWindowMessage_create
// @sym 8C119B2C TWindowMessage_set_text
// @sym 8C0DCB58 TWindowBase_close_and_destroy
// @sym 8C02E95C TProtocol_send_chat
// @sym 8C021EF8 get_player_by_id
// @sym 8C1C7C74 item_get_display_name
// @sym 8C12B410 sprintf
// @sym 8C10C04C npc_prepare_template
// @sym 8C1C7BC0 item_get_pmt_entry
// @sym 8C1C8564 item_is_rare
// @sym 8C025178 class_stats_add_level_gains
// @sym 8C4EB5A4 item_pmt_root
// @sym 8C027B60 char_file_set_level
// @sym 8C01E790 TObjPlayer_create
// @sym 8C03BE90 player_set_spawn_point
// @sym 8C25BE3C quest_counter_members_ready
// @sym 8C428D58 leader_slot
// @sym 8C429500 root_protocol
// @sym 8C4ED300 is_in_quest
// @sym 8C4EC020 quest_data
// @sym 8C477C88 language
// @sym 8C480EC0 difficulty
// @sym 8C428D48 local_slot
// @sym 8C319CF8 npc_items_normal
// @sym 8C31B218 npc_items_hard
// @sym 8C31B318 npc_items_very_hard
// @sym 8C31B418 npc_items_ultimate
// @sym 8C317898 npc_ai_params_table

struct Recrue { long model; const char *name, *cls; unsigned char famille, classe, cflags, _3; };

extern "C" {
// Un PNJ par classe (doc 504 §6, doc 645). Le modèle est le numéro de « $npc » ; le reste est lu dans les tables du jeu.
// famille : groupe d'armes non rares (00 XX YY) dont le PNJ reçoit le meilleur cran portable (doc 645 §2) ; classe et drapeaux
// de classe (+0x31, +0x34) de son modèle, pour la fiche (contrôlés par tests/test_guichet499.py).
// Les trois dernières lignes : modèles réécrits par tools/dc/guichet406.py (noms : sa table NOMS) ; sans les classes GC,
// ext406_nombre vaut 9.
Recrue ext406_recrues[12] = {
    {10, "Ash", "HUmar", 1, 0, 0x25}, {11, "Sue", "HUnewearl", 3, 1, 0x2A}, {12, "Kireek", "HUcast", 2, 2, 0x31},
    {13, "Bernie", "RAmar", 6, 3, 0x45}, {14, "Gilliam", "RAcast", 9, 4, 0x51}, {37, "Elenor", "RAcaseal", 9, 5, 0x52},
    {16, "Alicia", "FOmarl", 10, 6, 0x86}, {17, "Montague", "FOnewm", 6, 7, 0x89}, {42, "Karen", "FOnewearl", 10, 8, 0x8A},
    {46, "Caseal", "HUcaseal", 4, 9, 0x32}, {55, "Marl", "RAmarl", 7, 11, 0x46}, {57, "Fomar", "FOmar", 11, 10, 0x85},
};
long ext406_nombre = 12;                 // écrit par l'outil (9 sans les classes GC) ; non nul, donc en .data
unsigned short ext499_origine[12];       // niveaux de techniques du modèle (attaque | soutien << 8) + 1, 0 : pas encore lus
// 1 : niveau du joueur ; 2 : niveau du modèle (mot écrit par tools/dc/guichet406.py ; non nul, donc en .data).
long ext407_niveau = 1;
// Places prises par les PNJ des scripts de quête, terminée par 0xFFFF. La ligne est écrite à la construction par
// tools/dc/guichet406.py (tools/dc/pnj492.py : quêtes du disque construit et quêtes servies). Ici, vide.
Place492 ext492_places[64] = {{0xFFFF, 0}};
// « The team is full for this quest. », langues du jeu (J, E, G, F, S).
const char *ext492_plein[5] = {          // pas « const » : le symbole reste visible (liaison externe)
    "\x82""\xB1""\x82""\xCC""\x83""N\x83""G\x83""X\x83""g\x82""\xC5""\x82""\xCD""\n\x83""`\x81""[\x83""\x80""\x82""\xAA""\x82""\xA2""\x82""\xC1""\x82""\xCF""\x82""\xA2""\x82""\xC5""\x82""\xB7""\x81""B",
    "The team is full\nfor this quest.",
    "F\xFC""r diese Quest ist\ndas Team voll.",
    "L'\xE9""quipe est compl\xE8""te\npour cette qu\xEA""te.",
    "El equipo est\xE1"" completo\npara esta misi\xF3""n.",
};

long ext406_phase;                       // 0 ouvrir, 1 premier menu, 2 liste, 3 question d'origine
long ext406_hors_ligne;
long ext406_curseur;
Fenetre *ext406_menu, *ext406_fiche;
long ext407_attendu;                     // modèle + 1 demandé au serveur, 0 : aucun
long ext407_ici;                         // la création en cours est celle d'un PNJ demandé ici
char ext406_texte[256];
char ext406_commande[16];                // « $npc N P » envoyé au serveur
}

#define NOMBRE ext406_nombre

static void fermer(void) {
    if (ext406_fiche)
        TWindowBase_close_and_destroy(ext406_fiche);
    if (ext406_menu)
        TWindowBase_close_and_destroy(ext406_menu);
    ext406_fiche = ext406_menu = 0;
}

// Niveau affiché moins un, comme dans les fiches du jeu.
static long niveau(long model) {
    long d = difficulty, n;
    Player *p;
    if (ext407_niveau == 1 && (p = get_player_by_id(local_slot)) != 0)
        return p->stats->level;
    n = npc_ai_params_table[model].level + (d == 3 ? 150 : d * 25);
    return n > 198 ? 198 : n;
}

// ---- phase 499 : équipement et techniques selon le niveau (doc 645) --------------------------------------------------------

// Même test que 8C163760 player_matches_equip_flags, sur les drapeaux de classe du modèle (+0x34 de l'apparence).
static long portable(unsigned long c, long f) {
    if (!(f & (c & 0x20 ? 1 : c & 0x40 ? 2 : 4)))
        return 0;
    if ((c & 0x10 && !(f & 0x10)) || (!(c & 0x10) && c & 8 && !(f & 0x20)) || (!(c & 0x18) && c & 4 && !(f & 8)))
        return 0;
    if ((c & 1 && !(f & 0x40)) || (!(c & 1) && c & 2 && !(f & 0x80)))
        return 0;
    return 1;
}

// Force d'un objet : ATP max d'une arme, DFP + EVP d'une armure ou d'un bouclier ; -1 sans entrée.
static long force(ItemData *d) {
    void *e = item_get_pmt_entry(d);
    if (!e)
        return -1;
    if (d->data1[0] == 0)
        return ((ArmePmt *)e)->atp_max;
    return ((ArmurePmt *)e)->dfp + ((ArmurePmt *)e)->evp;
}

// Le meilleur objet non rare du groupe (type 0 : famille d'armes, crans 0 à 4 ; type 1 : armures 1 ou boucliers 2) que le PNJ peut
// porter (classe, ATP/MST/ATA, niveau) ; remplace *d sauf si *d est rare et au moins aussi fort. Rien de portable : *d reste.
static void meilleur(ItemData *d, long type, long groupe, unsigned long cflags, long lv, Stats7 *s) {
    ItemData c;
    long k, n, f, best = -1, choix = 0;
    if (type == 0)
        n = 5;
    else
        n = item_pmt_root->armures[groupe - 1].count;
    for (k = 0; k < n; k++) {
        for (f = 0; f < 12; f++)
            c.data1[f] = 0;
        c.data1[0] = type;
        c.data1[1] = groupe;
        c.data1[2] = k;
        void *e = item_get_pmt_entry(&c);
        if (!e || item_is_rare(&c))
            continue;
        if (type == 0) {
            ArmePmt *a = (ArmePmt *)e;
            if (!portable(cflags, a->equip) || s->atp < a->atp_req || s->mst < a->mst_req || s->ata < a->ata_req)
                continue;
        } else {
            ArmurePmt *a = (ArmurePmt *)e;
            if (!portable(cflags, a->equip) || a->niveau > lv)
                continue;
        }
        f = force(&c);
        if (f >= best) {
            best = f;
            choix = k;
        }
    }
    if (best < 0 || (item_is_rare(d) && force(d) >= best))
        return;
    for (f = 0; f < 12; f++)
        d->data1[f] = 0;
    d->data1[0] = type;
    d->data1[1] = groupe;
    d->data1[2] = choix;
}

// Arme, armure et bouclier du PNJ i au niveau lv (inventaire de 5 objets à d + 4, comme 8C028430).
static void equiper(unsigned char *d, long i, long lv) {
    Stats7 s;
    signed char cls = d[0x370 + 0x31];
    unsigned long cf = *(unsigned long *)(d + 0x370 + 0x34);
    InvItem *it = (InvItem *)(d + 4);
    class_stats_add_level_gains(cls, lv, &s);
    for (long k = 0; k < d[0] && k < 5; k++, it++) {
        unsigned char *b = it->data.data1;
        if (b[0] == 0)
            meilleur(&it->data, 0, ext406_recrues[i].famille, cf, lv, &s);
        else if (b[0] == 1 && (b[1] == 1 || b[1] == 2))
            meilleur(&it->data, 1, b[1], cf, lv, &s);
    }
}

// Niveau de technique (interne) d'un PNJ au niveau lv : niveau affiché / 6 (forces, plafond 30) ou / 12 (chasseurs et
// rôdeurs, plafond 15), arrondi au-dessus ; les plafonds de 8C02CBB0 player_set_technique_level_cap en Ver.2.
static long technique(unsigned long cflags, long lv) {
    long t = cflags & 0x80 ? (lv + 6) / 6 : (lv + 12) / 12;
    long m = cflags & 0x80 ? 30 : 15;
    return (t > m ? m : t < 1 ? 1 : t) - 1;
}

static long recrue(long model) {
    for (long i = 0; i < NOMBRE; i++)
        if (ext406_recrues[i].model == model)
            return i;
    return -1;
}

// Le constructeur de TNpcPlayer lit les niveaux dans npc_ai_params_table (à la création, puis à chaque étage). Recrue du guichet :
// niveaux selon le sien ; toute autre création de ce modèle (quête, « $npc » au clavier) : ceux du modèle, remis.
static void techniques(long i, unsigned long cflags, long lv, long guichet) {
    Reglage *g = &npc_ai_params_table[ext406_recrues[i].model];
    if (!ext499_origine[i])
        ext499_origine[i] = (g->tech_level | g->support_level << 8) + 1;
    if (guichet && !(g->flags & 0x40)) {
        g->tech_level = g->support_level = technique(cflags, lv);
    } else {
        g->tech_level = (ext499_origine[i] - 1) & 0xFF;
        g->support_level = (ext499_origine[i] - 1) >> 8;
    }
}

static void fiche(long i) {
    Recrue *r = &ext406_recrues[i];
    Reglage *g = &npc_ai_params_table[r->model];
    InvItem **t = difficulty == 0 ? npc_items_normal : difficulty == 1 ? npc_items_hard
                : difficulty == 2 ? npc_items_very_hard : npc_items_ultimate;
    char *o = ext406_texte;
    char nom[128];
    Stats7 s;
    ItemData arme = t[r->model]->data;   // premier objet des tables : l'arme
    signed char cls = r->classe;
    unsigned long cf = r->cflags;
    long lv = niveau(r->model);
    class_stats_add_level_gains(cls, lv, &s);
    if (arme.data1[0] == 0)
        meilleur(&arme, 0, r->famille, cf, lv, &s);
    item_get_display_name(&arme, nom);
    o += sprintf(o, "%s  Lv %d\n%s\n", r->cls, lv + 1, nom);
    if (g->flags & 0x40)
        sprintf(o, "No techniques");
    else
        sprintf(o, "%s Lv %d", g->flags & 4 ? "Foie" : g->flags & 8 ? "Barta" : "Zonde", technique(cf, lv) + 1);
    TWindowMessage_set_text(ext406_fiche, ext406_texte, 0x80);
}

static void ouvrir_menu(void) {
    shop_message_show_text("What can I do\nfor you?", 1);
    ext406_menu = TWindowMenuIconLine_create_list_64("Hunter's Guild");
    TWindowMenuIconLine_add_icon_item(ext406_menu, 23, is_in_quest ? "Current quest" : "Quests", 0);
    TWindowMenuIconLine_add_icon_item(ext406_menu, 23, "Recruit a partner", 1);
    TWindowMenuIconLine_update_scroll_range(ext406_menu);
    ext406_phase = 1;
}

static void ouvrir_liste(void) {
    Vec2 pos = {395.0f, 256.0f};
    Vec2 size = {238.0f, 188.0f};
    shop_message_show_text("Who would you\nlike to recruit?", 1);
    ext406_menu = TWindowMenuIconLine_create_list_64("Partners");
    for (long i = 0; i < NOMBRE; i++)
        TWindowMenuIconLine_add_icon_item(ext406_menu, 23, ext406_recrues[i].name, i);
    TWindowMenuIconLine_update_scroll_range(ext406_menu);
    ext406_fiche = TWindowMessage_create(&pos, &size, 1);
    ext406_curseur = 0;
    fiche(0);
    ext406_phase = 2;
}

// Fin de la conversation : le message reste affiché, le joueur valide, la séquence se ferme (état 12 ou 5, comme B dans la liste).
static void finir(Sequence *s) {
    if (ext406_hors_ligne) {
        s->exit_action = 0;
        s->state = 5;
    } else {
        s->outcome = 0;
        s->state = 12;
    }
    ext406_phase = 0;
}

// Places que la quête en cours prend pour ses PNJ (bit k : place k) ; 0 hors quête ou quête sans PNJ.
static long masque(void) {
    Place492 *p;
    unsigned short n;
    if (!is_in_quest || !quest_data || !quest_data->entete)
        return 0;
    n = quest_data->entete[0x12] | quest_data->entete[0x13] << 8;   // octets : l'alignement du tampon n'est pas garanti
    for (p = ext492_places; p->numero != 0xFFFF; p++)
        if (p->numero == n)
            return p->masque;
    return 0;
}

// La dernière place libre de 3 vers 1, hors de celles de la quête ; 0 : aucune.
extern "C" long ext492_place(void) {
    long k, m = masque();
    for (k = 3; k > 0; k--)
        if (!get_player_by_id(k) && !(m >> k & 1))
            return k;
    return 0;
}

// Raison de ne pas recruter, ou 0.
static const char *refus(void) {
    long i, pris = 0, humain = 0;
    for (i = 0; i < 4; i++) {
        Player *p = get_player_by_id(i);
        if (p) {
            pris++;
            if (p->player_type == 2)
                humain = 1;
        }
    }
    if (pris == 4)
        return "Your team is full.";
    if (humain)                          // règle du serveur : un seul joueur humain
        return "Partners only join\nhunters who are alone.";
    if (!ext492_place())                 // phase 492 : les places libres sont celles des PNJ de la quête
        return ext492_plein[language < 5 ? language : 1];
    return 0;
}

static void recruter(long i) {
    Recrue *r = &ext406_recrues[i];
    ext407_attendu = r->model + 1;
    long p = ext492_place();             // refus() a vu une place libre
    if (ext406_hors_ligne) {
        Pkt6x69 k;
        k.cmd = 0x69;
        k.size = 3;
        k._2 = 0;
        k.leader = local_slot;
        k.client = p;
        k.mode = 0;
        k.model = r->model;
        send_subcommand(&k);
    } else {
        ChatOpt o = {0, 0};
        if (is_in_quest)                 // la place choisie ici ; hors quête, celle du serveur (la même : 3 vers 1)
            sprintf(ext406_commande, "$npc %d %d", r->model, p);
        else
            sprintf(ext406_commande, "$npc %d", r->model);
        TProtocol_send_chat(root_protocol, ext406_commande, o);
    }
    sprintf(ext406_texte, "%s will\njoin your team.", r->name);
    shop_message_show_text(ext406_texte, 1);
}

// Une image du menu ; rend 1 quand le joueur a choisi les quêtes.
static long menu(Sequence *s) {
    const char *non;
    long c;
    if (ext406_phase == 0) {
        ouvrir_menu();
        return 0;
    }
    if (!shop_message_window_is_idle())
        return 0;
    c = TWindowMenuIconLine_get_cursor_value(ext406_menu);
    if (ext406_phase == 2 && c != ext406_curseur) {
        ext406_curseur = c;
        fiche(c);
    }
    if (ext406_menu->state & 2) {
        fermer();
        if (ext406_phase == 2) {
            recruter(c);
            finir(s);
        } else if (c == 0) {
            ext406_phase = 0;
            return 1;
        } else if ((non = refus()) != 0) {
            shop_message_show_text(non, 1);
            finir(s);
        } else {
            ouvrir_liste();
        }
    } else if (ext406_menu->state & 4) {
        fermer();
        if (ext406_phase == 2) {
            ext406_phase = 0;            // retour au premier menu
        } else {
            shop_message_show_guild(12, 1);
            finir(s);
        }
    }
    return 0;
}

static void remise(long hors_ligne) {
    ext406_hors_ligne = hors_ligne;
    ext406_phase = 0;                    // une séquence coupée (déconnexion) a pu laisser des fenêtres déjà détruites
    ext406_menu = ext406_fiche = 0;
}

extern "C" void ext406_ouvrir(Sequence *s) {
    remise(0);
    srv_open_member_check(s);
}

extern "C" void ext408_ouvrir(Sequence *s) {
    remise(1);
    off_open_counter(s);
}

extern "C" void ext408_liste(Sequence *s) {
    if (ext406_phase != 3) {
        if (!menu(s))
            return;
        shop_message_show_guild(4, 1);   // le message d'origine, puis la liste quand il est lu
        ext406_phase = 3;
    }
    off_open_quest_list(s);
}

// Pendant une quête hors ligne (phase 492) : le menu, puis la question d'origine (message 2 de report_quest_result).
extern "C" void ext408_annuler(Sequence *s) {
    if (ext406_phase != 3) {
        if (!menu(s))
            return;
        shop_message_show_guild(2, 1);
        ext406_phase = 3;
    }
    off_ask_cancel_quest(s);
}

extern "C" void ext406_liste(Sequence *s) {
    if (menu(s))
        srv_open_quest_list(s);
}

extern "C" void ext406_annuler(Sequence *s) {
    if (ext406_phase != 3) {
        if (!menu(s))
            return;
        shop_message_show_guild(2, 1);   // la question de la quête en cours
        ext406_phase = 3;
    }
    srv_ask_cancel_quest(s);             // la suite d'origine ; passe à l'état 7 quand le joueur valide
}

// Modèle d'un PNJ demandé au guichet : toutes ses stats au niveau du joueur (table des classes du jeu) ; phase 499 : arme,
// armure, bouclier et niveau des techniques selon ce niveau.
extern "C" unsigned char *ext407_modele(long model) {
    unsigned char *d = npc_prepare_template(model);
    long i = recrue(model);
    if (d && ext407_attendu == model + 1) {
        long lv = niveau(model);
        ext407_attendu = 0;
        ext407_ici = 1;
        char_file_set_level((signed char)d[0x370 + 0x31], d, lv);
        if (i >= 0) {
            equiper(d, i, lv);
            techniques(i, *(unsigned long *)(d + 0x370 + 0x34), lv, 1);
        }
    } else if (d && i >= 0) {
        techniques(i, 0, 0, 0);
    }
    return d;
}

// Le PNJ arrive derrière le joueur, un côté par place : loin, un mur du Labo peut l'arrêter pour de bon (son IA ne se téléporte pas).
extern "C" void *ext407_creer(unsigned long id, unsigned long type, void *data) {
    Player *p;
    if (ext407_ici) {
        ext407_ici = 0;
        if ((p = get_player_by_id(local_slot)) != 0 && id < 4) {
            float cote = 10.0f * ((long)id - 2);
            player_set_spawn_point(id, p->angle_y, p->x - 12.0f * p->fx + cote * p->fz, p->y, p->z - 12.0f * p->fz - cote * p->fx);
        }
    }
    return TObjPlayer_create(id, type, data);
}

// Le guichet attend que toute l'équipe soit en ville, à moins de 50 du chef. Un PNJ ne compte plus : la quête l'efface de toute façon.
extern "C" long ext406_prets(void) {
    long i, r = quest_counter_members_ready();
    Player *c, *p;
    if (r != 0 || (c = get_player_by_id(leader_slot)) == 0)
        return r;
    for (i = 0; i < 4; i++) {
        p = get_player_by_id(i);
        if (p && p->player_type != 3) {
            float dx = p->x - c->x, dz = p->z - c->z;
            if (p->floor || dx * dx + dz * dz > 2500.0f)
                return 0;
        }
    }
    return 1;
}
