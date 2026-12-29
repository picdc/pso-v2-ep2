#!/usr/bin/env python3
"""Phase 275 (docs/dc/395) : socle des armes de rang S du GC. Cinq groupes d'arme de plus (0x89 à 0x8D), « ???? » passe
en 0x8E. Toujours lié (ep et gc) : c'est du contenu. Les fiches, noms et modèles viennent en 276 et 277.

Données (ItemPMT, tools/dc/items176.build_pmt -> add_groups) :
  - cinq références de groupe vides (0 variante), insérées avant « ???? » ; elles visent l'entrée « ???? » ;
  - genre, diviseur de vente et sons (weapon_effect) des cinq groupes : copies d'un groupe de rang S du Ver.2 de même
    genre (BASE). Les portées ne changent pas : au-delà de 0x88, le jeu lit la portée du genre (8C1585BC).
Code (relocate.py, par zone154.EDITS et zone154.TABLES) : bornes 0x89 -> 0x8E, aucun détour.
  - mots de pool de 0x89 dans 9 fonctions : 8C158550 et sa copie en ligne de 8C158BC8 (avec l'adresse de « ???? »,
    0x44C -> 0x474), 8C158810 genre, 8C158834 diviseur, 8C15898C et 8C158A7C sons, 8C0756F4 constructeur de TItemWeapon,
    8C1CA1A0 icône, 8C16351C fabrique ;
  - weapon_create_funcs (8C322AD0, 0x89 mots) copiée avec 0x8E entrées ; les cinq nouvelles = fabrique du groupe BASE (KNUCKLE : CREATE) ;
  - test de rang S 8C1C9EE0 : 0x70..0x88 -> 0x70..0x8D ; srank_weapon_build 8C1C9FDC (quêtes) : genre < 26 -> < 31.
Inchangés exprès :
  - item_encode_v2_data / item_decode_v2_data (8C1C9980, 8C1C9C98) : leur voie « >= 0x89 » garde le groupe en data1[5]
    et le genre en data1[1] ; l'aller-retour est exact (tests/test_srank275.py, sous qemu) ;
  - TItemWeapon::get_item_data (8C075F48) : au-delà de 0x88, il range le genre en data1[5]. Un Ver.2 non patché crée
    alors weapon_v2_create_funcs[genre] (« ???? » de ce genre, 8C16351C) : pas de plantage ;
  - activate et load_model_data (copies d'ext/items176) : au-delà de 0x88, texture du genre et pas de photon, sauf une
    arme connue de ext176_find (phase 277). weapon_photon_nodes (8C290300) n'est donc pas déplacée ;
  - portée (8C1585BC), classe de version (8C1CA500, couleur d'icône ; le rang S passe avant).
"""
import importlib.util
import pathlib
import sys

LATER = ["srank276", "srank278", "srank476"]              # modules des phases suivantes, configurés par configure()
FIRST, FALLBACK = 0x89, 0x8E                    # premier groupe nouveau ; « ???? » après la phase
# groupe DC, nom, groupe GC, groupe DC de rang S copié (genre, diviseur, sons, fabrique) en attendant 276 et 277
NEW = [(0x89, "SWORDS", 0xA5, 0x72),            # genre GC 15 -> DC 3 (comme items176.KINDS) : ON-BLADE
       (0x8A, "LAUNCHER", 0xA6, 0x76),          # genre 17 -> 7 : ON-RIFLE
       (0x8B, "CARDS", 0xA7, 0x74),             # genre 18 -> 5 : ON-SLICER
       (0x8C, "KNUCKLE", 0xA8, 0x0F),           # genre 0 (poings) : armes de poing du DC (phase 476 ; 0x84 avant, un tir)
       (0x8D, "AXE", 0xA9, 0x70)]               # genre 1 -> 1 : ON-SABER
PER_GROUP = ("weapon_kind", "weapon_sale_divisor", "weapon_effect")
RANK_S = {0x8C: 0x84}                           # diviseur de vente et stats « ep » : ceux d'une arme de rang S du Ver.2 (phase 476)
CREATE = {0x8C: "ext476_knuckle_create"}        # fabrique de l'extension (ext/srank476)


def base_of(name, group, base):
    return RANK_S.get(group, base) if name == "weapon_sale_divisor" else base


def _h(v):
    return f"{v:04X}"


EDITS = [{"at": f"{a:08X}", "expect": _h(old), "value": _h(new), "comment": f"phase 275 : {what}"} for a, old, new, what in (
    (0x8C158588, 0x89, 0x8E, "item_pmt_get_weapon 8C158550, borne"),
    (0x8C15858C, 0x44C, 8 * FALLBACK + 4, "item_pmt_get_weapon, « ???? » en 0x8E"),
    (0x8C158C94, 0x89, 0x8E, "item_pmt_get_stat_boost 8C158BC8 (8C158550 en ligne), borne"),
    (0x8C158C98, 0x44C, 8 * FALLBACK + 4, "item_pmt_get_stat_boost, « ???? » en 0x8E"),
    (0x8C15882C, 0x89, 0x8E, "item_pmt_get_weapon_kind 8C158810"),
    (0x8C15888C, 0x89, 0x8E, "item_pmt_get_sale_divisor 8C158834"),
    (0x8C158A1C, 0x89, 0x8E, "weapon_play_swing_se 8C15898C"),
    (0x8C158B08, 0x89, 0x8E, "weapon_play_hit_se 8C158A7C"),
    (0x8C0758D0, 0x89, 0x8E, "TItemWeapon::__ct 8C0756F4, genre du groupe"),
    (0x8C1CA234, 0x89, 0x8E, "item_get_icon_index 8C1CA1A0"),
    (0x8C16356C, 0x89, 0x8E, "item_create_weapon_by_code 8C16351C, avec la table copiée"),
    (0x8C1C9F10, 0x88, 0x8D, "item_is_srank_weapon 8C1C9EE0 : 0x70..0x8D"),
    (0x8C1CA020, 0xE01A, 0xE01F, "srank_weapon_build 8C1C9FDC : genre < 31 (26..30 -> 0x89..0x8D)"))]
TABLE = {"name": "weapon_create_funcs", "at": "8C322AD0", "entry": 4, "count": FIRST, "new_count": FALLBACK,
         "entries": {str(g): {"words": {"0": "&" + CREATE[g]}} if g in CREATE else {"copy": b} for g, _n, _gc, b in NEW},
         "ignore": ["8C163578"],                # mot de pool vers weapon_v2_create_funcs (8C322CF4), la table suivante
         "comment": "phase 275 : fabriques des armes par groupe (item_create_weapon_by_code 8C16351C) ; 0x89..0x8D"}


def fail(msg):
    raise SystemExit(f"phase 275 : {msg}")


def add_groups(P, dc):
    """ItemPMT V2 (modèle de tools/convert/itempmt.py) : cinq groupes vides avant « ???? », tables par groupe copiées."""
    refs = dc.refs["weapon"]
    if len(refs) != FIRST + 1:
        fail(f"ItemPMT : {len(refs)} groupes d'arme (0x8A attendus)")
    n, s = refs[FIRST]
    refs[FIRST:FIRST] = [(0, s)] * len(NEW)
    for name in PER_GROUP:
        size = P.BLOBS[name][0]
        raw = dc.blobs[name]
        if len(raw) < FIRST * size or any(raw[FIRST * size:]):
            fail(f"ItemPMT : table {name} de {len(raw)} octets")
        body = raw[:FIRST * size] + b"".join(raw[base_of(name, g, b) * size:(base_of(name, g, b) + 1) * size] for g, _n, _gc, b in NEW)
        dc.blobs[name] = body + bytes(-len(body) % 4)
    return f"phase 275 : groupes d'arme {FIRST:#x}..{FIRST + len(NEW) - 1:#x} ajoutés (vides), « ???? » en {FALLBACK:#x}"


def strip_groups(P, a, b):
    """Contrôle de add_groups sur l'ItemPMT relu b (a : celui du disque) ; rend b sans les cinq groupes."""
    refs = b.refs["weapon"]
    if len(refs) != FALLBACK + 1:
        fail(f"ItemPMT relu : {len(refs)} groupes d'arme")
    pool = b.pools["weapon"]
    fb = refs[FALLBACK]
    if any(r != (0, fb[1]) for r in refs[FIRST:FALLBACK]) or pool[fb[1]] != a.pools["weapon"][a.refs["weapon"][FIRST][1]]:
        fail("ItemPMT relu : groupes nouveaux non vides ou « ???? » changé")
    for name in PER_GROUP:
        size = P.BLOBS[name][0]
        x, y = a.blobs[name], b.blobs[name]
        for g, _n, _gc, base in NEW:
            base = base_of(name, g, base)
            if y[g * size:(g + 1) * size] != x[base * size:(base + 1) * size]:
                fail(f"ItemPMT relu : {name} du groupe {g:#x}")
        b.blobs[name] = y[:FIRST * size] + x[FIRST * size:]
    b.refs["weapon"] = refs[:FIRST] + refs[FALLBACK:]
    return b


def configure(work, zone154):
    """Bornes et table, à la suite des autres mots (zone161 remplace zone154.EDITS : appeler après lui)."""
    if any(e["at"] == EDITS[0]["at"] for e in zone154.EDITS):
        return False
    zone154.EDITS = list(zone154.EDITS) + EDITS
    zone154.TABLES = list(zone154.TABLES) + [TABLE]
    print(f"phase 275 : {len(EDITS)} mots de borne, weapon_create_funcs -> {FALLBACK:#x} entrées")
    for name in LATER:                                    # phases suivantes du rang S : même appel (zone216.configure)
        spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(f"{name}.py"))
        mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
        if not hasattr(mod, "configure"):
            spec.loader.exec_module(mod)
        mod.configure(work, zone154)
    return True


if __name__ == "__main__":
    raise SystemExit(__doc__)
