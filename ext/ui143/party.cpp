// Phase 143, I1 (docs/248-interface-gc-1.md §2) : fenêtres d'équipe à la manière de TWindowPartyStatus (GC).
//
// Comportement GC (lu dans PsoV3.dol, noms et champs DC par l'appariement) : TWindowPartyStatus est la
// fenêtre d'un coéquipier que TWindowCtrl crée trois fois, comme TWindowSimpleStatus sur DC. Même contenu
// (marque de chaîne de photons, nom, jauge de PV avec tremblement, niveau, icônes d'état), même tâche.
// Ce qui change :
//   - disposition : cadre de 114 x 46 en (30, 116), fenêtres empilées tous les 55 points ; jauge en haut,
//     « Lv » et niveau au milieu, nom en bas (DC : 125 x 59 en (8, 103), pas de 43, nom au milieu) ;
//   - nom : caché tant que le coéquipier n'existe pas, n'a pas de nom ou charge encore son modèle
//     (champ DC +0xBC4 pending_part_loads) ; DC garde le dernier nom affiché.
// Portage DC :
//   - définition de fenêtre et de parties propres (positions GC, entrées DC : textures, couleurs,
//     drapeaux et « Lv » du jeu DC), posée par le littéral du constructeur 8C0E35F8 ;
//   - tâche (slot 1) : celle du DC (8C0E36EC), puis la règle GC du nom ;
//   - rendu (slot 2) : cadre ordinaire de fenêtre (8C0DB630 TWindowBase_render) à la place de la plaque
//     texturée du DC, faite pour l'ancienne disposition ; la plaque GC est dans une texture GC ;
//   - empilement : littéraux 103 et 43 de 8C0DD37C remplacés (manifeste party.json).
// @flags -O4
#include "include/ui143.h"

extern "C" {
void TWindowSimpleStatus_run_task(void *w);              // 8C0E36EC (DC, prouvée)
extern void *hud_texlist;                                // 8C480900
// @sym 8C480900 hud_texlist
extern char simple_status_lv_text[];                     // 8C3132A8 "Lv"
// @sym 8C3132A8 simple_status_lv_text
extern char simple_status_open_offset[];                 // 8C312E4C (mot +0x18 de la définition DC)
// @sym 8C312E4C simple_status_open_offset
}

// Entrées de parties (docs/arch/37-menus.md §5.2) : mêmes valeurs que la définition DC 8C3131BC, sauf
// les positions (et la longueur de la jauge), prises de la définition GC 804E8658.
struct PartSprite { long type; float x, y, w, h, u, v, scale; unsigned long color; void **tex; long a, b; };
struct PartText { long type; float x, y, scale; unsigned long color; long a; const char *text; };
struct PartGauge { long type; float x, y, scale; unsigned long color; long flags; float length; long a, b;
                   unsigned long rise_color, fall_color; };
struct PartNumber { long type; float x, y, scale; unsigned long color; long a, b; };
struct PartyParts {
    long count, b;
    PartSprite chain;                // partie 0 : marque de chaîne (DC (3, 2), GC (7, 7))
    PartText name;                   // partie 1 : nom (DC (35, 27), GC (45, 40))
    PartGauge hp;                    // partie 2 : PV (DC (37, 4) x 56, GC (44, 7) x 57)
    PartText lv;                     // partie 3 : « Lv » (DC (37, 11), GC (48, 19))
    PartNumber level;                // partie 4 : niveau (DC (91, 11), GC (100, 19))
};

extern "C" {
PartyParts ext_party_parts = {
    5, 1,
    {6, 7.0f, 7.0f, 34.0f, 29.0f, 112.0f, 84.0f, 0.5f, 0xFFFFFFFF, &hud_texlist, 0, 4},
    {3, 45.0f, 40.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {2, 44.0f, 7.0f, 0.5f, 0xFF00FF15, 0x44, 57.0f, 0, 0, 0xFF00CA9E, 0xFFFF2924},
    {3, 48.0f, 19.0f, 0.5f, 0xFFFFFFFF, 4, simple_status_lv_text},
    {4, 100.0f, 19.0f, 0.5f, 0xFFFFFFFF, 4, 1},
};

// Définition DC 8C313274 : (8, 103) 125 x 59, priorité 100, drapeaux 0x328 (gardés).
WinDef ext_party_def = {
    30.0f, 116.0f, 114.0f, 46.0f, 100.0f, &ext_party_parts, simple_status_open_offset, 0x328,
};
}

struct PlayerName { char text[0x18]; unsigned long color; };

static inline PlayerName *player_name(void *p) { return (PlayerName *)((char *)p + 0x7E4); }
static inline long player_pending_part_loads(void *p) { return *(long *)((char *)p + 0xBC4); }
static inline long party_slot(TWin *w) { return (local_slot + *(long *)((char *)w + 0x7C) + 1) & 3; }

extern "C" void ext_party_run_task(TWin *w) {
    TWindowSimpleStatus_run_task(w);
    WPart *name = w->parts[1];
    void *p = get_player_by_id(party_slot(w));
    if (p == 0 || player_pending_part_loads(p) != 0 || player_name(p)->text[0] == 0)
        name->flags |= 2;
    else
        name->flags &= ~2;
}

extern "C" void ext_party_render(TWin *w) {
    TWindowBase_render(w);
}
