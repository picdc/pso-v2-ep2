// Phase 193 (docs/dc/313-olga-flow.md) : Olga Flow sur le DC. Déclarations communes aux trois lots :
//   - ext/enemy193  : contrôleur du combat (TBoss6PlotFalz), aides communes, démos, tube, fin ;
//   - ext/enemy193a : première forme (TBoss6Type1) et ses objets ;
//   - ext/enemy193b : seconde forme (TBoss6Type2) et ses objets.
// Symboles exportés : préfixes ext193_ (commun), ext193a_ (forme 1), ext193b_ (forme 2).
// Les aides « ext193_* » ci-dessous sont écrites dans ext/enemy193/olga_common.cpp. Adresse GC d'origine en commentaire.
#ifndef OLGA193_H
#define OLGA193_H

extern "C" {

struct Vec3f { float x, y, z; };
struct NjTexList { void *textures; unsigned long count; };
struct NjMotion { void *mdata; unsigned long nb_frame; unsigned short type, inp_fn; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; NjMotion *motion; };                             // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };

// ---- lieux --------------------------------------------------------------------------------------------------------
// Une seule carte, deux salles. Forme 1 : centre (0, 0, 0). Forme 2 : centre (-10000, 0, 0) (GC 804702D4).
#define OLGA193_ROOM2_X (-10000.0f)

// ---- création des deux formes --------------------------------------------------------------------------------------
// Bloc passé par le contrôleur (GC : pile de 802AB470 et 802AB3F8). La forme le lit pendant la création seulement.
struct OlgaSpawn193 {
    void *plot;                 // contrôleur (TBoss6PlotFalz)
    void *rec;                  // copie de l'entrée de set DC du contrôleur (0x40 octets), déjà décalée pour la forme
                                // (rang s[0] et identifiant s[3] + 0x200 ou + 0x1FF) : à passer tel quel à
                                // TObjEnemy_call_init_from_enemy_entry
    unsigned short entity_id;   // identifiant d'entité de la forme (celui du contrôleur + 0x200 sur GC)
    short set_index;            // indice dans map_enemy_states (celui du contrôleur + 0x200 sur GC)
    long second;                // 1 pour la forme 2 (GC : local_4c)
    long variant;               // octet +0x37C du contrôleur (GC : local_14), reçu en 6xA3
};

// Forme 1 (lot 193a). GC : FUN_802B8E70 (création), phase de fin 0x28 (lue par 802AB270).
void *ext193a_create(const OlgaSpawn193 *s);
long ext193a_finished(void *o);             // 1 quand la forme a fini (GC : phase == 0x28)
void ext193a_position(void *o, Vec3f *out); // position (GC : +0x38)
void ext193a_load_assets(void);             // ressources propres des objets de la forme (hors BML commun)
void ext193a_release_assets(void);

// Forme 2 (lot 193b). GC : FUN_802BDC98 (création), phase de fin 0x23 (lue par 802AB230).
void *ext193b_create(const OlgaSpawn193 *s);
long ext193b_finished(void *o);             // 1 quand la forme a fini (GC : phase == 0x23)
void ext193b_position(void *o, Vec3f *out);
void ext193b_rewards(void *o, short *a, short *b, short out[4]);   // GC : FUN_802BCB60, appelée à l'état 7
void ext193b_stats(void *e);                       // fiches GC 0x2C (statistiques, attaques, résistances) du contrôleur, GC 802AC180
void ext193b_load_assets(void);
void ext193b_release_assets(void);

// Démos (lot 193c, ext/enemy193c). Créées par le contrôleur à l'entrée des états 1, 3, 4, 5 et 7. Elles se détruisent
// seules, sauf la 15 que le contrôleur détruit à l'état 5. pos : position de la forme morte (0 si elle n'existe plus).
void ext193c_demo10(void *plot);            // GC 8033C0B0 : apparition de la forme 1
void ext193c_demo11(void *plot, Vec3f *pos);// GC 8033C704 : mort de la forme 1
void *ext193c_demo15(void *plot);           // GC 8033F7E0 : attente dans la salle 2
void ext193c_demo15_at(void *d, long t);     // en ligne : l'âme t images après son départ (docs/dc/566)
long ext193c_demo15_done(void *d);          // GC 8033F258
void ext193c_demo20(void *plot);            // GC 8033D090 : apparition de la forme 2
void ext193c_demo21(void *plot, Vec3f *pos);// GC 8033DCF0 : mort de la forme 2
void ext193c_load_assets(void);
void ext193c_release_assets(void);

// ---- état du combat (contrôleur) ------------------------------------------------------------------------------------
// États : 0 attente, 1 démo d'entrée de la forme 1, 2 combat 1, 3 mort de la forme 1, 4 tube vers la salle 2,
// 5 démo d'entrée de la forme 2, 6 combat 2, 7 mort de la forme 2, 8 fin de l'épisode.
void *ext193_plot(void);                    // contrôleur vivant, ou 0 (GC : DAT_805D291C)
long ext193_state(void);                    // état ci-dessus, -1 sans contrôleur (GC : 802AC44C)
BinModel *ext193_bml(void);                 // BML commun boss06_plotfalz_dat (GC : 802AC454, DAT_805D2918)
long ext193_form1_alive(void);              // GC 802AB270
long ext193_form2_alive(void);              // GC 802AB230
long ext193_story_mode(void);               // 1 en mode histoire/fin (GC 802AB920 : séquence 0xF ou hors ligne)
long ext193_normal(void);                   // GC 802AB910 : 1 en difficulté Normal (DAT_805D1790 est la difficulté)
long ext193_child_ids(void *plot, unsigned short *id, short *index);  // GC 802AA394 : identifiants d'un enfant ; 0 si épuisés
long ext193_child_ids_left(void *plot);     // GC 802AA408
void ext193_quake_on(void *plot);           // GC 802AA9D0
void ext193_quake_off(void *plot);          // GC 802AA9E4
void ext193_tube_start(void *plot);         // GC 802AA9F4
void ext193_tube_stop(void *plot);          // GC 802AAA20

// ---- joueurs -------------------------------------------------------------------------------------------------------
// « Visé » : joueur présent dans la zone d'Olga Flow, ni mort ni hors jeu (GC 802AA850 et 802AA8A4).
long ext193_player_here(void *player);      // GC 802AA8A4
long ext193_player_targetable(void *player);// GC 802AA850
long ext193_hit_player(unsigned short id, long amount);  // GC 802AA518 : PV retirés directement, rend la quantité
long ext193_sort_players(void);             // GC 802AA60C : visés triés par PV décroissants ; rend leur nombre
unsigned short ext193_sorted_player(long i);// GC 802AA5DC : identifiant du rang i, 0xFFFF sinon
unsigned short ext193_random_player(void);  // GC 802AA760 : un visé au hasard, 0xFFFF si aucun
void ext193_place_player(void *player, Vec3f *pos);  // GC 802ABEB8
void ext193_mag_reequip(void);                    // GC 802ABC6C : mag de chaque joueur rééquipé
void *ext193_zanzo_create(void *parent, long points, long length);   // GC 8031FE3C, TBoss6Zanzo (traîne)
void ext193_zanzo_set(void *z, const Vec3f *pts, const unsigned long *colors);   // GC 8031F814
void ext193_vibrate(float radius, Vec3f *pos, short power, long freq); // GC 802AB5D0

// ---- calcul --------------------------------------------------------------------------------------------------------
long ext193_jitter(float k, long n);        // GC 802AAD48 : n * (1 + k * sin(hasard)), au moins 1
float ext193_room2_distance(Vec3f *p);      // GC 802AAE18 : distance horizontale au centre de la salle 2
float ext193_ease(float t);                 // GC 802AB184 : (1 - cos(t * pi)) / 2, t borné à [0, 1]
float ext193_rand(unsigned long *seed);     // GC 802AB51C : suite propre, rend [0, 1]

// ---- couleur de l'écran (GC : brouillard du GX, 802AB5B4 à 802AB7D4) -------------------------------------------------
void ext193_tint(float a, float r, float g, float b);   // GC 802AB7D4
void ext193_tint_red(float a, float t);     // GC 802AB79C
void ext193_tint_off(void);                 // GC 802AB768
void ext193_darken(float a);                // GC 802AB6D8
void ext193_darken_off(void);               // GC 802AB5B4

// ---- défilement de textures (GC 802AB96C, 802AB9F0, 802ABA6C) -------------------------------------------------------
struct UvScroll193 { long count; long f_04; long u, v; void **tables; };
struct UvDesc193 { long model, node, texture; };   // modèle du BML commun, nœud, texture
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n);
void ext193_uv_scroll(UvScroll193 *s, long du, long dv);
void ext193_uv_free(UvScroll193 *s);

}

#endif
