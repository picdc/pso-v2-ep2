// @unit mag209
// @flags -O4
// Phase 209 (docs/dc/327-mags-niveau-100.md) : les neuf mags du GC du niveau 100 (types 0x39 à 0x41). L'entrée « ???? »
// passe du type 0x39 au type 0x42 (ItemPMT, ItemMagEdit) ; les bornes à 57 de TItemMag deviennent 66 (core.json).
// Modèles : entrées ajoutées aux archives, demandées comme pour un bouclier (genre 1, à partir de 0xD1).
// Évolution du GC (FUN_80111b5c), tentée avant celle du niveau 50 : mag de niveau 100 ou plus, porteur
// hunter / ranger / force, sommes de stats égales selon section % 3 ; type pris dans une table de 18.
// Tables contrôlées par tools/dc/items176.py (modèles : archives ; level100 : PsoV3.dol 8043E138).
struct Owner209 {
    char _pad_0000[0x814];
    signed char section_id;          // +0x814
};
struct Mag209 {
    char _pad_0000[0x136];
    unsigned char type;              // +0x136
    char _pad_0137[0x13C - 0x137];
    Owner209 *owner;                 // +0x13C
    char _pad_0140[0x1E4 - 0x140];
    short iq;                        // +0x1E4
    short synchro;                   // +0x1E6
    short def, pow, dex, mind;       // +0x1E8 à +0x1EE
};
extern "C" {
long item_texture_request(short id, unsigned char a, unsigned char b, long c);  // 8C19373C
short mag_get_level(short *stats);                                             // 8C207798
void mag_evolve_to(Mag209 *m, long v);                                         // 8C080074
long player_matches_equip_flags(Owner209 *p, long flags);                      // 8C163760
}

enum { FIRST = 0x39, MAGS = 9, FALLBACK = 0x42, DC_FALLBACK = 0x39, MAG_MODEL_BASE = 0x97, MODEL_BASE = 0xD1 };

static const unsigned short models[MAGS][2] = {
    { 0x11F, 0x126 },
    { 0x120, 0x127 },
    { 0x121, 0x128 },
    { 0x122, 0x129 },
    { 0x123, 0x12A },
    { 0x124, 0x12B },
    { 0x125, 0x12C },
    { 0x126, 0x12D },
    { 0x127, 0x12E },
};

// indice : (section % 3) * 2, + 1 hors drapeau 0x7F, + 6 ranger, + 12 force
static const unsigned char level100[18] = { 0x39, 0x3B, 0x3A, 0x3B, 0x3A, 0x3B, 0x3D, 0x3C, 0x3D, 0x3C, 0x3D, 0x3E, 0x41, 0x3F, 0x41, 0x40, 0x41, 0x40 };

// TItemMag::activate : modèle du type ; « ???? » (0x42 et au-delà) garde le modèle d'origine du DC
extern "C" long ext209_mag_texture(short id, unsigned char n) {
    if (n >= FIRST && n < FIRST + MAGS)
        return item_texture_request(id, 1, models[n - FIRST][0] - MODEL_BASE, models[n - FIRST][1]);
    if (n >= FIRST)
        n = DC_FALLBACK;
    return item_texture_request(id, 2, n, -1);
}

// vrai si le mag a changé de type ; sinon le jeu tente l'évolution du niveau 50
extern "C" long ext209_level100(Mag209 *m) {
    Owner209 *p = m->owner;
    unsigned char old = m->type;
    long s, i, pow, dex, mind, def, ok;
    if (!p || mag_get_level(&m->iq) < 100)
        return 0;
    s = p->section_id % 3;
    pow = m->pow / 100;
    dex = m->dex / 100;
    mind = m->mind / 100;
    def = m->def / 100;
    i = (player_matches_equip_flags(p, 0x7F) == 0) + s * 2;
    if (player_matches_equip_flags(p, 0xF9))
        ;
    else if (player_matches_equip_flags(p, 0xFA))
        i += 6;
    else if (player_matches_equip_flags(p, 0xFC))
        i += 12;
    else
        return 0;
    if (s == 0)
        ok = pow + mind == def + dex;
    else if (s == 1)
        ok = pow + dex == mind + def;
    else if (s == 2)
        ok = pow + def == mind + dex;
    else
        ok = 0;
    if (ok)
        mag_evolve_to(m, level100[i]);
    return m->type != old;
}
