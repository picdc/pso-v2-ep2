// @unit eq271
// @flags -O4
// Phase 271 (docs/dc/391-mst-armes.md) : bonus de MST des armes GC qui ont aussi un autre bonus de stats.
//
//   GC 8010C510 (bonus d'une arme) : MST += champ « mst » de la fiche (+0x14), en plus du bonus de stats (8010BC8C,
//   première case seulement). Ver.2 8C1C85FC item_compute_stat_bonuses : pas de champ MST ; le bonus de stats ne lit
//   que la première case de son entrée (stat_a, stat_b, a, b). tools/dc/items176.py (boost_with_mst) met la MST d'une
//   arme à deux bonus dans la seconde case (stat_b = 5) ; la copie de 8C1C85FC (ext/equilibrage271/core.json) l'ajoute
//   à la MST du porteur. Aucune entrée du disque n'a stat_b = 5.

extern "C" {

short ext271_mst(const void *boost) {
    const unsigned char *b = (const unsigned char *)boost;
    if (!b || b[1] != 5)
        return 0;
    return *(const short *)(b + 4);
}

}
