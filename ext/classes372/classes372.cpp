// @flags -O4
// Phase 372 (docs/dc/472-classes-gc-tables.md) : classes GC 9 HUcaseal, 10 FOmar et 11 RAmarl.
//
// Les tables à 12 lignes (stats, gains, apparences) sont écrites par tools/dc/classes372.py dans le dossier de travail
// (tables372.cpp) : elles viennent des disques et ne sont pas versionnées. Ici : les fonctions du jeu qui bornaient la
// classe à 0..8. Les lignes 9 à 13 des tables de modèles du DC sont des apparences spéciales, pas des classes :
// ext372_row donne la ligne d'une classe.
extern "C" {

struct Visual {                                          // apparence, 0x50 octets
    char name[0x1C];
    signed char npc_kind;                                // +0x1C
    char _1D[0x30 - 0x1D];
    signed char section, cls;                            // +0x30, +0x31
    unsigned char flags;                                 // +0x32
    signed char npc_on;                                  // +0x33
    long class_flags;                                    // +0x34
    char _38[0x50 - 0x38];
};

long is_sequence_online(void);                           // 8C034CE4
// @sym 8C034CE4 is_sequence_online
long player_get_footstep_sound(void *p);                 // 8C1A79EC
// @sym 8C1A79EC player_get_footstep_sound
extern struct Visual default_visual_config_table[];      // 8C3017F0
// @sym 8C3017F0 default_visual_config_table

extern struct Visual ext372_defaut[3];                   // tables372.cpp

signed char ext372_sanitize(signed char c) {             // 8C02C30C
    return c >= 0 && c < 12 ? c : 0;
}

// Ligne de la classe dans les tables de modèles et de textures (phase 373 : 14 à 16, tables de tools/dc/modeles373.py).
long ext372_row(long cls) {
    return cls >= 9 ? cls + 5 : cls;
}

long ext372_model_class(struct Visual *v) {              // 8C034C7C
    if ((v->flags & 10) && v->npc_on > 0 && v->npc_kind >= 0 && v->npc_kind < 7 && is_sequence_online())
        return v->npc_kind < 5 ? v->npc_kind + 9 : v->npc_kind + 12;   // phase 400 : 5 Flowen, 6 Elly, lignes 17 et 18
    return ext372_row(v->cls);
}

struct Visual *ext372_default(long c) {                  // 8C0351C8
    if (c >= 9 && c < 12)
        return &ext372_defaut[c - 9];
    return &default_visual_config_table[c < 0 || c >= 12 ? 0 : c];
}

// Classe du DC qui prête sa place et son mouvement à la scène de fin de Dark Falz (tables 8C345B28 et 8C345DF8).
long ext372_ending(long cls) {
    return cls == 9 ? 5 : cls == 10 ? 7 : cls == 11 ? 1 : cls;   // RAcaseal, FOnewm, HUnewearl
}

// Bruit de pas : métal pour HUcaseal, comme HUcast et RAcaseal.
long ext372_footstep(unsigned char *p) {
    return p[0x815] == 9 ? 0x15 : player_get_footstep_sound(p);
}

}
