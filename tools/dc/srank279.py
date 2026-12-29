#!/usr/bin/env python3
"""Phase 279 (docs/dc/399, §2 et §3) : option ep/gc des stats des armes de rang S, et sources.

Stats : en `--equilibrage gc`, les 25 types de rang S du Ver.2 ont déjà les stats du GC (phase 259) ; nos cinq types
(0x89 à 0x8D, phase 276) aussi. En `ep`, les 25 types gardent les stats du Ver.2 (ATP 500 à 1060, ATP requis 520), bien
plus hautes : nos cinq prennent alors les champs de stats du groupe du Ver.2 de même genre (le groupe de base de la phase
275). La classe (usability), l'id, les étoiles, le modèle et le photon restent ceux du GC.

Sources : au GC, F862 (801ECB7C) et F867 (801EC958) construisent l'arme avec data1[2] = 0 (8010CBF8) ; aucune des 18
quêtes du Labo ne s'en sert. Le spécial ne vient que du serveur. Au Ver.2, F862 prend un index (1 à 30 après la phase
275 ; 0 = au hasard parmi les 25), et non le groupe comme au GC : une quête GC qui s'en servirait serait à traduire.
"""
import importlib.util
import pathlib
import sys

STATS = ("atp_min", "atp_max", "atp_req", "mst_req", "ata_req", "max_grind", "ata")


def _srank275():
    name = "srank275"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(f"{name}.py"))
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def base_group(g):
    """Arme de rang S du Ver.2 dont un groupe neuf reprend les stats en « ep » (phase 275 ; KNUCKLE : 0x84, sa base est une arme de poing), sinon None."""
    return {grp: _srank275().RANK_S.get(grp, base) for grp, _n, _c, base in _srank275().NEW}.get(g)


def ep_stats(P, dc, g):
    """Champs de stats repris du groupe de base, dans l'ItemPMT du DC d'origine (variante 0)."""
    rec = P._code_index(dc)[(0, base_group(g), 0)]
    return {f: rec[f] for f in STATS}


if __name__ == "__main__":
    raise SystemExit(__doc__)
