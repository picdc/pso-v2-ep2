// Phase 341 (docs/dc/540-quetes-ep1.md) : déblocage des quatre quêtes hors ligne de l'épisode 1 que la Ver.2 n'avait pas.
// Les règles du jeu (8C22F250) posent le drapeau « visible » de chaque quête ; celles-ci s'y ajoutent, aux conditions du GC.
// Drapeaux de la quête n : 0x62 + 2n visible, 0x63 + 2n finie. 0x21 : De Rol Le raconté au Principal ; 0x30 : Ruines atteintes.
extern "C" {
void quest_flag_set_or_send(long f);   // 8C177B24
long quest_flag_get(long f);           // 8C177D48
}
// @sym 8C177B24 quest_flag_set_or_send
// @sym 8C177D48 quest_flag_get

struct Rule341 {
    short shown;
    short need[4];          // 0 : pas de condition
};
static const Rule341 ext341_rules[4] = {
    { 0x80, { 0x77, 0x79, 0x7F, 0x85 } },       // 15 Soul of a Blacksmith : 10, 11, 14 et 17 finies
    { 0x82, { 0x65, 0x67, 0x6B, 0x21 } },       // 16 Letter from Lionel : 1, 2 et 4 finies, Mines ouvertes
    { 0x88, { 0x65, 0x67, 0x6B, 0x30 } },       // 19 The Retired Hunter : 1, 2 et 4 finies, Ruines
    { 0x8E, { 0x8D, 0x91, 0x30, 0 } },          // 22 Soul of Steel : 21 et 23 finies, Ruines
};

extern "C" void ext341_unlock(void) {
    long i, k;
    for (i = 0; i < 4; i++) {
        const Rule341 *r = &ext341_rules[i];
        for (k = 0; k < 4; k++)
            if (r->need[k] && !quest_flag_get(r->need[k]))
                break;
        if (k == 4)
            quest_flag_set_or_send(r->shown);
    }
}
