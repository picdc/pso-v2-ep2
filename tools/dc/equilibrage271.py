#!/usr/bin/env python3
"""Phases 271 à 273 et 326 (docs/dc/391, 392, 393, 445) : MST des armes, niveaux max de technique par classe, bonus de technique des
armes. Code de l'équilibrage GC : seulement avec --equilibrage gc (gc_any(), phase 257). En ep, rien n'est lié.

  271  ext271_mst : seconde case du bonus de stats d'une arme (5 = MST), lue dans item_compute_stat_bonuses (8C1C85FC).
       Les données : tools/dc/items176.py (boost_with_mst), dans l'ItemPMT.
  272  ext272_refused : table GC des niveaux max (technique x classe) ; player_check_item_requirements (8C16380C) et la
       copie ext179 de item_test_usage_flags (8C1C93B8, ext/items176) la lisent au lieu de « 15 hors force ».
  273  ext273_power, ext273_lockon_configure : gain des MERGE (phase 183) plus gain de l'arme tenue (table GC) ;
       ext/items176 appelle ext273_power au lieu de ext183_power, Grants (8C0B3C58) aussi.
  326  ext326_cost_base : coût en PT du GC, dans tech_get_level_params (8C0ADF80) ; ext326_class_gain : bonus de classe des
       techniques d'attaque, ajouté au gain d'ext273_power ; ext326_set_attacker : MST entière d'un joueur dans
       TObjAction_receive_attack (8C047E80). Tables contrôlées contre PsoV3.dol (check_dol).

Construction : tools/dc/zone216.py appelle configure() après equilibrage.configure(). En gc, ext/equilibrage271/core.json
est lié, et une retouche de construction (zone154.MANIFEST_EDITS) remplace le manifeste d'ext/items176 par une copie de
travail : un motif de plus dans 8C1C93B8, ext183_power -> ext273_power, le mot 8C0DA17C vers ext273_lockon_configure.
La retouche s'applique au moment de lier : après la fusion du Rabarta de Lieux (regles236.merge_rabarta), quelle que soit
la chaîne. Contrôle des tables contre l'ItemPMT du GC : check(), appelé par items176.generate en gc.
"""
import importlib.util
import json
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "equilibrage271"
CORE = EXT / "core.json"
TECHS, CLASSES = 19, 12
TECH_NAMES = ("Foie Gifoie Rafoie Barta Gibarta Rabarta Zonde Gizonde Razonde Grants Deband Jellen Zalure Shifta Ryuker "
              "Resta Anti Reverser Megid").split()
ROOT_MAX_TECH, ROOT_TECH_BOOST = 0x40, 0x4C            # racine de l'ItemPMT V3 (GC 8011C3A0, 8011C26C)
ITEMS = "items176-core"                                # nom du manifeste d'ext/items176 (et de sa copie du Rabarta)
USAGE = "8C1C93B8"
USAGE_EDITS = [
    {"find": "// @addr 8C1C93B8 _item_test_usage_flags\n",
     "replace": "extern \"C\" long ext272_refused(void *p, long tech, long level);   // phase 272\n"
                "// @addr 8C1C93B8 _item_test_usage_flags\n"},
    {"find": "                if (!player_matches_equip_flags(p, 0xFC) && lv > 14)\n",
     "replace": "                if (ext272_refused(p, d->data1[4], lv))\n"},
]
POWER = ("ext183_power(", "ext273_power(")
POWER_USERS = 9                                        # init_params des neuf techniques d'attaque (phases 183 à 187)
LOCKON = ("8C0DA17C", "ext183_lockon_configure", "ext273_lockon_configure")
RENAMED = {(0, 0x17, 0)}                               # SORCERER'S CANE (GC), C-SORCERER'S CANE (Ver.2) : même arme, même code


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def fail(msg):
    raise SystemExit(f"phases 271 à 273 : {msg}")


# ---- tables du GC ------------------------------------------------------------------------------------------------
def _root(gc_raw):
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    return u, u(len(gc_raw) - 16)


def max_tech(gc_raw):
    """Niveaux max du GC (base 0, 255 interdit) : [technique][classe], 19 x 12 (GC 8011C3A0 : table + tech * 12 + classe)."""
    u, root = _root(gc_raw)
    at = u(root + ROOT_MAX_TECH)
    return [list(gc_raw[at + CLASSES * t:at + CLASSES * (t + 1)]) for t in range(TECHS)]


def tech_boost(gc_raw, index):
    """Entrée de la table des bonus de technique : trois (technique, drapeaux, gain), technique 255 = vide."""
    u, root = _root(gc_raw)
    at = u(root + ROOT_TECH_BOOST) + 24 * index
    return [(gc_raw[at + 8 * j], gc_raw[at + 8 * j + 1], round(struct.unpack_from(">f", gc_raw, at + 8 * j + 4)[0], 4))
            for j in range(3)]


def weapon_rows(gc_raw, gc, code):
    """Armes GC à bonus de technique : (groupe DC, variante DC, [3 techniques], [3 gains]) ; code(c) : code DC du code GC."""
    P = _load("items176").w146.converters(EP2)["itempmt"]
    rows, lost = [], []
    for c, r in sorted(P._code_index(gc).items()):
        if c[0] != 0 or not r.get("tech_boost"):
            continue
        d = c if c in RENAMED else code(c)
        if not d:
            lost.append(c)
            continue
        e = tech_boost(gc_raw, r["tech_boost"])
        rows.append((d[1], d[2], [t for t, _f, _g in e], [g if t != 255 else 0.0 for t, _f, g in e]))
    return sorted(rows), lost


# ---- tables des sources ------------------------------------------------------------------------------------------
def source_max_tech():
    src = (EXT / "eq272.cpp").read_text(encoding="utf-8")
    body = src[src.index("max_level[TECHS][CLASSES] = {"):]
    return [[int(x) for x in m.split(",")] for m in re.findall(r"^    \{ ([\d, ]+) \},", body[:body.index("\n};")], re.M)]


def source_weapons():
    src = (EXT / "eq273.cpp").read_text(encoding="utf-8")
    body = src[src.index("weapons[WEAPONS] = {"):]
    out = []
    for g, v, t, f in re.findall(r"^    \{ (\w+), (\w+), \{ ([\d, ]+) \}, \{ ([\d., f]+) \} \},", body[:body.index("\n};")], re.M):
        out.append((int(g, 0), int(v, 0), [int(x) for x in t.split(",")], [float(x.strip().rstrip("f")) for x in f.split(",")]))
    if f"WEAPONS = {len(out)}," not in src:
        fail("eq273.cpp : nombre d'armes")
    return out


def check(C, gc_raw, gc, code):
    """Les tables d'ext/equilibrage271 sont celles du GC. Rend une ligne pour le journal."""
    want = max_tech(gc_raw)
    if source_max_tech() != want:
        fail(f"{EXT}/eq272.cpp : table des niveaux max, attendue {want}")
    rows, lost = weapon_rows(gc_raw, gc, code)
    if source_weapons() != rows:
        fail(f"{EXT}/eq273.cpp : table des armes, attendue {rows}")
    if lost:
        fail(f"armes GC à bonus de technique sans code DC : {lost}")
    return (f"phases 272 et 273 : niveaux max de technique du GC ({TECHS} x {CLASSES}) et {len(rows)} armes à bonus de "
            f"technique conformes à l'ItemPMT du GC")


# ---- phase 326 : tables de PsoV3.dol ------------------------------------------------------------------------------
GC_CLASS_BONUS = 0x804C4EA0                            # 12 pointeurs vers 19 flottants (GC 801AF94C)
GC_COST, GC_COST_PCT = 0x10, 0x23                      # ligne de 804CC5BC : s16 de base, pourcentage du niveau (GC 8022D45C)
ATTACKS = 10                                           # Foie à Grants


def dol_costs(dol):
    T = _load("tec281")
    rows = [T.dol_read(dol, T.GC_ROWS + T.GC_ROW * t, T.GC_ROW) for t in range(TECHS)]
    return [(struct.unpack_from(">h", r, GC_COST)[0], r[GC_COST_PCT]) for r in rows]


def dol_class_bonus(dol):
    """Bonus de technique du GC : [classe][technique], 12 x 19."""
    rd = _load("tec281").dol_read
    at = struct.unpack(">12I", rd(dol, GC_CLASS_BONUS, 4 * CLASSES))
    return [[round(x, 4) for x in struct.unpack(">19f", rd(dol, a, 4 * TECHS))] for a in at]


def source_326():
    """(coûts, bonus de classe en dixièmes) d'eq326.cpp."""
    src = (EXT / "eq326.cpp").read_text(encoding="utf-8")
    part = lambda head: src[src.index(head) + len(head):].split("\n};", 1)[0]
    costs = [(int(a), int(b)) for a, b in re.findall(r"\{ (\d+), (\d+) \}", part("costs[TECHS] = {"))]
    gains = [[int(x) for x in m.split(",")] for m in re.findall(r"^    \{ ([\d, ]+) \},", part("class_gain[CLASSES][ATTACKS] = {"), re.M)]
    return costs, gains


def check_dol(dol):
    """Les tables d'eq326.cpp sont celles de PsoV3.dol. Rend une ligne pour le journal."""
    costs, gains = source_326()
    if costs != dol_costs(dol):
        fail(f"{EXT}/eq326.cpp : coûts, attendus {dol_costs(dol)}")
    want = [[round(x * 10) for x in r[:ATTACKS]] for r in dol_class_bonus(dol)]
    if gains != want:
        fail(f"{EXT}/eq326.cpp : bonus de classe, attendus {want}")
    mask = [int(x) for x in re.search(r"class_bonus\[12\] = \{ ([\d, ]+) \}", (EXT / "eq433.cpp").read_text(encoding="utf-8"))[1].split(",")]
    bits = {10: 1, 13: 1, 15: 2, 16: 2, 18: 4}
    if any((r[t] == 1.0) != bool(m & b) for m, r in zip(mask, dol_class_bonus(dol)) for t, b in bits.items()):
        fail(f"{EXT}/eq433.cpp : bonus de portée des classes")
    T = _load("tec281")
    if any(struct.unpack_from(">f", T.dol_read(dol, T.GC_ROWS + T.GC_ROW * t, T.GC_ROW), 8)[0] != 60.0 for t in (10, 13, 15, 16)):
        fail(f"{EXT}/eq433.cpp : rayon de 60")
    return f"phase 326 : coûts en PT ({TECHS} techniques) et bonus de classe ({CLASSES} x {ATTACKS}) conformes à PsoV3.dol"


# ---- copie de travail du manifeste d'ext/items176 ---------------------------------------------------------------
def items_copy(work, includes):
    """Remplace dans includes le manifeste d'ext/items176 (ou sa copie de travail) par une copie retouchée (272, 273)."""
    found = [p for p in includes if json.loads(pathlib.Path(p).read_text(encoding="utf-8")).get("name", "").startswith(ITEMS)]
    if len(found) != 1:
        fail(f"manifeste {ITEMS} : {len(found)} trouvé(s) parmi les manifestes liés")
    src = pathlib.Path(found[0])
    man = json.loads(src.read_text(encoding="utf-8"))
    man["sources"] = [str((src.parent / x).resolve()) for x in man["sources"]]
    if "include" in man:
        man["include"] = [str((src.parent / x).resolve()) for x in man["include"]]
    spec = [f for f in man["proof_functions"] if f["orig"] == USAGE]
    if len(spec) != 1:
        fail(f"{src} : {len(spec)} fonctions de preuve en {USAGE}")
    spec[0]["edits"] += USAGE_EDITS
    users = 0
    for f in man["proof_functions"]:
        text = json.dumps(f["edits"])
        if POWER[0] in text:
            users += 1
            f["edits"] = json.loads(text.replace(POWER[0], POWER[1]))
    if users != POWER_USERS:
        fail(f"{src} : {users} fonctions appellent {POWER[0]}, {POWER_USERS} attendues")
    hook = [h for h in man["hooks"] if h.get("at") == LOCKON[0]]
    if len(hook) != 1 or hook[0]["target"] != LOCKON[1]:
        fail(f"{src} : mot {LOCKON[0]} vers {LOCKON[1]} attendu")
    hook[0]["target"] = LOCKON[2]
    man["name"] += "+equilibrage271"
    out = pathlib.Path(work) / "items176-equilibrage271.json"
    out.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return [out if p == found[0] else p for p in includes]


def configure(work, zone154):
    """En gc : lie ext/equilibrage271 et retouche le manifeste d'ext/items176 au moment de lier. En ep : rien."""
    if not _load("equilibrage").gc_any():
        print("phases 271 à 273 : équilibrage ep, rien de lié")
        return False
    if CORE not in zone154.INCLUDES:
        zone154.INCLUDES.append(CORE)
    if items_copy not in zone154.MANIFEST_EDITS:
        zone154.MANIFEST_EDITS.append(items_copy)
    print("phases 271 à 273 : MST des armes, niveaux max de technique et bonus de technique du GC liés\n"
          "phase 326 : coût en PT, bonus de technique par classe et part de la MST du GC liés")
    return True


if __name__ == "__main__":
    raise SystemExit(__doc__)
