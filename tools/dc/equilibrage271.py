#!/usr/bin/env python3
"""Phases 271 à 273 (docs/dc/391, 392, 393) : MST des armes, niveaux max de technique par classe, bonus de technique des
armes. Code de l'équilibrage GC : seulement avec --equilibrage gc (gc_any(), phase 257). En ep, rien n'est lié.

  271  ext271_mst : seconde case du bonus de stats d'une arme (5 = MST), lue dans item_compute_stat_bonuses (8C1C85FC).
       Les données : tools/dc/items176.py (boost_with_mst), dans l'ItemPMT.
  272  ext272_refused : table GC des niveaux max (technique x classe) ; player_check_item_requirements (8C16380C) et la
       copie ext179 de item_test_usage_flags (8C1C93B8, ext/items176) la lisent au lieu de « 15 hors force ».
  273  ext273_power, ext273_lockon_configure : gain des MERGE (phase 183) plus gain de l'arme tenue (table GC) ;
       ext/items176 appelle ext273_power au lieu de ext183_power, Grants (8C0B3C58) aussi.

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
    print("phases 271 à 273 : MST des armes, niveaux max de technique et bonus de technique du GC liés")
    return True


if __name__ == "__main__":
    raise SystemExit(__doc__)
