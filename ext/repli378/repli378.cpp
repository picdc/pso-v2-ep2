// @flags -O4
// Phase 378 (docs/dc/478-version-0x2a.md) : image V2.5 sans les classes GC. Elle annonce 0x2A, donc le serveur lui envoie
// HUcaseal, FOmar et RAmarl (9 à 11) tels quels. Elle les ramène au même type : HUcast, FOnewm, RAmar, comme newserv le
// fait pour un disque d'origine. Sans cela, le jeu en fait des HUmar.
extern "C" {

struct Visual {                                          // apparence, 0x50 octets
    char _00[0x31];
    signed char cls;                                     // +0x31
    char _32[0x34 - 0x32];
    long class_flags;                                    // +0x34
    short part[5];                                       // +0x38 : costume, couleur, visage, tête, coiffure
};
struct Card {                                            // carte de guilde
    char _00[0x78];
    signed char reserved, present, language, section, cls;   // +0x78 à +0x7C
};

long visual_config_validate(struct Visual *v);           // 8C034E20
// @sym 8C034E20 visual_config_validate
extern long visual_config_height_scale_table[];          // 8C2F7A88 : drapeaux de classe
// @sym 8C2F7A88 visual_config_height_scale_table

struct Parts { short count[5]; char _0A[0x2C - 0x0A]; };   // nombre de choix, par classe
extern struct Parts chara_model_class_table[];           // 8C301588
// @sym 8C301588 chara_model_class_table

signed char ext378_sanitize(signed char c) {             // 8C02C30C
    if (c == 9)
        return 2;
    if (c == 10)
        return 7;
    if (c == 11)
        return 3;
    return c >= 0 && c < 9 ? c : 0;
}

// Chaque choix est ramené dans les bornes de la classe : sinon le jeu marque la fiche (+0x32) et montre une robe noire en ligne.
long ext378_validate(struct Visual *v) {                 // appelée par TObjPlayer_init_model_textures (8C035028)
    long c = v->cls;
    if (c >= 9 && c < 12) {
        c = ext378_sanitize(c);
        v->cls = c;
        v->class_flags = visual_config_height_scale_table[c];
        for (long i = 0; i < 5; i++) {
            long n = chara_model_class_table[c].count[i];
            v->part[i] = n > 0 && v->part[i] > 0 ? v->part[i] % n : 0;
        }
    }
    return visual_config_validate(v);
}

long ext378_card_invalid(struct Card *c) {               // 8C1DCEA0 : avant de ranger ou de montrer une carte
    if (c->cls >= 9 && c->cls < 12)
        c->cls = ext378_sanitize(c->cls);
    return c->reserved || c->present != 1 || c->language < 0 || c->section < 0 || c->cls < 0;   // celles du jeu
}

}
