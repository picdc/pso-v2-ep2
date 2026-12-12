#!/usr/bin/env python3
"""Offline quest "Spaceship & Temple" on the Enhancement Pack CDI (phase 144, docs/dc/249-zones-vr-1.md).

The quest takes the player from Pioneer 2 (floor 0) to the Spaceship (floor 0x10, zone VERSUS1,
map map_vs01_00) and then to the Temple (floor 0x11, zone VERSUS2, map map_vs02_02), with
Episode I enemies that the image already knows how to create in those zones
(8C2FA228 / 8C2FA298: Hildebear 0x40, Grass Assassin 0x60, Evil Shark 0x63, Sinow Beat 0x82,
Delsaber 0xA0, Chaos Bringer 0xA4; their assets are in the lists 8C2FA854 / 8C2FA8A4).

Nothing from the disc is kept in the repository: everything is generated at build time from the
CDI given on the command line.
  - placements: the rooms of map_vs01_00n.rel / map_vs02_02n.rel and the floor triangles of the
    matching c.rel are read from the CDI; enemies and player sets are put at fixed offsets in the
    rooms whose floor is flat (floor probe on the collision triangles), all in wave 0 (created
    when the floor is created, 8C09E20C floor_create_enemy_sets);
  - floor 0: the objects of map_city00_00o.dat without the lobby warp 0x44 (as every offline
    quest of the disc does) plus one area warp 0x0002 (TObjAreaWarpForest, area = param4 = 0x10),
    and the NPCs of map_city00_00e.dat;
  - script (.bin): label 0 designates the maps (qop C4: floor 0x10 -> variant 0, floor 0x11 ->
    variant 2) and sets the floor handlers (qop 95); each handler starts the quest music
    (qop ED/EB), sets the drop area of boxes and enemies (qop F86B) and puts a trigger sphere
    (qop 8C at_coords_call) in the farthest room; the Spaceship trigger goes to floor 0x11
    (qop F828 go_floor), the Temple trigger sets R255 = 1 (success) and goes back to floor 0;
  - menu: the dead entry "quest15" of QtOffTitleList_<lang>.rel (no file on the disc, flags
    0x80/0x81 never set by 8C22F250 offline_quest_apply_unlock_rules) is replaced in place by
    the new quest, shown always (+0x1D2 = -1);
  - music (optional, --no-music to skip): the words 8C336860 / 8C336874 of quest_bgm_name_table
    (8C336844, indices 7 and 12) point to "duel1.adx" / "duel2.adx" (8C347D48 / 8C347D52),
    the battle tracks of the two zones; no quest of the disc uses indices 7 or 12 (checked here
    by disassembling every QUEST*.BIN);
  - the new files go into the CDI with tools/dc/cdi_iso.py (--add: records at the end of the PSO
    and PSO/QUEST directories, data in the free tail of the track); with --gdi DIR (phase 149,
    docs/254), into a GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py, from the same input CDI).

Usage:
  python3 -I tools/dc/zone144.py build --cdi IN.cdi (--out OUT.cdi | --gdi DIR | both) [--no-music] [--files DIR]
  python3 -I tools/dc/zone144.py check --cdi OUT.cdi|DIR/disc.gdi [--base IN.cdi]
  python3 -I tools/dc/zone144.py disasm FILE.BIN
"""
import argparse
import importlib.util
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.dirname(os.path.dirname(HERE))  # pso-v2-ep2
ROOT = os.path.realpath(os.path.join(EP2, "decomp"))  # pso-v2-decomp (lien decomp/)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cdi_iso = _load("cdi_iso")
gdi_build = _load("gdi_build")


def open_image(path):
    """CDI (tools/dc/cdi_iso.py) or GDI (tools/dc/gdi_build.py, a .gdi file or its directory)."""
    if path.lower().endswith(".gdi") or os.path.isdir(path):
        return gdi_build.GdiIso(path)
    return cdi_iso.CdiIso(path)

NAME = "zone144"
LANGS = "JEGFS"                         # language byte 0..4 of the .bin header, suffix of the files
SLOT = "quest15"                        # dead menu entry that the quest takes over
QUEST_NUMBER = 15
FLOOR_SHIP, FLOOR_TEMPLE = 0x10, 0x11
MAP_SHIP, MAP_TEMPLE = ("MAP_VS01_00", 0), ("MAP_VS02_02", 2)
TITLE = "Spaceship and Temple"
SHORT = "Episode I enemies in the\nSpaceship and the Temple."
LONG = ("Take the warp near the\ntelepipe gate to the\nSpaceship, reach its far\nend, "
        "then cross the\nTemple. (phase 144 demo)")


class Quest:
    """What changes from one generated quest to another (phase 145: tools/dc/enemy145.py builds a
    second quest with the same machinery). The defaults are the phase 144 quest. An entry of
    ship_types / temple_types is an enemy type, or (type, param6) (+0x40 of the set entry)."""

    def __init__(self, name=None, title=None, short=None, long=None, ship_types=None, temple_types=None,
                 designate_ex=None):
        self.name = name or NAME
        self.title = title or TITLE
        self.short = short or SHORT
        self.long = long or LONG
        self.ship_types = ship_types or SHIP_TYPES
        self.temple_types = temple_types or TEMPLE_TYPES
        # phase 148 (docs/253): (floor, zone, variant) designated by qop F80D map_designate_ex after
        # the C4 designations of label 0 (zone of a floor, zone 0x12 with ext/zones148)
        self.designate_ex = list(designate_ex or [])

# ---------------------------------------------------------------------------------------------
# Disc structures
# ---------------------------------------------------------------------------------------------


def rel_root(d):
    """Root offset of a REL file (footer: last 0x20 bytes, +0x10)."""
    return struct.unpack_from("<I", d, len(d) - 0x20 + 0x10)[0]


class Collision:
    """Floor triangles of a c.rel (unrelocated pointers are file offsets)."""

    def __init__(self, d):
        t = struct.unpack_from("<I", d, rel_root(d))[0]
        self.polys = []
        while True:
            m = struct.unpack_from("<I", d, t)[0]
            if m == 0:
                break
            n, pp = struct.unpack_from("<2I", d, m)
            for k in range(n):
                f = struct.unpack_from("<16f", d, pp + k * 0x44)
                fl = struct.unpack_from("<I", d, pp + k * 0x44 + 0x40)[0]
                self.polys.append((f, fl))
            t += 0x18

    def floor_under(self, x, y, z):
        """Highest floor (flag 1, normal.y > 0) at (x, z) not above y (test of 8C011B94)."""
        hit = self.floor_hit(x, y, z)
        return hit and hit[0]

    def floor_hit(self, x, y, z):
        """(height, component) of the highest floor at (x, z) not above y, or None."""
        best = None
        for k, (f, fl) in enumerate(self.polys):
            if not fl & 1 or f[10] < 1e-7:
                continue
            if (f[12] - x) ** 2 + (f[14] - z) ** 2 > f[15] ** 2:
                continue
            a, b = f[2] - z, f[0] - x
            if a * (f[3] - x) - b * (f[5] - z) < 0:
                continue
            if (f[5] - z) * (f[6] - x) - (f[3] - x) * (f[8] - z) < 0:
                continue
            if (f[8] - z) * b - (f[6] - x) * a < 0:
                continue
            yy = f[1] - (f[9] * (x - f[0]) + f[11] * (z - f[2])) / f[10]
            if yy <= y + 0.01 and (best is None or yy > best[0]):
                best = (yy, k)
        return best and (best[0], self.component(best[1]))

    def component(self, k):
        """Walkable piece of a floor triangle: triangles joined by vertices closer than 3 units
        (the rooms of a map are separate meshes whose borders touch)."""
        if not hasattr(self, "_comp"):
            par = list(range(len(self.polys)))

            def find(a):
                while par[a] != a:
                    par[a] = par[par[a]]
                    a = par[a]
                return a
            grid = {}
            for i, (f, fl) in enumerate(self.polys):
                if fl & 1 and f[10] >= 1e-7:
                    for j in range(3):
                        p = f[3 * j:3 * j + 3]
                        grid.setdefault((int(p[0] // 4), int(p[2] // 4)), []).append((p, i))
            for (gx, gz), lst in grid.items():
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for p, i in lst:
                            for q, j in grid.get((gx + dx, gz + dz), ()):
                                if max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])) <= 3:
                                    par[find(j)] = find(i)
            self._comp = [find(i) for i in range(len(self.polys))]
        return self._comp[k]


def rooms(d):
    """{id: (x, y, z, rotY)} of an n.rel (block 0x3C: id, x, y, z, rotX, rotY, rotZ)."""
    r = rel_root(d)
    cnt, p = struct.unpack_from("<h", d, r)[0], struct.unpack_from("<I", d, r + 8)[0]
    out = {}
    for i in range(cnt):
        bid, x, y, z, rx, ry, rz = struct.unpack_from("<I3f3i", d, p + i * 0x3C)
        if bid != 0xFFFFFFFF:
            if rx or rz:
                raise SystemExit(f"salle {bid} : rotation X/Z non prise en charge")
            out[bid] = (x, y, z, ry)
    return out


def to_world(room, x, z):
    """Room-local (x, z) -> world (x, z); rotation Y of the room (set_entry_to_world_coords)."""
    a = room[3] * 2 * math.pi / 65536
    c, s = math.cos(a), math.sin(a)
    return room[0] + c * x + s * z, room[2] - s * x + c * z


def obj_entry(typ, room, x, y, z, ang_y=0, p123=(1.0, 1.0, 1.0), p456=(0, 0, 0)):
    e = bytearray(0x44)
    struct.pack_into("<HHHHHHHH", e, 0, typ, 0, 0, 0, 0, 0, room, 0)
    struct.pack_into("<3f3i3f3I", e, 0x10, x, y, z, 0, ang_y, 0, *p123, *p456)
    return bytes(e)


def ene_entry(typ, floor, room, x, y, z, ang_y=0, param6=0):
    e = bytearray(0x48)
    struct.pack_into("<10H", e, 0, typ, 0, 0, 0, floor, 0, room, 0, 0, 0)
    struct.pack_into("<3f3i", e, 0x14, x, y, z, 0, ang_y, 0)
    struct.pack_into("<h", e, 0x40, param6)
    return bytes(e)


def dat_block(kind, floor, data):
    return struct.pack("<4I", kind, len(data) + 16, floor, len(data)) + data


def parse_dat(d):
    """[(kind, floor, data)] of a quest .dat."""
    out, i = [], 0
    while i + 16 <= len(d):
        kind, total, floor, size = struct.unpack_from("<4I", d, i)
        if kind == 0:
            break
        out.append((kind, floor, d[i + 16:i + 16 + size]))
        i += total
    return out


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------

ENEMY_SPOTS = [(-25, -15, 0x0000), (25, -15, 0x4000), (0, 25, 0x8000)]
EXTRA_SPOTS = [(-12, -8, 0x0000), (12, -8, 0x4000), (0, 12, 0x8000), (0, -15, 0xC000),
               (15, 0, 0x4000), (-15, 0, 0x0000)]
PLAYER_SPOTS = [(10, 15), (-10, 15), (15, 5), (-15, 5)]
SHIP_TYPES = [0x40, 0x63, 0x60, 0xA0, 0x82, 0x63]
TEMPLE_TYPES = [0x60, 0xA0, 0x40, 0x82, 0x63, 0xA0]
MAX_ROOMS = 10


def flat_y(col, room, x, z, comp=None):
    """Floor height at a room-local point, None if not flat floor within 3 units of the room
    (or not in the walkable piece `comp`)."""
    wx, wz = to_world(room, x, z)
    hit = col.floor_hit(wx, room[1] + 30, wz)
    if hit is None or abs(hit[0] - room[1]) > 3 or (comp is not None and hit[1] != comp):
        return None
    return hit[0] - room[1]


def floor_layout(col, rms, spawn, floor, types):
    """Objects, enemies and the trigger of one VS floor. Deterministic. With spawn None, the
    start and the end are the two farthest flat rooms of the largest walkable piece."""
    if spawn is None:
        sizes = {}
        for k, (f, fl) in enumerate(col.polys):
            if fl & 1 and f[10] >= 1e-7:
                sizes[col.component(k)] = sizes.get(col.component(k), 0) + 1
        comp = max(sizes, key=lambda c: (sizes[c], -c))
    else:
        x, z = to_world(rms[spawn], 0, 0)
        comp = col.floor_hit(x, rms[spawn][1] + 30, z)[1]
    spots = {}                                             # room -> enemy spots on flat floor
    for r in sorted(rms):
        if flat_y(col, rms[r], 0, 0, comp) is None:
            continue
        ok = [(x, z, ang) for x, z, ang in ENEMY_SPOTS + EXTRA_SPOTS if flat_y(col, rms[r], x, z, comp) is not None]
        if len(ok) >= 2:
            spots[r] = ok[:3]
    starts = [r for r in spots if all(flat_y(col, rms[r], x, z, comp) is not None for x, z in PLAYER_SPOTS)]
    good = sorted(spots)
    if spawn is None:
        spawn = min(starts, key=lambda a: (-max(math.hypot(rms[a][0] - rms[b][0], rms[a][2] - rms[b][2])
                                                for b in good), a))
    if spawn not in starts:
        raise SystemExit(f"étage {floor:#x} : salle de départ {spawn} sans sol plat")
    sx, sz = rms[spawn][0], rms[spawn][2]
    dist = {r: math.hypot(rms[r][0] - sx, rms[r][2] - sz) for r in good}
    far = max(good, key=lambda r: (dist[r], -r))
    pool = sorted((r for r in good if r not in (spawn, far) and dist[r] >= 150), key=lambda r: (dist[r], r))
    step = max(1, len(pool) / (MAX_ROOMS - 1))
    chosen = [pool[int(i * step)] for i in range(min(MAX_ROOMS - 1, len(pool)))] + [far]
    objs = []
    for kind in (0, 1):                                    # TObjPlayerSet: param1 player, param4 kind
        for n, (x, z) in enumerate(PLAYER_SPOTS):
            objs.append(obj_entry(0x0000, spawn, x, flat_y(col, rms[spawn], x, z), z, 0,
                                  (float(n), 1.0, 1.0), (kind, 0, 0)))
    enemies, k = [], 0
    for r in chosen:
        for j, (x, z, ang) in enumerate(spots[r]):
            typ = 0xA4 if (r == far and j == len(spots[r]) - 1) else types[k % len(types)]
            typ, p6 = typ if isinstance(typ, tuple) else (typ, 0)
            k += 1
            enemies.append(ene_entry(typ, floor, r, x, flat_y(col, rms[r], x, z), z, ang, p6))
    fx, fz = to_world(rms[far], 0, 0)
    trigger = (int(fx), int(rms[far][1] + flat_y(col, rms[far], 0, 0)), int(fz))
    return dict(rooms=chosen, spawn=spawn, far=far, objs=objs, enemies=enemies, trigger=trigger,
                good=len(good), total=len(rms))


def city_layout(o, e, col, rms):
    """Floor 0: city objects minus the lobby warp 0x44, plus the area warp to floor 0x10."""
    objs = [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)]
    keep = [x for x in objs if struct.unpack_from("<H", x)[0] != 0x0044]
    main = [x for x in objs if struct.unpack_from("<H", x)[0] == 0x0043]
    if len(main) != 1 or len(keep) != len(objs) - 1:
        raise SystemExit("map_city00_00o.dat : téléporteur principal 0x43 ou 0x44 inattendu")
    room = struct.unpack_from("<H", main[0], 0xC)[0]
    mx, my, mz = struct.unpack_from("<3f", main[0], 0x10)
    sets = [struct.unpack_from("<3f", x, 0x10) for x in objs
            if struct.unpack_from("<H", x)[0] == 0 and struct.unpack_from("<H", x, 0xC)[0] == room]
    for dx, dz in ((-35, 45), (-35, -45), (0, 50), (0, -50), (-60, 0)):
        x, z = mx + dx, mz + dz
        y = flat_y(col, rms[room], x, z)
        if y is None:
            continue
        if all(math.hypot(x - a, z - c) >= 25 for a, _, c in sets):
            warp = obj_entry(0x0002, room, x, y, z, 0, (1.0, 1.0, 1.0), (FLOOR_SHIP, 0, 0))
            return keep + [warp], (room, x, y, z), len(e) // 0x48
    raise SystemExit("ville : aucune place libre pour le téléporteur de zone")


# ---------------------------------------------------------------------------------------------
# Quest script
# ---------------------------------------------------------------------------------------------

# decoder address (opcode table 8C3235C8, docs/arch/36-quetes.md §5) -> argument format
DECODERS = {
    0x8C16C6F0: "", 0x8C16C704: "B", 0x8C16C730: "BB", 0x8C16C770: "BL", 0x8C16C7C8: "L",
    0x8C16C810: "LL", 0x8C16C878: "LLS", 0x8C16C928: "LB", 0x8C16C97C: "W", 0x8C16C9C8: "BW",
    0x8C16CA24: "BBW", 0x8C16CA90: "BLW", 0x8C16CB0C: "Wn", 0x8C16CB8C: "Bn", 0x8C16CC20: "S",
    0x8C16CC88: "LS", 0x8C16CD18: "BS", 0x8C16CD90: "W", 0x8C16CDDC: "WB",
}
OP_TABLE = 0x8C3235C8
# opcodes used by the quest: name -> (index in the table, expected format, handler)
OPS = {
    "ret": (0x01, "", 0x8C16CE38), "leti": (0x09, "BL", 0x8C16CEB0),
    "map_designate": (0xC4, "B", 0x8C16FB18), "set_floor_handler": (0x95, "LL", 0x8C16F374),
    "create_bgmctrl": (0xED, "", 0x8C170094), "enable_bgmctrl": (0xEB, "L", 0x8C16F2A4),
    "at_coords_call": (0x8C, "B", 0x8C16EA8C), "go_floor": (0x128, "BB", 0x8C170590),
    "ba_set_box_drop_area": (0x16B, "B", 0x8C171264), "set_qt_success": (0xA2, "L", 0x8C16F398),
    "window_msg": (0x5A, "S", 0x8C16D9BC), "bgm": (0x55, "L", 0x8C16D998),
    "winend": (0x5E, "", 0x8C16DC68), "pl_add_meseta": (0xB0, "LL", 0x8C16F3D4),
    "map_designate_ex": (0x10D, "B", 0x8C1701C4),          # phase 148: R0 floor, R1 zone, R2 type, R3/R4 variants
}


def op_formats(rom):
    """index -> (format, handler) read in the image table."""
    out = {}
    for i in range(512):
        dec, han = struct.unpack_from("<2I", rom, OP_TABLE - 0x8C000000 + 8 * i)
        if dec:
            if dec not in DECODERS:
                raise SystemExit(f"opcode {i:#x} : décodeur {dec:08X} inconnu")
            out[i] = (DECODERS[dec], han)
    return out


def check_ops(fmts):
    for name, (i, f, h) in OPS.items():
        if fmts.get(i) != (f, h):
            raise SystemExit(f"{name} : table de l'image {fmts.get(i)} au lieu de {(f, h)}")


class Asm:
    def __init__(self):
        self.code = bytearray()
        self.labels = {}

    def label(self, n):
        self.labels[n] = len(self.code)

    def op(self, name, *args):
        i, fmt, _ = OPS[name]
        self.code += bytes([i]) if i < 0x100 else bytes([0xF8, i - 0x100])
        for f, a in zip(fmt, args):
            if f == "S":
                self.code += a.encode("ascii") + b"\0"
                continue
            self.code += struct.pack({"B": "<B", "W": "<H", "L": "<I"}[f],
                                     a & {"B": 0xFF, "W": 0xFFFF, "L": 0xFFFFFFFF}[f])
        if len(args) != len(fmt):
            raise SystemExit(f"{name} : {len(args)} arguments pour {fmt}")

    def regs(self, r, *vals):
        for k, v in enumerate(vals):
            self.op("leti", r + k, v)


def script(ship_trigger, temple_trigger, music, designate_ex=()):
    a = Asm()
    a.label(0)                                             # quest start (TQuestData_ctor2)
    a.regs(0, 0, 0, 0, 0)                                  # floor 0: city, objects of the .dat
    a.op("map_designate", 0)
    a.regs(0, FLOOR_SHIP, 0, MAP_SHIP[1], 0)
    a.op("map_designate", 0)
    a.regs(0, FLOOR_TEMPLE, 0, MAP_TEMPLE[1], 0)
    a.op("map_designate", 0)
    for floor, zone, var in designate_ex:                  # phase 148: quest_map_designate_ex, type 0
        a.regs(0, floor, zone, 0, var, 0)
        a.op("map_designate_ex", 0)
    a.op("set_floor_handler", FLOOR_SHIP, 10)
    a.op("set_floor_handler", FLOOR_TEMPLE, 11)
    a.op("set_qt_success", 30)
    a.op("ret")
    for lab, bgm, drop, trig, nxt in ((10, 7, 8, ship_trigger, 20), (11, 12, 10, temple_trigger, 21)):
        a.label(lab)                                       # floor handler
        if music:
            a.op("create_bgmctrl")
            a.op("enable_bgmctrl", bgm)
        a.regs(10, drop)
        a.op("ba_set_box_drop_area", 10)
        a.regs(20, trig[0], trig[1], trig[2], 40, nxt)
        a.op("at_coords_call", 20)
        a.op("ret")
    a.label(20)                                            # Spaceship -> Temple
    a.regs(30, 0, FLOOR_TEMPLE)
    a.op("go_floor", 30, 31)
    a.op("ret")
    a.label(21)                                            # Temple -> Pioneer 2, success
    a.regs(255, 1)
    a.regs(30, 0, 0)
    a.op("go_floor", 30, 31)
    a.op("ret")
    a.label(30)                                            # guild counter, R255 = 1
    a.op("window_msg", "You've been awarded 1000 Meseta.")
    a.op("bgm", 1)
    a.op("winend")
    a.op("pl_add_meseta", 0, 1000)
    a.op("ret")
    n = max(a.labels) + 1
    table = b"".join(struct.pack("<I", a.labels.get(i, 0xFFFFFFFF)) for i in range(n))
    return bytes(a.code), table


def text(s, n):
    b = s.encode("ascii")
    if len(b) >= n:
        raise SystemExit(f"texte trop long ({len(b)} >= {n}) : {s!r}")
    return b + bytes(n - len(b))


def quest_bin(code, table, lang, q=None):
    q = q or Quest()
    head = 0x1D4
    code = code + bytes(-len(code) % 4)
    h = struct.pack("<4I", head, head + len(code), head + len(code) + len(table), 0xFFFFFFFF)
    h += bytes([lang, 0]) + struct.pack("<H", QUEST_NUMBER)
    h += text(q.title, 0x20) + text(q.short, 0x80) + text(q.long, 0x120)
    assert len(h) == head
    return h + code + table


def disasm(d, fmts):
    """[(label list, offset, opcode, name, args)] of a quest .bin (linear sweep from 0)."""
    head, tab, size = struct.unpack_from("<3I", d, 0)
    code, table = d[head:tab], d[tab:size]
    labels = {}
    for i in range(len(table) // 4):
        o = struct.unpack_from("<I", table, 4 * i)[0]
        if o != 0xFFFFFFFF:
            labels.setdefault(o, []).append(i)
    out, pc = [], 0
    while pc < len(code):
        start = pc
        op = code[pc]
        pc += 1
        if op == 0xF8:
            op = 0x100 + code[pc]
            pc += 1
        if op not in fmts:
            out.append((labels.get(start, []), start, op, None, []))
            break
        fmt, han = fmts[op]
        args = []
        i = 0
        while i < len(fmt):
            f = fmt[i]
            if f == "B":
                args.append(code[pc]); pc += 1
            elif f == "W":
                args.append(struct.unpack_from("<H", code, pc)[0]); pc += 2
            elif f == "L":
                args.append(struct.unpack_from("<I", code, pc)[0]); pc += 4
            elif f == "S":
                e = code.index(0, pc)
                args.append(code[pc:e]); pc = e + 1
            elif f == "n":
                n = code[pc]; pc += 1
                w = 1 if fmt[i - 1] == "W" else 2
                args.append([code[pc + w * k] if w == 1 else struct.unpack_from("<H", code, pc + 2 * k)[0]
                             for k in range(n)])
                pc += w * n
            i += 1
        out.append((labels.get(start, []), start, op, han, args))
    return out


# ---------------------------------------------------------------------------------------------
# Menu, music
# ---------------------------------------------------------------------------------------------

def patch_menu(rel, q=None):
    q = q or Quest()
    root = rel_root(rel)
    ptr, count = struct.unpack_from("<2I", rel, root)
    b = bytearray(rel)
    hits = [i for i in range(count) if rel[ptr + i * 0x1D8 + 0x1C0:ptr + i * 0x1D8 + 0x1D0].split(b"\0")[0] == SLOT.encode()]
    if len(hits) != 1:
        raise SystemExit(f"QtOffTitleList : entrée {SLOT} introuvable")
    e = ptr + hits[0] * 0x1D8
    b[e:e + 0x1C0] = text(q.title, 0x20) + text(q.short, 0x80) + text(q.long, 0x120)
    b[e + 0x1C0:e + 0x1D0] = text(q.name, 0x10)
    struct.pack_into("<hhI", b, e + 0x1D0, -1, -1, 0)
    return bytes(b), hits[0]


MUSIC = [(0x8C336860, 0x8C347D48, b"duel1.adx"), (0x8C336874, 0x8C347D52, b"duel2.adx")]
XOR_KEY = 0x0010241C
LOAD = 0x8C010000


def patch_music(jpn, rom):
    words = list(struct.unpack("<%dI" % (len(jpn) // 4), jpn[:len(jpn) // 4 * 4]))
    for addr, target, name in MUSIC:
        k = (addr - LOAD) // 4
        old = words[k] ^ XOR_KEY
        want = struct.unpack_from("<I", rom, addr - 0x8C000000)[0]
        s = target - LOAD
        dec = b"".join(struct.pack("<I", words[(s & ~3) // 4 + j] ^ XOR_KEY) for j in range(4))
        if old != want or dec[s & 3:(s & 3) + len(name) + 1] != name + b"\0":
            raise SystemExit(f"musique : {addr:08X} = {old:08X} (image {want:08X}) ou chaîne {name} absente")
        words[k] = target ^ XOR_KEY
    return struct.pack("<%dI" % len(words), *words) + jpn[len(words) * 4:]


# ---------------------------------------------------------------------------------------------
# Build / check
# ---------------------------------------------------------------------------------------------

def generate(iso, rom, music, q=None):
    q = q or Quest()
    rd = iso.read_file
    fmts = op_formats(rom)
    check_ops(fmts)
    floors = {}
    for floor, (mp, _), types, spawn in ((FLOOR_SHIP, MAP_SHIP, q.ship_types, 10),
                                         (FLOOR_TEMPLE, MAP_TEMPLE, q.temple_types, None)):
        col = Collision(rd(f"PSO/SCENE/{mp}C.REL"))
        rms = rooms(rd(f"PSO/SCENE/{mp}N.REL"))
        floors[floor] = floor_layout(col, rms, spawn, floor, types)
    ccol = Collision(rd("PSO/SCENE/MAP_CITY00_00C.REL"))
    crms = rooms(rd("PSO/SCENE/MAP_CITY00_00N.REL"))
    cobj, warp, nnpc = city_layout(rd("PSO/SET/MAP_CITY00_00O.DAT"), rd("PSO/SET/MAP_CITY00_00E.DAT"), ccol, crms)
    dat = dat_block(1, 0, b"".join(cobj)) + dat_block(2, 0, rd("PSO/SET/MAP_CITY00_00E.DAT"))
    for floor in (FLOOR_SHIP, FLOOR_TEMPLE):
        dat += dat_block(1, floor, b"".join(floors[floor]["objs"]))
        dat += dat_block(2, floor, b"".join(floors[floor]["enemies"]))
    dat += bytes(16)
    code, table = script(floors[FLOOR_SHIP]["trigger"], floors[FLOOR_TEMPLE]["trigger"], music, q.designate_ex)
    add = {f"/PSO/{q.name.upper()}_J.DAT": dat}
    for i, l in enumerate(LANGS):
        add[f"/PSO/QUEST/{q.name.upper()}_{l}.BIN"] = quest_bin(code, table, i, q)
    rep, slots = {}, {}
    for l in LANGS:
        rep[f"PSO/QTOFFTITLELIST_{l}.REL"], slots[l] = patch_menu(rd(f"PSO/QTOFFTITLELIST_{l}.REL"), q)
    if music:
        # no quest of the disc may use the two indices taken over
        for p in sorted(iso.files):
            if p.startswith("/PSO/QUEST/") and p.endswith(".BIN"):
                for _, _, op, _, args in disasm(rd(p), fmts):
                    if op == 0xEB and args[0] in (7, 12):
                        raise SystemExit(f"{p} utilise enable_bgmctrl {args[0]}")
        rep["DP_ADDRESS.JPN"] = patch_music(rd("DP_ADDRESS.JPN"), rom)
    info = dict(floors=floors, warp=warp, npcs=nnpc, city_objs=len(cobj), slots=slots)
    return add, rep, info


def report(info, add):
    w = info["warp"]
    print(f"étage 0 : {info['city_objs']} objets (ville sans 0x44, + téléporteur de zone salle {w[0]} "
          f"({w[1]:.1f}, {w[2]:.1f}, {w[3]:.1f}) -> étage 0x10), {info['npcs']} PNJ")
    for f, L in info["floors"].items():
        types = {}
        for e in L["enemies"]:
            t = struct.unpack_from("<H", e)[0]
            types[t] = types.get(t, 0) + 1
        print(f"étage {f:#x} : salles à sol plat {L['good']}/{L['total']}, départ salle {L['spawn']}, "
              f"fin salle {L['far']} (déclencheur {L['trigger']}), salles {L['rooms']}, "
              f"{len(L['objs'])} objets, {len(L['enemies'])} ennemis "
              + ", ".join(f"{t:#x}×{n}" for t, n in sorted(types.items())))
    print("menu : entrée", SLOT, "remplacée (rang par langue :",
          ", ".join(f"{l} {i}" for l, i in info["slots"].items()) + ")")
    for k, v in add.items():
        print(f"  {k} : {len(v)} octets")


def check(path, rom, base=None, q=None):
    """Read the quest back from a built CDI: script, placements, menu, music."""
    q = q or Quest()
    NAME = q.name
    iso = open_image(path)
    fmts = op_formats(rom)
    ok = True
    binj = iso.read_file(f"PSO/QUEST/{NAME.upper()}_E.BIN")
    for l in LANGS:
        b = iso.read_file(f"PSO/QUEST/{NAME.upper()}_{l}.BIN")
        ok &= b[:0x10] + b[0x11:] == binj[:0x10] + binj[0x11:] and b[0x10] == LANGS.index(l)
    prog = disasm(binj, fmts)
    names = {v[0]: k for k, v in OPS.items()}
    print(f"{NAME.upper()}_*.BIN : {len(binj)} octets, {len(prog)} instructions, titre "
          f"{binj[0x14:0x34].split(bytes(1))[0].decode()!r}")
    for labs, off, op, han, args in prog:
        print(f"  {'L' + ','.join(map(str, labs)) if labs else '':>5} {off:04X} "
              f"{(names.get(op) or (f'{op:#x}' if han is None else f'op {op:#x}')):22} {args}")
    # phase 148: quest_bin pads the code to 4 bytes with zeros (opcode 0, nop) after the last ret
    head, tab = struct.unpack_from("<2I", binj, 0)
    if prog[-1][2] == 0 and prog[-1][1] >= tab - head - 3 and not any(binj[head + prog[-1][1]:tab]):
        prog = prog[:-1]
    ok &= prog[-1][3] is not None and all(op in names for _, _, op, _, _ in prog)
    dat = iso.read_file(f"PSO/{NAME.upper()}_J.DAT")
    blocks = parse_dat(dat)
    print(f"{NAME.upper()}_J.DAT : {len(dat)} octets, blocs " +
          ", ".join(f"(type {k}, étage {f:#x}, {len(d) // (0x44 if k == 1 else 0x48)})" for k, f, d in blocks))
    for floor, (mp, _) in ((FLOOR_SHIP, MAP_SHIP), (FLOOR_TEMPLE, MAP_TEMPLE)):
        col = Collision(iso.read_file(f"PSO/SCENE/{mp}C.REL"))
        rms = rooms(iso.read_file(f"PSO/SCENE/{mp}N.REL"))
        for k, f, d in blocks:
            if f != floor:
                continue
            sz, po = (0x44, 0x10) if k == 1 else (0x48, 0x14)
            bad = 0
            for i in range(0, len(d), sz):
                room = struct.unpack_from("<H", d, i + 0xC)[0]
                x, y, z = struct.unpack_from("<3f", d, i + po)
                wx, wz = to_world(rms[room], x, z)
                fy = Collision.floor_under(col, wx, rms[room][1] + y + 5, wz)
                bad += fy is None or abs(fy - (rms[room][1] + y)) > 0.5
            print(f"  étage {floor:#x} type {k} : {len(d) // sz} entrées, hors sol {bad}")
            ok &= bad == 0
    for l in LANGS:
        rel = iso.read_file(f"PSO/QTOFFTITLELIST_{l}.REL")
        root = rel_root(rel)
        ptr, count = struct.unpack_from("<2I", rel, root)
        hit = [i for i in range(count) if rel[ptr + i * 0x1D8 + 0x1C0:ptr + i * 0x1D8 + 0x1D0].split(b"\0")[0] == NAME.encode()]
        flags = struct.unpack_from("<hh", rel, ptr + hit[0] * 0x1D8 + 0x1D0) if len(hit) == 1 else None
        print(f"QTOFFTITLELIST_{l}.REL : {count} entrées, {NAME} au rang {hit}, drapeaux {flags}")
        ok &= flags == (-1, -1)
    jpn = iso.read_file("DP_ADDRESS.JPN")
    for addr, target, name in MUSIC:
        v = struct.unpack_from("<I", jpn, addr - LOAD)[0] ^ XOR_KEY
        print(f"musique {addr:08X} = {v:08X} ({'duel' if v == target else 'origine'})")
    if base:
        b = cdi_iso.CdiIso(base)
        inside = [p for p in b.files if b.base <= b.files[p]["lba"] < b.end]
        same = [p for p in inside if p in iso.files and b.read_file(p) == iso.read_file(p)]
        diff = sorted(set(inside) - set(same))
        new = sorted(set(iso.files) - set(b.files))
        print(f"comparaison avec {os.path.basename(base)} : {len(same)} fichiers identiques "
              f"({len(b.files) - len(inside)} hors de la piste ignorés), "
              f"modifiés {diff}, ajoutés {new}")
    print("contrôle :", "OK" if ok else "ÉCHEC")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--cdi", required=True)
    b.add_argument("--out")
    b.add_argument("--gdi", metavar="DIR", help="phase 149: GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py)")
    b.add_argument("--no-music", action="store_true")
    b.add_argument("--files", help="write the generated files into this directory too")
    c = sub.add_parser("check")
    c.add_argument("--cdi", required=True)
    c.add_argument("--base")
    d = sub.add_parser("disasm")
    d.add_argument("file")
    ap.add_argument("--rom", default=os.path.join(ROOT, "build", "baserom.bin"))
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    if a.cmd == "disasm":
        fmts = op_formats(rom)
        for labs, off, op, han, args in disasm(open(a.file, "rb").read(), fmts):
            print(f"{'L' + ','.join(map(str, labs)) if labs else '':>8} {off:05X} {op:#05x} {han or 0:08X} {args}")
        return 0
    if a.cmd == "check":
        return 0 if check(os.path.expanduser(a.cdi), rom, a.base and os.path.expanduser(a.base)) else 1
    if not (a.out or a.gdi):
        ap.error("build : --out ou --gdi est nécessaire")
    src = os.path.expanduser(a.cdi)
    out = os.path.abspath(os.path.expanduser(a.out or a.gdi))
    if out.startswith(EP2 + os.sep) or out.startswith(ROOT + os.sep):
        raise SystemExit("l'image produite contient le jeu : la garder hors du dépôt")
    iso = cdi_iso.CdiIso(src)
    add, rep, info = generate(iso, rom, not a.no_music)
    report(info, add)
    if a.files:
        os.makedirs(a.files, exist_ok=True)
        for k, v in list(add.items()) + list(rep.items()):
            open(os.path.join(a.files, os.path.basename(k)), "wb").write(v)
    if a.gdi:
        res = gdi_build.build(cdi_iso.CdiIso(src), a.gdi, rep, add)
        ok = gdi_build.check(res["gdi"], None, res["expected"])
        ok &= check(res["gdi"], rom)
        if not a.out or not ok:
            return 0 if ok else 1
    summary, written, moved = cdi_iso.write(iso, out, rep, add)
    print("\n".join(summary))
    ok = cdi_iso.verify(out, dict(rep, **moved, **add), written)
    print(f"{out} : sha1 {cdi_iso.sha1(out)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
