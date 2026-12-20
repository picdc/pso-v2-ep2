#!/usr/bin/env python3
"""Phase 164 (docs/dc/267-montagne-parcours.md) : les quatre parcours de la Montagne du jeu GC hors ligne.

  python3 -I tools/dc/zone164.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone164.py selftest --work DIR

Reprend tools/dc/zone163.py. Deux cartes (map_jungle04_00 et _01) et deux jeux de placements chacune. La quête pose
chaque parcours à un étage ; les quatre étages visent la zone 0x12 (map_designate_ex, phase 148). En ville, un guide
près du téléporteur propose le parcours ou le tire au sort ; le téléporteur mène au parcours 1.
"""
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone163 = _load("zone163")
zone161, zone154, enemy154b, zone152 = zone163.zone161, zone163.zone154, zone163.enemy154b, zone163.zone152
zone144 = zone152.zone144

# parcours : (étage, variante de carte, carte, jeu de placements hors ligne du GC)
ROUTES = [(0x11, 0, "map_jungle04_00", "map_jungle04_00_00_off"), (0x10, 0, "map_jungle04_00", "map_jungle04_00_01_off"),
          (0x0A, 1, "map_jungle04_01", "map_jungle04_01_00_off"), (0x09, 1, "map_jungle04_01", "map_jungle04_01_01_off")]
OBJECTS = {0x0017: 0x8C0341EC,       # TObjRaderCol_create : absente de la table du Temple
           0x0022: None, 0x0023: None, 0x0025: None}     # TOKeyCol, TOAttackableCol, TOSwitchTimer : déjà dans la table
GUIDE = (0x1E, 101, 110)             # garde de la ville : type, numéro de dialogue, étiquette du script
GUIDE_AT = ((-40, -8), (-45, -15), (-60, -15), (-45, -30))       # places essayées, autour du téléporteur
OPS = {"message": (0x50, "LS", 0x8C16D6E8), "list": (0x51, "BS", 0x8C16D7F4), "mesend": (0x5C, "", 0x8C16DB88),
       "switch_jmp": (0x40, "Bn", 0x8C16D658), "get_random": (0x19A, "BB", 0x8C1720A4)}
R_PICK, R_RAND, R_GO = 40, 42, 44    # registres du guide
HANDLERS = {}                        # étage -> fonction(asm, sortie) qui écrit le script d'arrivée à la place du commun


def exit_first(o, exits):
    """Le téléporteur GC de fin (0x0201, param6 = 0) en premier ; l'autre est celui du départ."""
    boss = [e for i in range(0, len(o) - 0x43, 0x44) if struct.unpack_from("<H", o, i)[0] == 0x0019
            for e in exits if e[1] == struct.unpack_from("<3f", o, i + 0x10)]
    if boss:                                             # Centre de contrôle : la fin est le téléporteur du boss
        return boss[:1]
    last = [struct.unpack_from("<3f", o, i + 0x10) for i in range(0, len(o) - 0x43, 0x44)
            if struct.unpack_from("<H", o, i)[0] == 0x0201 and struct.unpack_from("<I", o, i + 0x3C)[0] == 0]
    if len(last) != 1:
        raise SystemExit(f"{len(last)} téléporteurs de fin")
    return sorted(exits, key=lambda e: e[1] != last[0])


def to_floor(enes, floor):
    out = []
    for x in enes:
        b = bytearray(x)
        struct.pack_into("<H", b, 8, floor)
        out.append(bytes(b))
    return out


def guide_entry(col, rms, warp, objs):
    """Entrée de PNJ près du téléporteur, sur un sol plat, à 20 unités au moins des points d'arrivée."""
    room, wx, _wy, wz = warp
    sets = [struct.unpack_from("<3f", x, 0x10) for x in objs
            if struct.unpack_from("<H", x)[0] == 0 and struct.unpack_from("<H", x, 0xC)[0] == room]
    for dx, dz in GUIDE_AT:
        x, z = wx + dx, wz + dz
        y = zone144.flat_y(col, rms[room], x, z)
        if y is not None and all((x - a) ** 2 + (z - c) ** 2 >= 400 for a, _b, c in sets):
            b = bytearray(zone144.ene_entry(GUIDE[0], 0, room, x, y, z, 0x7000))
            struct.pack_into("<5f", b, 0x2C, 0, 0, 0, GUIDE[1], GUIDE[2])
            return bytes(b)
    raise SystemExit("ville : aucune place libre pour le guide")


def jump(a, reg, labels):
    """switch_jmp (0x40) : registre, nombre, étiquettes ; hors de la liste, le script continue."""
    a.code += struct.pack(f"<3B{len(labels)}H", 0x40, reg, len(labels), *labels)


def guide(a):
    """Script du garde : message, menu, départ."""
    n = len(ROUTES)                                      # guide : n parcours, au hasard, rester
    go = [40 + k for k in range(n)]
    a.label(GUIDE[2])
    a.op("message", GUIDE[1], "The Mountain has four\nroutes. Which one?")
    a.op("list", R_PICK, "\n".join([f"Route {k + 1}" for k in range(n)] + ["Any route", "Stay here"]))
    jump(a, R_PICK, go + [39])
    a.op("mesend")
    a.op("ret")
    a.label(39)
    a.regs(R_RAND, 0, n)
    a.op("get_random", R_RAND, R_PICK)
    jump(a, R_PICK, go)
    a.op("mesend")
    a.op("ret")
    for k, r in enumerate(ROUTES):
        a.label(go[k])
        a.op("mesend")
        a.regs(R_GO, 0, r[0])
        a.op("go_floor", R_GO, R_GO + 1)
        a.op("ret")


def script(triggers):
    for n, v in OPS.items():
        zone144.OPS.setdefault(n, v)
    a = zone144.Asm()
    a.label(0)
    a.regs(0, 0, 0, 0, 0)
    a.op("map_designate", 0)
    for floor, var, _m, _s in ROUTES:
        a.regs(0, floor, 0, var, 0)
        a.op("map_designate", 0)
    for floor, zone, var in [(0, 0, 0)] + [(f, zone152.ZONE, v) for f, v, _m, _s in ROUTES]:
        a.regs(0, floor, zone, 0, var, 0)
        a.op("map_designate_ex", 0)
    for k, r in enumerate(ROUTES):
        a.op("set_floor_handler", r[0], 11 + k)
    a.op("set_qt_success", 30)
    a.op("ret")
    for k, t in enumerate(triggers):
        a.label(11 + k)
        if ROUTES[k][0] in HANDLERS:
            HANDLERS[ROUTES[k][0]](a, t)
            continue
        a.op("create_bgmctrl")
        a.op("enable_bgmctrl", zone152.MUSIC)
        a.regs(10, zone152.DROP_AREA)
        a.op("ba_set_box_drop_area", 10)
        a.regs(20, *t, 40, 21)
        a.op("at_coords_call", 20)
        a.op("ret")
    a.label(21)                                          # sortie atteinte : réussite, retour en ville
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
    guide(a)
    m = max(a.labels) + 1
    return bytes(a.code), b"".join(struct.pack("<I", a.labels.get(i, 0xFFFFFFFF)) for i in range(m))


def route(S, mapdir, k, say):
    """Un parcours : (objets, ennemis, événements, sortie), prêts pour son étage."""
    floor, _var, mp, name = ROUTES[k]
    o, e, evt = S[name + "o.dat"], S[name + "e.dat"], S[name + ".evt"]
    objs, _, _cnt, _, exits = zone152.convert_sets(o, b"")
    busy = zone163.used_switches(objs, evt) & set(range(zone163.KEY_SWITCH, zone163.KEY_SWITCH + 3))
    if busy and any(struct.unpack_from("<H", x)[0] == 0x0205 for x in objs):
        raise SystemExit(f"{name} : interrupteurs {sorted(busy)} déjà pris")
    enes, cnt, _shape = zone154.convert_enemies(e)
    enes = to_floor(enes, floor)
    objs, trigger, snapped, high, nofloor = enemy154b.settle(zone144, mapdir, mp.upper(), objs, enes,
                                                             exit_first(o, exits))
    say(f"parcours {k + 1} (étage {floor:#x}, {name}) : {len(o) // 0x44} objets GC -> {len(objs)}, {len(enes)} ennemis ("
        + ", ".join(f"{zone154.VARIANTS.get(t, t)} {v}" for t, v in sorted(cnt.items()))
        + f"), {len(zone152.evt_check(evt))} événements, sortie {trigger} ; posés au sol {len(snapped)}, en l'air "
        f"{len(high)}, sans sol retirés {[n[:2] for n in nofloor]}")
    return objs, enes, evt, trigger


def quest_files(S, iso, rom, mapdir, say):
    rd = iso.read_file
    zone144.OPS.update(OPS)
    zone144.check_ops(zone144.op_formats(rom))
    col = zone144.Collision(rd("PSO/SCENE/MAP_CITY00_00C.REL"))
    rms = zone144.rooms(rd("PSO/SCENE/MAP_CITY00_00N.REL"))
    npcs = rd("PSO/SET/MAP_CITY00_00E.DAT")
    cobj, warp, _n = zone152.city_layout(rd("PSO/SET/MAP_CITY00_00O.DAT"), npcs, col, rms)
    guide = guide_entry(col, rms, warp, cobj)
    say(f"guide : salle {warp[0]}, {tuple(round(v) for v in struct.unpack_from('<3f', guide, 0x14))}")
    dat = zone144.dat_block(1, 0, b"".join(cobj)) + zone144.dat_block(2, 0, npcs + guide)
    triggers = []
    for k, r in enumerate(ROUTES):
        objs, enes, evt, trigger = route(S, mapdir, k, say)
        triggers.append(trigger)
        for kind, data in ((1, b"".join(objs)), (2, b"".join(enes)), (3, evt)):
            dat += zone144.dat_block(kind, r[0], data)
    dat += bytes(16)
    code, table = script(triggers)
    add, rep, slots = enemy154b.write_quest(zone152, iso, rom, dat, code, table, zone154.QUEST)
    say(f"quête {zone154.QUEST.name} : {len(dat)} octets de placements, menu {slots}")
    return add, rep


def check_quest(iso, rom, S, say):
    ok = True
    for floor, _v, mp, name in ROUTES:
        want = {}
        for i in range(0, len(S[name + "e.dat"]) - 0x47, 0x48):
            t = struct.unpack_from("<H", S[name + "e.dat"], i)[0]
            want[t] = want.get(t, 0) + 1
        ok &= zone154.check_quest(iso, rom, S[name + "e.dat"], say, floor, mp.upper(), want)
    return ok


def configure(work, gc=None):
    zone163.configure(work, gc)
    zone154.EXTRA_MAPS = ["map_jungle04_01"]
    zone154.OBJ_CREATE = zone163.CREATE + [(t, f) for t, f in OBJECTS.items() if f]
    zone152.OBJECTS.update({t: (t, "keep") for t in OBJECTS})
    zone154.QUEST_FILES, zone154.QUEST_CHECK = quest_files, check_quest
    zone154.QUEST.short = "Episode II on the DC:\nthe GC Mountain and\nits four routes."
    zone154.QUEST.long = ("Talk to the guard near\nthe telepipe gate to pick\na route. The warp leads\n"
                          "to route 1 (phase 164).")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone164-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
