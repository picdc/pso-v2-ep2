// @flags -O4 -cw_inline noauto
// Phase 298 (docs/dc/413-limite-materiaux.md) : règle GC 28, limite des matériaux. Lié avec ext/sauve296 seulement.
//
//   GC 8033678C : un matériau pris ajoute 1 à son compteur si la somme (80336860) reste sous la limite de la classe
//   (803368C4 : 250 humains, 150 autres) ; 80336814 : somme >= limite, l'objet est grisé (8010D218, comme un matériau dont
//   la stat est au maximum). PV et PT à part (250 chacun, déjà au Ver.2).
//   Écart : la précision, qui n'existe qu'au Ver.2, compte dans la somme (six compteurs).
//   Les compteurs suivent même avec la règle à 0 : la stat gagnée est gardée, le compte doit l'être aussi.
#include "include/regles.h"
#include "include/sauve296.h"

extern "C" {

void *get_player_by_id(long id);                         // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long is_battle_mode(void);                               // 8C02B2A4
// @sym 8C02B2A4 is_battle_mode
long player_matches_equip_flags(const void *p, long flags);   // 8C163760
// @sym 8C163760 player_matches_equip_flags
extern long local_slot;                                  // 8C428D48
// @sym 8C428D48 local_slot
extern void *challenge_mode_ctrl;                        // 8C527F40
// @sym 8C527F40 challenge_mode_ctrl
extern unsigned char *char_file_part1;                   // 8C4EC4E0
// @sym 8C4EC4E0 char_file_part1

// Sous-type de l'outil 03 0B xx (codes du Ver.2) -> compteur ; -1 : PV, PT.
static const signed char compteur[8] = { MAT_PUISSANCE, MAT_ESPRIT, MAT_ESQUIVE, -1, -1, MAT_DEFENSE, MAT_PRECISION, MAT_CHANCE };

// Compteurs du personnage de cette console seulement. Bataille et défi : les stats n'y sont pas gardées, rien ne compte.
static unsigned char *a_nous(const void *player, long kind) {
    if ((unsigned long)kind > 7 || compteur[kind] < 0 || !char_file_part1 || !player
        || player != get_player_by_id(local_slot) || challenge_mode_ctrl || is_battle_mode())
        return 0;
    return ext296_ext()->materiaux;
}

static long atteinte(const unsigned char *m) {
    long cls = (signed char)char_file_part1[0x3A1];
    if (cls < 0 || cls > 11)
        cls = 0;                                         // comme char_class_sanitize 8C02C30C (phase 372 : 12 classes)
    return m[0] + m[1] + m[2] + m[3] + m[4] + m[5] >= ext296_limite(cls);
}

long ext298_plein(const void *player, long kind) {
    const unsigned char *m;
    if (!regle(28))
        return 0;
    m = a_nous(player, kind);
    return m && atteinte(m);
}

// Fin de TItemObjStatusUp::v42 (8C258C80). À la limite, le compteur ne monte plus (8033678C) : il ne déborde jamais.
void ext298_compter(const void *player, long kind) {
    unsigned char *m = a_nous(player, kind);
    if (!m || atteinte(m) || (kind == 1 && player_matches_equip_flags(player, 0xD7)))
        return;                                          // esprit : sans effet sur un androïde
    m[compteur[kind]]++;
}

}
