// @unit eq272
// @flags -O4
// Phase 272 (docs/dc/392-niveaux-techniques.md) : niveaux max de technique par classe, ceux du GC.
//
//   GC 8011C3A0 : table de l'ItemPMT (racine +0x40), octet [technique * 12 + classe], niveau de base 0, 255 interdit.
//   Lue par 8010D218 item_test_usage_flags et 801051BC player_check_item_requirements : disque refusé si 255 ou si son
//   niveau dépasse. Ver.2 8C1C93B8 et 8C16380C : refusé hors force au-delà du niveau 15 (base 0 : 14).
//   La table est contrôlée contre l'ItemPMT du GC par tools/dc/equilibrage271.py (check).
enum { TECHS = 19, CLASSES = 12 };

static const unsigned char max_level[TECHS][CLASSES] = {
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Foie
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Gifoie
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Rafoie
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Barta
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Gibarta
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Rabarta
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Zonde
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Gizonde
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Razonde
    { 255, 255, 255, 255, 255, 255, 29, 29, 29, 255, 29, 255 },   // Grants
    { 255, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Deband
    { 14, 19, 255, 255, 255, 255, 29, 29, 29, 255, 29, 19 },   // Jellen
    { 14, 19, 255, 255, 255, 255, 29, 29, 29, 255, 29, 19 },   // Zalure
    { 255, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Shifta
    { 0, 0, 255, 0, 255, 255, 0, 0, 0, 255, 0, 0 },   // Ryuker
    { 14, 19, 255, 14, 255, 255, 29, 29, 29, 255, 29, 19 },   // Resta
    { 4, 6, 255, 4, 255, 255, 6, 6, 6, 255, 6, 6 },   // Anti
    { 255, 255, 255, 255, 255, 255, 0, 0, 0, 255, 0, 255 },   // Reverser
    { 255, 255, 255, 255, 255, 255, 29, 29, 29, 255, 29, 255 },   // Megid
};

extern "C" {
signed char TObjPlayer_get_class(void *p);              // 8C02C320
}
// @sym 8C02C320 TObjPlayer_get_class

// Disque de technique « tech » de niveau « level » (base 0) refusé à ce joueur : comme GC 8010D218.
extern "C" long ext272_refused(void *p, long tech, long level) {
    long c = TObjPlayer_get_class(p);
    long m;
    if (tech < 0 || tech >= TECHS)
        return 1;
    if (c < 0 || c >= CLASSES)
        c = 0;
    m = max_level[tech][c];
    return m == 255 || level > m;
}
