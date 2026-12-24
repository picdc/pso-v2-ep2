#!/usr/bin/env python3
"""First Episode II area playable on the DC: zone 0x12 = GC map map_jungle04_00 (phase 152,
docs/dc/255-zone-ep2-1.md).

Builds, from the two discs, everything that cannot be versioned, then a GD-ROM image:
  1. map:      tools/convert/cli.py map (F7) on Scene/map_jungle04_00 of the GC disc -> MAP_JUNGLE04_00N/D/C/R.REL,
               S.NJ, S.NJM, S.PVM and MAP_JUNGLE04.PVM in /PSO/SCENE (direct compile estimate checked against the
               d.rel buffer of zone 0x12, ext/zone152/zones.json);
  2. Dolmolm:  model and GC movement table as tools/dc/enemy145.py (/PSO/ZONE145_DOLM.BML, gc_move.cpp);
  3. light:    entries 0x1A (normal) and 0x4A (Ultimate, +0x30 as in the GC code 80133FF8) of the GC
               lightentry.bin -> gc_light.cpp (ext152_light);
  4. sound:    tools/convert/cli.py se-add (F8): SE_DUEL02.MLT of the CDI (bank of the Temple, whose enemies
               the zone uses) + the 6 Dolmolm sounds of GC set 16 at 11 025 Hz -> /PSO/SE_JUNGLE.MLT, ids
               0x30044..0x30049 (checked: bank 3 had 68 entries); music: jungle.adx of the GC disc copied as
               /PSO/JUNGLE.ADX (quest music 12, word 8C336874, ext/zone152/core.json);
  5. code:     tools/dc/relocate.py on a copy of ext/zone152/zones.json whose include list adds the generated
               sources (15 zone tables moved with a 19th entry, 5 bounds, zones148 detours, zone152 code);
               tables of zone152.cpp read back against the image; qemu-sh4: the zone functions of the RAM left
               by the stub for zones 0..0x13 against the relink A;
  6. quest:    offline quest "zone152" (machinery of tools/dc/zone144.py): floor 0 = city + an area warp to floor
               0x11; floor 0x11 -> zone 0x12 (qop F80D); placements = the offline set map_jungle04_00_00_off of
               the GC disc (gsl_set_object/enemy/event.gsl): known objects kept, unknown ones replaced or removed,
               Episode II enemies replaced by Episode I ones or the Dolmolm, events (.evt) kept; exit sphere at the
               GC exit warp; menu entry quest15 taken over;
  7. image:    tools/dc/gdi_build.py from the input CDI (DP_ADDRESS.JPN, menus replaced; files added), read back
               (sectors, ISO, every file), then the checks of this tool on the written image; budget (heap, VRAM,
               sound RAM) against docs/11-etude-ram.md.

Usage:
  python3 -I tools/dc/zone152.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone152.py selftest --work DIR        (steps 5 without disc data: defaults of ext/zone152)
Outputs contain both games: keep them out of the repository.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
LOAD = 0x8C010000


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


zone148 = _load("zone148")
relocate = zone148.relocate
zone144 = zone148.zone144
cdi_iso = zone148.cdi_iso
gdi_build = zone144.gdi_build
enemy145 = _load("enemy145")

MANIFEST = EP2 / "ext" / "zone152" / "zones.json"
ZONE, FLOOR = 0x12, 0x11
GC_ZONE = 0x1A                                   # jungle04 in the GC zone tables (804991A8, 804C2358)
MAP = "map_jungle04_00"
MAP_FILES = ["MAP_JUNGLE04_00N.REL", "MAP_JUNGLE04_00D.REL", "MAP_JUNGLE04_00C.REL", "MAP_JUNGLE04_00R.REL",
             "MAP_JUNGLE04_00S.NJ", "MAP_JUNGLE04_00S.NJM", "MAP_JUNGLE04_00S.PVM", "MAP_JUNGLE04.PVM"]
SET = "map_jungle04_00_00_off"                   # offline set of map variant 00 (gsl_set_*.gsl)
DBUF = 0xE0000                                   # d.rel buffer of zone 0x12 (zones.json)
SE_BASE = "PSO/SE_DUEL02.MLT"
SE_OUT = "/PSO/SE_JUNGLE.MLT"                    # "se_jungle.mlt" in zone152.cpp
DOLM_IDS = ["0x4003AD00", "0x4003A801", "0x4003A802", "0x4003B203", "0x4003A804", "0x4003B205"]
DOLM_SE0 = 0x30044                               # DOLM_SE in zone152.cpp
SE_PITCH = "0x7000"                              # 11 025 Hz
ADX_GC, ADX_OUT = "jungle.adx", "/PSO/JUNGLE.ADX"   # "jungle.adx" in zone152.cpp
BML_PATH = enemy145.BML_PATH
QUEST = zone144.Quest(name="zone152", title="Jungle of zone 0x12",
                      short="Episode II on the DC:\nthe GameCube Mountain\n(jungle04) in zone 0x12.",
                      long=("Take the warp near the\ntelepipe gate to the\njungle of the new zone\n0x12, "
                            "cross it to the far\nwarp (phase 152 demo)."))
MUSIC = 12                                        # quest_bgm_name_table index (8C336874)
DROP_AREA = 10

# GC objects of the set: type -> (DC type, rule). Rules: keep, box (TOContainerAncientItemCommon, DC params
# of the Ruins boxes), warp (TObjAreaWarpForest to floor 0), drop.
OBJECTS = {
    0x0000: (0x0000, "keep"),    # TObjPlayerSet
    0x0003: (0x0003, "keep"),    # TObjMapWarpForest
    0x0008: (0x0008, "keep"),    # TObjEvtCollision (events of the .evt)
    0x000A: (0x000A, "keep"),    # TOMineIcon01
    0x000B: (0x000B, "keep"),    # TOMineIcon02
    0x000E: (0x000E, "keep"),    # TObjRoomId (added to the table of zone 0x12)
    0x0084: (0x0084, "keep"),    # TLazerFenceSw
    0x0096: (0x0096, "keep"),    # TObjLazerFenceExtra
    0x0200: (0x0161, "box"),     # TObjContainerJung -> TOContainerAncientItemCommon
    0x0203: (0x0161, "box"),     # TObjContainerJungEx -> idem
    0x02B0: (0x0161, "box"),     # TContainerAncient01R -> idem
    0x0201: (0x0002, "warp"),    # TObjWarpJung -> TObjAreaWarpForest (to floor 0)
}
# GC enemies: (type, param6) -> (DC type, keep param6). Episode I ones of the Temple tables, or the Dolmolm.
ENEMIES = {
    (0xD7, 0): (0x63, False),    # Ul Gibbon -> Evil Shark
    (0xD7, 1): (0x40, False),    # Zol Gibbon -> Hildebear
    (0xD5, 0): (0xDD, True),     # Merillia -> Dolmolm
    (0xD5, 1): (0xDD, True),     # Meriltas -> Dolmdarl
    (0xD9, 0): (0x60, False),    # Gee -> Grass Assassin
    (0xD4, 0): (0x82, False),    # Sinow Berill (Stelth) -> Sinow Beat
    (0xD8, 0): (0xA4, False),    # Gibbles -> Chaos Bringer
}
NAMES = {0x0000: "TObjPlayerSet", 0x0003: "TObjMapWarpForest", 0x0008: "TObjEvtCollision", 0x000A: "TOMineIcon01",
         0x000B: "TOMineIcon02", 0x000E: "TObjRoomId", 0x0013: "TOHealGeneral", 0x0018: "TObjFogCollisionSwitch",
         0x0027: "TObjRaderIcon", 0x0084: "TLazerFenceSw", 0x008B: "TObjComputer", 0x0096: "TObjLazerFenceExtra",
         0x0167: "TOTrapAncient02R", 0x0200: "TObjContainerJung", 0x0201: "TObjWarpJung", 0x0202: "TObjDoorJung",
         0x0203: "TObjContainerJungEx", 0x0205: "TOKeyJungleMain", 0x0206: "TORockJungleS01",
         0x0207: "TORockJungleM01", 0x0208: "TORockJungleL01", 0x0209: "TOGrassJungle", 0x0210: "TOTrapChainSawKey",
         0x0228: "TOTrapSeabed01", 0x0229: "TOCapsuleLabo", 0x02B0: "TContainerAncient01R",
         0x0002: "TObjAreaWarpForest", 0x0161: "TOContainerAncientItemCommon",
         0x40: "Hildebear", 0x60: "Grass Assassin", 0x63: "Evil Shark", 0x82: "Sinow Beat", 0xA4: "Chaos Bringer",
         0xDD: "Dolmolm/Dolmdarl", 0xD4: "Sinow Berill", 0xD5: "Merillia/Meriltas", 0xD7: "Ul/Zol Gibbon",
         0xD8: "Gibbles", 0xD9: "Gee"}
EVT_ARGS = {0: 0, 1: 0, 8: 4, 9: 4, 0xA: 2, 0xB: 2, 0xC: 4, 0xD: 4}     # opcodes of the DC table 8C3255A0
# docs/11-etude-ram.md (measured): zone budgets
HEAP_Z, HEAP_Z_EXT, VRAM_V, AICA_END, AICA_MAX_DISC = 4251118, 3726830, 2952016, 0x200000, 0x1EBCA0


# Distance de vue par carte : budget tenu à quatre personnages (docs/dc/464-budget-ta.md, 468-vue-quatre.md, 520-mesures-variantes.md) ; comme cull.VIEW_LIMITS
VIEW_MAX = {None: 800, "map_jungle02": 460, "map_jungle03": 520, "map_jungle05": 650, "map_jungle06": 650, "map_space01": 1200, "map_space02": 1300,
            "map_seabed01": 520, "map_seabed02": 480}


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def cli(*args):
    if args[0] == "map":                                  # phase 354 : budget de la zone du TA (docs/dc/464-budget-ta.md)
        args += ("--view-max", VIEW_MAX.get(str(args[2]).rsplit("_", 1)[0], VIEW_MAX[None]))
    r = subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), *map(str, args)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"tools/convert/cli.py {args[0]} : {(r.stdout + r.stderr).strip()[-1500:]}")
    return r.stdout


# ---------------------------------------------------------------------------------------------
# GC data
# ---------------------------------------------------------------------------------------------

def gc_light_source(light, zones=()):
    """gc_light.cpp: GC lightentry.bin = 0x30 normal + 0x30 Ultimate entries of 0x44 bytes, little endian like the DC
    file (checked: the first 22 of 54 DC entries are byte-identical)."""
    if len(light) != 0x60 * 0x44:
        raise SystemExit(f"lightentry.bin : {len(light)} octets inattendus")
    rows, shown = [], []
    for k in [z + d for z in zones or [GC_ZONE] for d in (0, 0x30)]:
        w = struct.unpack_from("<17I", light, k * 0x44)
        f = struct.unpack_from("<17f", light, k * 0x44)
        if not all(math.isfinite(x) and abs(x) < 100 for x in f):
            raise SystemExit(f"lightentry.bin : entrée {k:#x} inattendue")
        rows.append("    " + ", ".join(f"0x{x:08X}" for x in w) + ",")
        shown.append((k, [round(x, 3) for x in f]))
    src = ("// Généré par tools/dc/zone152.py depuis lightentry.bin (disque GC) : ne pas versionner.\n"
           + (f"// Zones {', '.join(hex(z) for z in zones)} : normal puis ultime.\n" if zones else
              f"// Entrées {GC_ZONE:#x} (normal) et {GC_ZONE + 0x30:#x} (ultime) : lumière de jungle04.\n") +
           "// @flags -O4\n"
           "extern \"C\" const unsigned long ext152_gc_light["
           + str(2 * max(len(zones), 1)) + " * 17] = {\n" + "\n".join(rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext152_light = ext152_gc_light;\n")
    return src, shown


def evt_check(ev):
    """Events of a .evt: every action type 1 (spawn), every opcode in the DC table. Returns the list."""
    so, eo, n, _ = struct.unpack_from("<4I", ev, 0)
    out = []
    for i in range(n):
        eid, fl, ty, room, wave, delay, sc = struct.unpack_from("<IHHHHII", ev, eo + i * 0x14)
        if ty not in (0, 1):
            raise SystemExit(f".evt : événement {eid:#x} de type {ty} (table DC 8C3254F0 : 0, 1)")
        p, ops = so + sc, []
        while True:
            op = ev[p]
            if op not in EVT_ARGS:
                raise SystemExit(f".evt : événement {eid:#x} : opcode {op:#x} absent de la table DC 8C3255A0")
            ops.append((op, ev[p + 1:p + 1 + EVT_ARGS[op]]))
            p += 1 + EVT_ARGS[op]
            if op == 1:
                break
        out.append((eid, room, wave, delay, ops))
    return out


def convert_sets(o, e):
    """GC placements -> DC entries of floor 0x11; returns (objects, enemies, counts, exits)."""
    objs, cnt, exits, sets = [], {}, [], []
    for i in range(0, len(o) - 0x43, 0x44):
        x = bytearray(o[i:i + 0x44])
        t = struct.unpack_from("<H", x)[0]
        new, rule = OBJECTS.get(t, (None, "drop"))
        k = (t, new, rule)
        cnt[k] = cnt.get(k, 0) + 1
        if rule == "drop":
            continue
        struct.pack_into("<HHHH", x, 0, new, 0, 0, 0)            # type, flags, index, (pad)
        struct.pack_into("<H", x, 8, 0)                          # entity id (assigned by the game)
        struct.pack_into("<I", x, 0x40, 0)                       # object pointer (written by the game)
        if rule == "box":
            q4 = struct.unpack_from("<I", x, 0x34)[0] if t == 0x0203 else 0
            struct.pack_into("<3f3I", x, 0x28, 0.0, 1.0, 0.0, q4 if q4 in (0, 0x1000000) else 0, 0, 0)
        elif rule == "warp":
            struct.pack_into("<3f3I", x, 0x28, 1.0, 1.0, 1.0, 0, 0, 0)     # area warp to floor 0
            exits.append((struct.unpack_from("<H", x, 0xC)[0], struct.unpack_from("<3f", x, 0x10)))
        elif callable(rule):                                     # rule of a later phase (tools/dc/zone163.py)
            rule(x)
        objs.append(bytes(x))
        if new == 0x0000:
            sets.append(bytes(x))
    for s in sets:                                               # kind 1 copies (8C01E888 player_find_spawn_set)
        x = bytearray(s)
        struct.pack_into("<I", x, 0x34, 1)
        objs.append(bytes(x))
        cnt[(0, 0, "kind1")] = cnt.get((0, 0, "kind1"), 0) + 1
    enes, ecnt = [], {}
    for i in range(0, len(e) - 0x47, 0x48):
        x = bytearray(e[i:i + 0x48])
        t, p6 = struct.unpack_from("<H", x)[0], struct.unpack_from("<h", x, 0x40)[0]
        if (t, p6) not in ENEMIES:
            raise SystemExit(f"ennemi GC {t:#x} (param6 {p6}) sans remplacement")
        new, keep6 = ENEMIES[(t, p6)]
        ecnt[(t, p6, new)] = ecnt.get((t, p6, new), 0) + 1
        struct.pack_into("<HHHHHH", x, 0, new, 0, 0, 0, FLOOR, 0)   # type, flags, index, children, floor, id
        struct.pack_into("<5f", x, 0x2C, 0, 0, 0, 0, 0)          # GC-only parameters
        struct.pack_into("<hh", x, 0x40, p6 if keep6 else 0, 0)
        struct.pack_into("<I", x, 0x44, 0)
        enes.append(bytes(x))
    return objs, enes, cnt, ecnt, exits


def city_layout(o, e, col, rms):
    """Floor 0: city objects minus the lobby warp 0x44, plus an area warp 0x0002 to floor 0x11 (zone144 recipe)."""
    objs = [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)]
    keep = [x for x in objs if struct.unpack_from("<H", x)[0] != 0x0044]
    main = [x for x in objs if struct.unpack_from("<H", x)[0] == 0x0043]
    room = struct.unpack_from("<H", main[0], 0xC)[0]
    mx, my, mz = struct.unpack_from("<3f", main[0], 0x10)
    sets = [struct.unpack_from("<3f", x, 0x10) for x in objs
            if struct.unpack_from("<H", x)[0] == 0 and struct.unpack_from("<H", x, 0xC)[0] == room]
    for dx, dz in ((-35, 45), (-35, -45), (0, 50), (0, -50), (-60, 0)):
        x, z = mx + dx, mz + dz
        y = zone144.flat_y(col, rms[room], x, z)
        if y is not None and all(math.hypot(x - a, z - c) >= 25 for a, _, c in sets):
            warp = zone144.obj_entry(0x0002, room, x, y, z, 0, (1.0, 1.0, 1.0), (FLOOR, 0, 0))
            return keep + [warp], (room, x, y, z), len(e) // 0x48
    raise SystemExit("ville : aucune place libre pour le téléporteur de zone")


def script(trigger):
    a = zone144.Asm()
    a.label(0)
    a.regs(0, 0, 0, 0, 0)
    a.op("map_designate", 0)                       # floor 0: city, objects of the .dat
    a.regs(0, FLOOR, 0, 0, 0)
    a.op("map_designate", 0)                       # floor 0x11, variant 0 (map_variations of the area warp)
    for floor, zone in ((0, 0), (FLOOR, ZONE)):    # quest_floor_maps (mode 2 of ext/zones148)
        a.regs(0, floor, zone, 0, 0, 0)
        a.op("map_designate_ex", 0)
    a.op("set_floor_handler", FLOOR, 11)
    a.op("set_qt_success", 30)
    a.op("ret")
    a.label(11)
    a.op("create_bgmctrl")
    a.op("enable_bgmctrl", MUSIC)
    a.regs(10, DROP_AREA)
    a.op("ba_set_box_drop_area", 10)
    a.regs(20, trigger[0], trigger[1], trigger[2], 40, 21)
    a.op("at_coords_call", 20)
    a.op("ret")
    a.label(21)                                    # exit reached: success, back to Pioneer 2
    a.regs(255, 1)
    a.regs(30, 0, 0)
    a.op("go_floor", 30, 31)
    a.op("ret")
    a.label(30)
    a.op("window_msg", "You've been awarded 1000 Meseta.")
    a.op("bgm", 1)
    a.op("winend")
    a.op("pl_add_meseta", 0, 1000)
    a.op("ret")
    n = max(a.labels) + 1
    table = b"".join(struct.pack("<I", a.labels.get(i, 0xFFFFFFFF)) for i in range(n))
    return bytes(a.code), table


def quest_files(iso, rom, mapdir, objs, enes, evt, exits):
    rd = iso.read_file
    zone144.check_ops(zone144.op_formats(rom))
    ccol = zone144.Collision(rd("PSO/SCENE/MAP_CITY00_00C.REL"))
    crms = zone144.rooms(rd("PSO/SCENE/MAP_CITY00_00N.REL"))
    cobj, warp, nnpc = city_layout(rd("PSO/SET/MAP_CITY00_00O.DAT"), rd("PSO/SET/MAP_CITY00_00E.DAT"), ccol, crms)
    rms = zone144.rooms((mapdir / "MAP_JUNGLE04_00N.REL").read_bytes())
    col = zone144.Collision((mapdir / "MAP_JUNGLE04_00C.REL").read_bytes())
    snapped = []                                   # GC Gee cling to walls: a Grass Assassin walks, put it down
    for k, x in enumerate(enes):
        room = struct.unpack_from("<H", x, 0xC)[0]
        ex, ey, ez = struct.unpack_from("<3f", x, 0x14)
        wx, wz = zone144.to_world(rms[room], ex, ez)
        fy = col.floor_under(wx, rms[room][1] + ey + 5, wz)
        if fy is None:
            raise SystemExit(f"ennemi {k} : pas de sol sous ({wx:.0f}, {wz:.0f})")
        if abs(fy - (rms[room][1] + ey)) > 10:
            b = bytearray(x)
            struct.pack_into("<f", b, 0x18, fy - rms[room][1])
            enes[k] = bytes(b)
            snapped.append((k, struct.unpack_from("<H", x)[0], room, round(ey, 1), round(fy - rms[room][1], 1)))
    nofloor = []                                   # boxes with no floor under them (GC rock removed): dropped
    for k, x in enumerate(objs):
        if struct.unpack_from("<H", x)[0] != 0x0161:
            continue
        room = struct.unpack_from("<H", x, 0xC)[0]
        ox, oy, oz = struct.unpack_from("<3f", x, 0x10)
        wx, wz = zone144.to_world(rms[room], ox, oz)
        fy = col.floor_under(wx, rms[room][1] + oy + 5, wz)
        if fy is None or abs(fy - (rms[room][1] + oy)) > 10:
            nofloor.append((k, room, round(ox), round(oy), round(oz)))
    objs = [x for k, x in enumerate(objs) if k not in {n[0] for n in nofloor}]
    room, (x, y, z) = exits[0]                     # exit: GC warp of the first room (room 1, end of the map)
    wx, wz = zone144.to_world(rms[room], x, z)
    trigger = (int(round(wx)), int(round(rms[room][1] + y)), int(round(wz)))
    dat = zone144.dat_block(1, 0, b"".join(cobj)) + zone144.dat_block(2, 0, rd("PSO/SET/MAP_CITY00_00E.DAT"))
    dat += zone144.dat_block(1, FLOOR, b"".join(objs)) + zone144.dat_block(2, FLOOR, b"".join(enes))
    dat += zone144.dat_block(3, FLOOR, evt) + bytes(16)
    code, table = script(trigger)
    add = {f"/PSO/{QUEST.name.upper()}_J.DAT": dat}
    for i, l in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{QUEST.name.upper()}_{l}.BIN"] = zone144.quest_bin(code, table, i, QUEST)
    rep, slots = {}, {}
    for l in zone144.LANGS:
        rep[f"PSO/QTOFFTITLELIST_{l}.REL"], slots[l] = zone144.patch_menu(rd(f"PSO/QTOFFTITLELIST_{l}.REL"), QUEST)
    fmts = zone144.op_formats(rom)                 # music index 12 used by no quest of the disc
    for p in sorted(iso.files):
        if p.startswith("/PSO/QUEST/") and p.endswith(".BIN"):
            for _, _, op, _, args in zone144.disasm(rd(p), fmts):
                if op == 0xEB and args[0] == MUSIC:
                    raise SystemExit(f"{p} utilise enable_bgmctrl {MUSIC}")
    return add, rep, dict(warp=warp, npcs=nnpc, city_objs=len(cobj), trigger=trigger, slots=slots, snapped=snapped,
                           nofloor=nofloor)


# ---------------------------------------------------------------------------------------------
# Code: relocation, tables, qemu
# ---------------------------------------------------------------------------------------------

def work_manifest(work, gen_sources):
    """Copy of ext/zone152/zones.json whose include list takes the generated sources instead of the defaults."""
    man = json.loads(MANIFEST.read_text())
    inc = [str((MANIFEST.parent / "../zones148/ext.json").resolve())]
    if gen_sources:
        g = {"name": "zone152-gc", "comment": "généré par tools/dc/zone152.py", "base": man["base"],
             "limit": man["limit"], "stub_at": man["stub_at"], "sources": [str(s) for s in gen_sources],
             "include": [str(MANIFEST.parent / "core.json")]}
        (work / "gen152.json").write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n")
        inc.append(str(work / "gen152.json"))
    else:
        inc.append(str(MANIFEST.parent / "ext.json"))
    man["include"] = inc
    p = work / "zones.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return relocate.load_manifest(p)


def check_tables(reloc, img, say):
    """The tables of zone152.cpp (as the stub leaves them) against the image: Temple prefix, additions."""
    pk = (reloc / "ext" / "package.bin").read_bytes()
    _m, _v, base, size, _b, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    pay = pk[32 + 8 * n:32 + 8 * n + size]
    sym = {}
    for line in (reloc / "ext" / "ext.map").read_text().splitlines():
        v, nm = line.split()[:2]
        sym[nm.lstrip("_")] = int(v, 16)
    rd = lambda a, k: pay[a - base:a - base + k] if base <= a < base + size else img[a - LOAD:a - LOAD + k]
    u32 = lambda a: struct.unpack("<I", rd(a, 4))[0]
    ok = True
    for name, tab, entry, end_word, extra in (
            ("ext152_object_create", 0x8C2F7630, 16, 0xFFFF, [(0x0002, 0x8C033FCC), (0x000E, 0x8C1858FC)]),
            ("ext152_enemy_create", 0x8C2FA298, 16, 0xFFFF, [(0xDD, sym.get("ext152_dolm_create"))]),
            ("ext152_enemy_assets", 0x8C2FA8A4, 8, 0, [(sym.get("ext145_dolm_load_assets"),
                                                        sym.get("ext145_dolm_release_assets"))])):
        k = 0
        while u32(tab + k * entry) != end_word:
            k += 1
        a = sym[name]
        same = rd(a, k * entry) == img[tab - LOAD:tab - LOAD + k * entry]
        got = [tuple(struct.unpack("<2I", rd(a + (k + j) * entry, 8))) for j in range(len(extra))]
        end = struct.unpack("<I", rd(a + (k + len(extra)) * entry, 4))[0] == end_word
        good = same and got == extra and end
        ok &= good
        say(f"- {name} ({a:08X}) : {k} entrées identiques à {tab:08X} : {'oui' if same else 'NON'} ; ajouts "
            + ", ".join(f"{x[0]:#x}/{x[1]:08X}" for x in got) + f" ; fin : {'oui' if end else 'NON'}")
    pairs = sym["ext152_map_pairs"]
    s = [u32(pairs), u32(pairs + 4)]
    names = [rd(p, 20).split(b"\0")[0].decode() for p in s]
    good = names == ["map_jungle04", "map_jungle04_00"]
    ok &= good
    say(f"- ext152_map_pairs ({pairs:08X}) : {names}")
    bg = rd(sym["ext152_bgm_name"], 12).split(b"\0")[0]
    ok &= bg == b"jungle.adx"
    say(f"- ext152_bgm_name ({sym['ext152_bgm_name']:08X}) : {bg.decode()!r}")
    return ok, sym


CHANGED = {}                                            # {(zone, n° de FUNCS152): symbole attendu}, zones 0..0x11
FUNCS152 = ["get_current_map_area", "area_get_direct_compile_buffer_size", "map_variations_get_pairs(z)",
            "area_allows_item_drops(z)", "remap_enemy_effect_se(0x30001)", "remap_enemy_se_id(0x30005, 0)"]


def qemu_test(work, reloc, sym, say):
    """Zone functions (zone148 harness) on the RAM after the stub, zones 0..0x13, against the relink A."""
    exe = (reloc / "ext" / "exe.bin").read_bytes()
    pk = (reloc / "ext" / "package.bin").read_bytes()
    _m, _v, base, size, _b, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    ram = bytearray(exe)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", ram, a - LOAD, v)
    ram = bytes(ram).ljust(base - LOAD, b"\0") + pk[32 + 8 * n:32 + 8 * n + size]
    orig = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    new_r = zone148.run_qemu(work / "qemu-new", ram, False)
    if new_r is None:
        say("- qemu-sh4 absent : essai sauté")
        return None
    old_r = zone148.run_qemu(work / "qemu-old", orig, False)
    k = len(zone148.FUNCS)
    tab = lambda r, z: r[z * k:(z + 1) * k]
    olds = [list(tab(old_r, z)) for z in range(0x12)]
    for (z, i), nm in CHANGED.items():                  # changements voulus d'une phase suivante (phase 194 : ville)
        olds[z][i] = sym[nm]
        say(f"  zone {z:#x} : {FUNCS152[i]} -> {nm} ({sym[nm]:08X}), changement voulu")
    same = all(list(tab(new_r, z)) == olds[z] for z in range(0x12))
    got = tab(new_r, ZONE)
    t11 = tab(new_r, 0x11)
    want = [ZONE, DBUF, sym["ext152_map_pairs"], 1, t11[4], t11[5]]
    good = same and got == want and tab(new_r, 0x13)[2] == 0
    say(f"- qemu-sh4 : zones 0..0x11, {k} fonctions de zone identiques au relink A sans extension : "
        f"{'oui' if same else 'NON'}")
    for nm, g, w in zip(FUNCS152, got, want):
        say(f"  zone 0x12 : {nm:34} {g:#x} (attendu {w:#x})")
    say(f"  zone 0x13 : map_variations_get_pairs {tab(new_r, 0x13)[2]:#x} (attendu 0) : "
        + ("OK" if good else "ÉCHEC"))
    return good


def build_code(work, gen_sources, img, say):
    man = work_manifest(work, gen_sources)
    reloc = work / "reloc"
    say("déplacement (tools/dc/relocate.py, ext/zone152/zones.json) :")
    relocate.build(man, reloc, say=say)
    say("tables de ext/zone152/zone152.cpp :")
    ok, sym = check_tables(reloc, img, say)
    say("essai sous qemu-sh4 :")
    q = qemu_test(work, reloc, sym, say)
    if not ok or q is False:
        raise SystemExit("tables ou essai qemu-sh4 en échec")
    return reloc, sym


# ---------------------------------------------------------------------------------------------
# Checks on the written image, budget
# ---------------------------------------------------------------------------------------------

def check_image(gdi, src, repl, add, reloc, rom, mapdir, say):
    back = gdi_build.GdiIso(str(gdi))
    ok = True
    bj = back.read_file("DP_ADDRESS.JPN")
    ref = gdi_build.gd_fix_file("/DP_ADDRESS.JPN", (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes())[0]
    good = bj == ref
    ok &= good
    pk = (reloc / "ext" / "package.bin").read_bytes()
    n = struct.unpack_from("<I", pk, 24)[0]
    want = dict(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    pk_ok, base, plen, bss, hooks, payload = zone148.package_hooks(bj)
    good2 = pk_ok and hooks == want and payload == pk[32 + 8 * n:]
    ok &= good2
    say(f"- DP_ADDRESS.JPN relu : identique à celui de l'extension (mot GD-ROM compris) : {'oui' if good else 'NON'} ; "
        f"paquet {'valide' if pk_ok else 'INVALIDE'}, {base:08X} + {plen} (+ bss {bss}), {len(hooks)} mots posés : "
        f"{'conformes' if good2 else 'NON'}")
    for p, data in sorted(add.items()):
        got = back.read_file(p.lstrip("/"))
        good = got == data
        ok &= good
        if not p.startswith("/PSO/QUEST/"):
            say(f"- {p} : {len(got)} octets, relu {'identique' if good else 'DIFFÉRENT'} (sha1 {sha1(got)[:12]}…)")
    for p, data in sorted(repl.items()):
        if p != "DP_ADDRESS.JPN":
            good = back.read_file(p) == data
            ok &= good
    say("- quête relue :")
    ok &= check_quest(back, rom, say)
    b = cdi_iso.CdiIso(src)
    inside = [p for p in b.files if b.base <= b.files[p]["lba"] < b.end]
    fix = lambda p, blob: gdi_build.gd_fix_file(p, blob)[0]
    diff = sorted(p.lstrip("/") for p in inside if p not in back.files or fix(p, b.read_file(p)) != back.read_file(p))
    new = sorted(p.lstrip("/") for p in set(back.files) - set(b.files))
    good = diff == sorted(p.lstrip("/") for p in repl) and new == sorted(p.lstrip("/") for p in add)
    ok &= good
    say(f"- fichiers contre {os.path.basename(src)} : {len(inside) - len(diff)} identiques, modifiés {len(diff)} "
        f"({', '.join(diff)}), ajoutés {len(new)} : {'conforme' if good else 'INATTENDU'}")
    first, last = back.free_tail()
    say(f"- secteurs libres restants : {last - first + 1}")
    return ok


def check_quest(iso, rom, say):
    fmts = zone144.op_formats(rom)
    names = {v[0]: k for k, v in zone144.OPS.items()}
    ok = True
    binj = iso.read_file(f"PSO/QUEST/{QUEST.name.upper()}_E.BIN")
    for i, l in enumerate(zone144.LANGS):
        b = iso.read_file(f"PSO/QUEST/{QUEST.name.upper()}_{l}.BIN")
        ok &= b[:0x10] + b[0x11:] == binj[:0x10] + binj[0x11:] and b[0x10] == i
    prog = zone144.disasm(binj, fmts)
    head, tab = struct.unpack_from("<2I", binj, 0)
    if prog[-1][2] == 0 and not any(binj[head + prog[-1][1]:tab]):
        prog = prog[:-1]
    known = all(op in names or op == 0 for _, _, op, _, _ in prog)      # 0 : bourrage du code (nop)
    ok &= known
    say(f"  script : {len(binj)} octets, {len(prog)} instructions, opcodes connus : {'oui' if known else 'NON'} ; "
        f"map_designate_ex : {sum(1 for x in prog if names.get(x[2]) == 'map_designate_ex')}")
    blocks = zone144.parse_dat(iso.read_file(f"PSO/{QUEST.name.upper()}_J.DAT"))
    say("  .dat : " + ", ".join(f"(type {k}, étage {f:#x}, "
                                f"{len(d) // (0x44 if k == 1 else 0x48) if k != 3 else str(len(d)) + ' o.'})"
                                for k, f, d in blocks))
    col = zone144.Collision(iso.read_file("PSO/SCENE/MAP_JUNGLE04_00C.REL"))
    rms = zone144.rooms(iso.read_file("PSO/SCENE/MAP_JUNGLE04_00N.REL"))
    for k, f, d in blocks:
        if f != FLOOR or k == 3:
            continue
        sz, po = (0x44, 0x10) if k == 1 else (0x48, 0x14)
        far, worst = 0, 0.0
        types = {}
        for i in range(0, len(d), sz):
            t = struct.unpack_from("<H", d, i)[0]
            types[t] = types.get(t, 0) + 1
            room = struct.unpack_from("<H", d, i + 0xC)[0]
            if room not in rms:
                far += 1
                continue
            x, y, z = struct.unpack_from("<3f", d, i + po)
            wx, wz = zone144.to_world(rms[room], x, z)
            fy = zone144.Collision.floor_under(col, wx, rms[room][1] + y + 5, wz)
            dy = 1e9 if fy is None else abs(fy - (rms[room][1] + y))
            if k == 2 or t in (0x0000, 0x0002, 0x0161):
                worst = max(worst, dy if dy < 1e9 else worst)
                far += dy > 10
        good = far == 0 if k == 2 else True
        ok &= good
        say(f"  étage {f:#x} type {k} : {len(d) // sz} entrées ({', '.join(f'{t:#x}×{n}' for t, n in sorted(types.items()))}) ; "
            f"{'ennemis' if k == 2 else 'poses, boîtes, téléporteurs'} à plus de 10 du sol : {far} (pire écart {worst:.1f})")
    evt = [d for k, f, d in blocks if k == 3 and f == FLOOR]
    if len(evt) == 1:
        say(f"  événements : {len(evt_check(evt[0]))}, opcodes et types de la table DC")
    else:
        ok = False
    menu = True
    for l in zone144.LANGS:
        rel = iso.read_file(f"PSO/QTOFFTITLELIST_{l}.REL")
        root = zone144.rel_root(rel)
        ptr, count = struct.unpack_from("<2I", rel, root)
        hit = [i for i in range(count) if rel[ptr + i * 0x1D8 + 0x1C0:ptr + i * 0x1D8 + 0x1D0].split(b"\0")[0]
               == QUEST.name.encode()]
        flags = struct.unpack_from("<hh", rel, ptr + hit[0] * 0x1D8 + 0x1D0) if len(hit) == 1 else None
        menu = menu and flags == (-1, -1)
    ok &= menu
    say(f"  menus : {QUEST.name} dans les 5 QTOFFTITLELIST, drapeaux -1/-1 : {'oui' if menu else 'NON'}")
    return ok


def budget(work, mapdir, iso, bml_path, mlt_end, say):
    """Heap, VRAM, sound RAM of zone 0x12 with the model of docs/11 (tools/study/zone_model.py)."""
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                  # noqa: E402
    blk = zone_model.blk
    mh, files = zone_model.map_heap(str(mapdir), "MAP_JUNGLE04_00")
    g = work / "GSL_VERSUS02.GSL"
    g.write_bytes(iso.read_file("PSO/GSL_VERSUS02.GSL"))
    gh, gv = zone_model.gsl_mem(str(g))
    dh, dv = zone_model.loose_mem(str(bml_path.parent), [bml_path.name])
    heap = mh + blk(DBUF) + gh + dh
    pic = zone_model.transient([str(mapdir / "MAP_JUNGLE04_00D.REL")], [str(mapdir / "MAP_JUNGLE04.PVM")])
    vt = zone_model.tex(str(mapdir), ["MAP_JUNGLE04.PVM", "MAP_JUNGLE04_00S.PVM"])
    vram = vt + gv + dv
    say(f"- tas : carte {mh} ({', '.join(f'{k} {v}' for k, v in files.items() if v)}) + tampon d.rel {blk(DBUF)} "
        f"+ GSL du Temple {gh} + Dolmolm {dh} = {heap} octets ({heap / 1e6:.2f} Mo) ; budget {HEAP_Z} "
        f"(marge {HEAP_Z - heap}), avec la réserve de l'extension {HEAP_Z_EXT} (marge {HEAP_Z_EXT - heap})")
    say(f"- pointe de chargement : carte + tampon + {pic} = {mh + blk(DBUF) + pic} ; budget avec réserve {HEAP_Z_EXT}")
    say(f"- VRAM : carte {vt} + GSL {gv} + Dolmolm {dv} = {vram} octets ; budget {VRAM_V} (marge {VRAM_V - vram})")
    say(f"- RAM son : fin AICA de {SE_OUT} {mlt_end:#x} ; plus haute MLT du disque {AICA_MAX_DISC:#x} "
        f"(écart {mlt_end - AICA_MAX_DISC:+d}) ; fin de la RAM son {AICA_END:#x} (marge {AICA_END - mlt_end})")
    return dict(heap=heap, pic=mh + blk(DBUF) + pic, vram=vram, aica=mlt_end)


# ---------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "selftest"])
    ap.add_argument("--cdi")
    ap.add_argument("--gc-files")
    ap.add_argument("--gdi", metavar="DIR")
    ap.add_argument("--work")
    ap.add_argument("--rom", default=str(ROOT / "build" / "baserom.bin"))
    a = ap.parse_args()
    if a.cmd == "build" and not (a.cdi and a.gc_files and a.gdi):
        ap.error("build : --cdi, --gc-files et --gdi sont nécessaires")
    gdi = pathlib.Path(os.path.expanduser(a.gdi)).resolve() if a.gdi else None
    work = pathlib.Path(os.path.expanduser(a.work)).resolve() if a.work else (gdi.parent / "zone152-work" if gdi else None)
    if not work:
        ap.error("--work nécessaire")
    for p in (gdi, work):
        if p and (str(p).startswith(str(EP2) + os.sep) or str(p).startswith(str(ROOT) + os.sep)):
            raise SystemExit(f"{p} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    img = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    if a.cmd == "selftest":
        build_code(work, None, img, say)
        (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
        return 0

    gc = pathlib.Path(os.path.expanduser(a.gc_files)).resolve()
    src = os.path.expanduser(a.cdi)
    rom = open(a.rom, "rb").read()
    iso = cdi_iso.CdiIso(src)
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gsl                              # noqa: E402

    # 1. map
    mapdir = work / "map"
    if mapdir.exists():
        shutil.rmtree(mapdir)
    out = cli("map", gc / "Scene", MAP, mapdir, "--budget", hex(DBUF), "--log", work / "map-log.json")
    log = json.loads((work / "map-log.json").read_text())
    est = log["n_rel"]["direct_compile_estimate"]
    say("carte : " + out.strip().splitlines()[-1])
    have = sorted(p.name for p in mapdir.iterdir())
    if have != sorted(MAP_FILES) or est > DBUF:
        raise SystemExit(f"carte : fichiers {have} ou compilation {est} > tampon {DBUF:#x}")
    say(f"carte : compilation directe estimée {est} octets pour un tampon de {DBUF} (marge {DBUF - est})")
    for f in MAP_FILES:
        say(f"  /PSO/SCENE/{f} : {(mapdir / f).stat().st_size} octets")

    # 2. Dolmolm (model, movement) as tools/dc/enemy145.py
    gsl_data = (gc / enemy145.GSL).read_bytes()
    ent = [e for e in gsl.read(gsl_data) if e.name == enemy145.GC_BML]
    (work / enemy145.GC_BML).write_bytes(ent[0].payload())
    bml_path = work / "ZONE145_DOLM.BML"
    cli("conv", work / enemy145.GC_BML, bml_path)
    gsl_, bml, prs = enemy145.convert_tools(str(EP2))
    _arc, entries = enemy145.read_bml(bml, prs, bml_path.read_bytes())
    want = enemy145.MODELS + [f"{m}_abgc01_wola_body.njm" for m in enemy145.MOTIONS]
    if [n for n, _, _ in entries] != want:
        raise SystemExit("BML du Dolmolm : entrées inattendues")
    say(f"Dolmolm : {BML_PATH}, {bml_path.stat().st_size} octets, sha1 {sha1(bml_path.read_bytes())[:12]}…")
    msrc, _ = enemy145.gc_move_source((gc / enemy145.BP_FILE).read_bytes())
    (work / "gc_move.cpp").write_text(msrc)

    # 3. light
    lsrc, shown = gc_light_source((gc / "lightentry.bin").read_bytes())
    (work / "gc_light.cpp").write_text(lsrc)
    for k, f in shown:
        say(f"lumière GC {k:#x} : {f}")

    # 4. sound, music
    base_mlt = work / "SE_DUEL02.MLT"
    base_mlt.write_bytes(iso.read_file(SE_BASE))
    lst = cli("mlt-list", base_mlt)
    n3 = [l for l in lst.splitlines() if l.startswith("SOSB 3")]
    if not n3 or "entrées 68," not in n3[0]:
        raise SystemExit(f"SE_DUEL02.MLT : banque 3 inattendue {n3}")
    se_path = work / "SE_JUNGLE.MLT"
    cli("se-add", base_mlt, gc / "sound.bin", gc / "PsoV3.dol", se_path, "--set", "16", "--ids", ",".join(DOLM_IDS),
        "--pitch", SE_PITCH, "--json", work / "dolmolm-se.json")
    lst2 = cli("mlt-list", se_path)
    end = [l for l in lst2.splitlines() if l.startswith("fin AICA")][0]
    mlt_end = int(end.split()[2], 16)
    n3b = [l for l in lst2.splitlines() if l.startswith("SOSB 3")][0]
    if "entrées 74," not in n3b:
        raise SystemExit(f"SE_JUNGLE.MLT : banque 3 {n3b}")
    say(f"sons : {SE_OUT} = SE_DUEL02.MLT + 6 sons du Dolmolm (jeu GC 16, 11 025 Hz), banque 3 : 68 -> 74 entrées, "
        f"ids {DOLM_SE0:#x}..{DOLM_SE0 + 5:#x} ; {se_path.stat().st_size} octets ; {end}")
    adx = (gc / ADX_GC).read_bytes()
    if adx[:2] != b"\x80\x00" or adx[4] != 3:
        raise SystemExit(f"{ADX_GC} : en-tête ADX inattendu")
    say(f"musique : {ADX_GC} -> {ADX_OUT} ({len(adx)} octets, {struct.unpack('>I', adx[8:12])[0]} Hz, "
        f"{adx[7]} voies), musique de quête {MUSIC}")

    # 5. code
    reloc, sym = build_code(work, [work / "gc_light.cpp", work / "gc_move.cpp"], img, say)

    # 6. quest
    S = {}
    for g in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl"):
        for e in gsl.read((gc / g).read_bytes()):
            S[e.name] = e.payload()
    o, e, evt = S[SET + "o.dat"], S[SET + "e.dat"], S[SET + ".evt"]
    events = evt_check(evt)
    objs, enes, cnt, ecnt, exits = convert_sets(o, e)
    say(f"placements GC {SET} : {len(o) // 0x44} objets, {len(e) // 0x48} ennemis, {len(events)} événements")
    for (t, new, rule), k in sorted(cnt.items()):
        if rule == "kind1":
            say(f"  objet : {k} TObjPlayerSet de sorte 1 ajoutés (copies)")
        else:
            what = {"keep": "gardé", "drop": "retiré"}.get(rule) or f"remplacé par {new:#06x} {NAMES[new]}"
            say(f"  objet {t:#06x} {NAMES.get(t, '?'):24} ×{k:3} : {what}" + (" (vers l'étage 0)" if rule == "warp" else ""))
    for (t, p6, new), k in sorted(ecnt.items()):
        say(f"  ennemi {t:#x} {NAMES[t]} (param6 {p6}) ×{k:2} -> {new:#x} {NAMES[new]}")
    add, repl, info = quest_files(iso, rom, mapdir, objs, enes, evt, exits)
    say(f"quête {QUEST.name} : étage 0 = ville ({info['city_objs']} objets, téléporteur de zone salle {info['warp'][0]} "
        f"vers l'étage {FLOOR:#x}), étage {FLOOR:#x} -> zone {ZONE:#x}, sortie {info['trigger']} (rayon 40), "
        f"musique {MUSIC}, rang du menu {info['slots']}")
    for k, t, room, y0, y1 in info["snapped"]:
        say(f"  ennemi n° {k} ({t:#x}, salle {room}) : en l'air sur le GC, posé au sol (y {y0} -> {y1})")
    for k, room, x, y, z in info["nofloor"]:
        say(f"  boîte n° {k} (salle {room}, {x}, {y}, {z}) : pas de sol dessous sur le DC, retirée")
    repl["DP_ADDRESS.JPN"] = (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes()
    for f in MAP_FILES:
        add[f"/PSO/SCENE/{f}"] = (mapdir / f).read_bytes()
    add[SE_OUT] = se_path.read_bytes()
    add[ADX_OUT] = adx
    add[BML_PATH] = bml_path.read_bytes()

    # 7. GDI
    say("")
    say("image GDI :")
    res = gdi_build.build(cdi_iso.CdiIso(src), str(gdi), repl, add, say=say)
    ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("contrôles sur le GDI écrit :")
    ok &= check_image(res["gdi"], src, repl, add, reloc, rom, mapdir, say)
    say("budget (modèle de docs/11-etude-ram.md) :")
    budget(work, mapdir, iso, bml_path, mlt_end, say)
    sums = (gdi / "SHA1SUMS").read_text() if (gdi / "SHA1SUMS").exists() else ""
    say("SHA1SUMS :\n" + sums.strip())
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
