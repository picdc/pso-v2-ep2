// @unit pile415
// @flags -O4
// Phase 415 (docs/dc/515-pile-99.md) : groupe d'outils 0x10 du GC (Photon Drop, Sphere, Crystal), en piles de 99.
// Fiches : l'ItemPMT de l'image a une 17e table d'outils (tools/dc/items176.py) ; la 16e reste « ???? ».
#include "include/pile415.h"

extern "C" {

struct ToolEntry { unsigned long id; unsigned short amount, tech; long cost; unsigned long flags; };
struct ToolTable { unsigned long count; ToolEntry *entries; };
struct PmtRoot { long count; void *weapons, *armors, *units; ToolTable *tools; };
extern PmtRoot *item_pmt_root;                           // 8C4EB5A4
// @sym 8C4EB5A4 item_pmt_root

enum { INCONNU = 15, };

// Pile la plus haute : 99 pour le groupe 0x10, 10 sinon
long ext415_limite(long groupe) {
    return pile415_limite(groupe);
}

// 8C074894 item_code_is_stackable : mésètas, outils de groupe < 9 sauf les disques, et le groupe 0x10
long ext415_code_is_stackable(long kind, long sub) {
    if (kind == 4)
        return 1;
    if (kind != 3)
        return 0;
    return (sub < 9 && sub != 2) || sub == PILE415_GROUPE;
}

// 8C0E7714 TItemObject, méthode 36 : ajoute n unités, sauf au-delà de la pile (0). Le ramassage ne regarde pas ce retour :
// avec l'ancienne borne de 10, l'objet au sol disparaissait. Quantité en +0x144, masquée par son adresse ; groupe en +0x136.
long ext415_add_count(unsigned char *o, long n) {
    unsigned long *q = (unsigned long *)(o + 0x144);
    n += (long)(*q ^ (unsigned long)q);
    if (n > pile415_limite(o[0x136]))
        return 0;
    *q = (unsigned long)q ^ (unsigned long)n;
    return 1;
}

// 8C1CD090 item_is_usable_tool : outil en pile, pour la banque
long ext415_is_usable_tool(const unsigned char *d) {
    return d[0] == 3 && ((d[1] < 9 && d[1] != 2) || d[1] == PILE415_GROUPE);
}

// 8C158520 item_pmt_get_tool
ToolEntry *ext415_pmt_get_tool(long group, long i) {
    ToolTable *t = item_pmt_root->tools;
    if ((group < INCONNU || group == PILE415_GROUPE) && i < (long)t[group].count)
        return &t[group].entries[i];
    return t[INCONNU].entries;
}

// 8C158E08 item_pmt_find_tool_by_id : le groupe 0x10 d'abord, car ses fiches ont aussi leur ancien rang (030E42 à 44)
void ext415_pmt_find_tool_by_id(unsigned long id, unsigned char *out) {
    ToolTable *t = item_pmt_root->tools;
    unsigned long g, k;
    if (!out)
        return;
    for (g = PILE415_GROUPE;; g = g == PILE415_GROUPE ? 0 : g + 1) {
        if (g == INCONNU)
            return;
        for (k = 0; k < t[g].count; k++)
            if (t[g].entries[k].id == id) {
                out[0] = 3;
                out[1] = (unsigned char)g;
                out[2] = (unsigned char)k;
                return;
            }
    }
}

}
