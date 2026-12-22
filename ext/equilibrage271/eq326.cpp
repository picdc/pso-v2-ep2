// @unit eq326
// @flags -O4
// Phase 326 (docs/dc/445-techniques-fin.md) : coût en PT, bonus de technique par classe et part de la MST, ceux du GC.
//
//   Coût : GC 8022D45C, base (s16 +0x10 de la ligne 804CC5BC + 0x2C x technique) + niveau x pct (octet +0x23) / 100, tronqué.
//   Ver.2 8C0ADF80 : base (+0x10 de la ligne 8C310248) + niveau / 2. Ryuker et Reverser : la base seule, sur les deux.
//   Bonus de classe : GC 801AF94C, 12 pointeurs en 804C4EA0 vers 19 flottants, ajoutés au gain de l'arme et du bouclier.
//   Seules les techniques d'attaque sont reprises : la portée x2 suppose le rayon de 60 du GC, et Megid n'a pas de gain.
//   MST : GC 80013194, dégâts = puissance + MST pour un attaquant d'identifiant < 12, puissance + MST x 0,5 sinon.
//   Ver.2 8C047E80 : x 0,5 pour tous, constante lue en 8C0480A0. La fonction n'est pas recompilée : son appel à 8C04AE60
//   (mot 8C047F98), fait avant chaque calcul avec le même attaquant, passe par ext326_set_attacker, qui règle la constante.
//   Les deux tables sont contrôlées contre PsoV3.dol par tools/dc/equilibrage271.py (check_dol).
enum { TECHS = 19, ATTACKS = 10, CLASSES = 12, RYUKER = 14, REVERSER = 17 };

struct Cost326 { unsigned char base, pct; };
static const Cost326 costs[TECHS] = {
    { 5, 130 }, { 20, 70 }, { 30, 25 }, { 4, 120 }, { 25, 50 }, { 35, 20 }, { 6, 110 }, { 25, 60 }, { 35, 30 }, { 45, 110 },
    { 10, 100 }, { 10, 50 }, { 10, 50 }, { 10, 100 }, { 10, 50 }, { 15, 120 }, { 10, 50 }, { 20, 0 }, { 30, 105 },
};

// Dixièmes, Foie à Grants.
static const unsigned char class_gain[CLASSES][ATTACKS] = {
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // HUmar
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // HUnewearl
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // HUcast
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // RAmar
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // RAcast
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // RAcaseal
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 5 },     // FOmarl
    { 0, 3, 3, 0, 3, 3, 0, 3, 3, 0 },     // FOnewm
    { 3, 0, 0, 3, 0, 0, 3, 0, 0, 0 },     // FOnewearl
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // HUcaseal
    { 0, 3, 0, 0, 3, 0, 0, 3, 0, 3 },     // FOmar
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 },     // RAmarl
};

struct Object326 {
    char _pad_0000[0x20];
    unsigned short id;               // +0x20
};
extern "C" {
signed char TObjPlayer_get_class(Object326 *p);         // 8C02C320
Object326 *get_player_by_id(long id);                   // 8C021EF8
void entity_set_last_attacker_from(void *target, Object326 *attacker);   // 8C04AE60
extern float receive_attack_mst_factor;                 // 8C0480A0 : donnée du code de TObjAction_receive_attack
}
// @sym 8C04AE60 entity_set_last_attacker_from
// @sym 8C0480A0 receive_attack_mst_factor
// @sym 8C021EF8 get_player_by_id
// @sym 8C02C320 TObjPlayer_get_class

// Valeur à mettre dans la base du Ver.2 : son code ajoute ensuite niveau / 2, sauf à Ryuker et Reverser.
extern "C" long ext326_cost_base(long tech, long level) {
    long c = costs[tech].base;
    if (tech == RYUKER || tech == REVERSER)
        return c;
    return c + level * costs[tech].pct / 100 - level / 2;
}

// Gain de la classe du lanceur ; 0 pour un monstre.
extern "C" float ext326_class_gain(Object326 *p, long tech) {
    long c;
    if (!p || p->id >= 4 || get_player_by_id(p->id) != p)
        return 0.0f;
    c = TObjPlayer_get_class(p);
    if (c < 0 || c >= CLASSES || tech < 0 || tech >= ATTACKS)
        return 0.0f;
    return class_gain[c][tech] * 0.1f;
}

// Part de la MST de l'attaquant dans les dégâts du coup qui arrive.
extern "C" void ext326_set_attacker(void *target, Object326 *attacker) {
    receive_attack_mst_factor = attacker->id < 12 ? 1.0f : 0.5f;
    entity_set_last_attacker_from(target, attacker);
}
