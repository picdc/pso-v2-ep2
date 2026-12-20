#!/usr/bin/env python3
"""Phase 168 (docs/dc/281-arene-gryphon.md) : le Gal Gryphon dans son arène, ajouté à la deuxième quête de la phase 167.

  python3 -I tools/dc/zone168.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone168.py selftest --work DIR

Reprend tools/dc/zone167.py. L'arène (carte GC map_boss05) est la variante 6 de la zone 0x12, à l'étage 6 de la quête
« Ep.II eastern jungle ». Elle a ses sons (SE_BOSS01.MLT et ceux du boss), sa musique et ses deux caméras de démo.
"""
import importlib.util
import json
import math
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


zone167 = _load("zone167")
zone166, zone164, zone161, zone154, zone152 = (zone167.zone166, zone167.zone164, zone167.zone161, zone167.zone154,
                                               zone167.zone152)
zone144, zone163 = zone167.zone144, zone167.zone163
enemy168 = _load("enemy168")

EXT = EP2 / "ext" / "zone168"
MAP, SET, FLOOR, VARIANT, LIGHT = "map_boss05", "map_boss05jm", 0x06, 6, 0x1E
BOSS = [(FLOOR, VARIANT, MAP, SET)]
GRYPHON = 0xC0
CAMS = {"ZONE168_OPCAM.BML": ("Bo05OpCam.rel", "bo05opcam.njm", 500),
        "ZONE168_ENCAM.BML": ("Bo05EnCam.rel", "bo05encam.njm", 150)}
SE_BASE, SE_OUT, ADX = "PSO/SE_BOSS01.MLT", "/PSO/SE_BOSS05.MLT", "gryphon.adx"
WARP = (0.0, 60.0)                       # téléporteur de sortie (x, z) : près du centre, il apparaît à la mort du boss
EXIT_GROUP = 1                           # groupe d'objets que crée le seul événement de map_boss05jm.evt
OPS = {"sync": (0x02, "", 0x8C16CE74), "thread": (0x04, "W", 0x8C16CE80), "if_zone_clear": (0x88, "BB", 0x8C16E98C),
       "jmpi_ne": (0x2F, "BLW", 0x8C16D32C)}
R_CLEAR, WAIT = 46, 100                  # registres et étiquette du script d'arrivée


def handler(a, trigger):
    """Arrivée dans l'arène : musique laissée à la zone ; la sortie ne compte qu'après la mort du boss."""
    a.op("thread", WAIT)
    a.op("ret")
    a.label(WAIT)
    a.regs(R_CLEAR, FLOOR, 1)
    a.op("sync")
    a.op("if_zone_clear", R_CLEAR + 2, R_CLEAR)
    a.op("jmpi_ne", R_CLEAR + 2, 1, WAIT)
    a.regs(20, *trigger, 20, 21)
    a.op("at_coords_call", 20)
    a.op("ret")


def ground(mapdir, x, z):
    col = zone144.Collision((mapdir / f"{MAP.upper()}C.REL").read_bytes())
    return col.floor_under(x, 50.0, z)


def route(S, mapdir, k, say):
    """Placements de l'arène : départs et déclencheur du GC, le boss, et un téléporteur de sortie dans le groupe 1."""
    if zone164.ROUTES[k] != BOSS[0]:
        return BASE_ROUTE(S, mapdir, k, say)
    objs, _, _cnt, _, exits = zone152.convert_sets(S[SET + "o.dat"], b"")
    enes, _cnt, _shape = zone154.convert_enemies(S[SET + "e.dat"])
    enes, evt = zone164.to_floor(enes, FLOOR), S[SET + ".evt"]
    ev = zone152.evt_check(evt)
    if exits or len(enes) != 1 or [e[4][0] for e in ev] != [(8, struct.pack("<2H", 1, EXIT_GROUP))]:
        raise SystemExit(f"{SET} : placements inattendus ({len(enes)} ennemis, événements {ev})")
    y = ground(mapdir, *WARP)
    if y is None:
        raise SystemExit(f"{MAP} : pas de sol au téléporteur de sortie")
    x = bytearray(0x44)
    struct.pack_into("<H", x, 0, 0x0002)                 # TObjAreaWarpForest, vers l'étage 0
    struct.pack_into("<2H", x, 0xA, EXIT_GROUP, 1)
    struct.pack_into("<3f", x, 0x10, WARP[0], y, WARP[1])
    struct.pack_into("<3f", x, 0x28, 1.0, 1.0, 1.0)
    trigger = (round(WARP[0]), round(y), round(WARP[1]))
    say(f"arène (étage {FLOOR:#x}, {SET}) : {len(objs)} objets GC, Gal Gryphon, sortie {trigger} à sa mort")
    return objs + [bytes(x)], enes, evt, trigger


def camera_njm(rel, frames):
    """Caméra de démo GC (.rel : racine -> table -> NJS_MOTION 0x1C1) -> fichier .njm NCAM du DC."""
    from convert import njm                              # noqa: E402
    root = struct.unpack_from(">I", rel, len(rel) - 16)[0]
    table, n = struct.unpack_from(">IH", rel, root)
    head = struct.unpack_from(">I", rel, table)[0]
    md, nf, mtype, inp = struct.unpack_from(">IIHH", rel, head)
    if (n, nf, mtype, inp) != (1, frames, 0x1C1, 4):
        raise SystemExit(f"caméra GC inattendue : {n} motions, {nf} images, type {mtype:#x}/{inp}")
    ptr, cnt = struct.unpack_from(">4I", rel, md), struct.unpack_from(">4I", rel, md + 16)
    node = {}
    for bit, p, c in zip((0x1, 0x40, 0x80, 0x100), ptr, cnt):
        fmt = ">I3f" if bit < 0x80 else ">Ii"
        keys = [struct.unpack_from(fmt, rel, p + i * struct.calcsize(fmt)) for i in range(c)]
        if [k[0] for k in keys] != sorted({k[0] for k in keys}) or keys[-1][0] >= frames or \
                (bit < 0x80 and not all(math.isfinite(v) and abs(v) < 1e5 for k in keys for v in k[1:])):
            raise SystemExit(f"caméra GC : clés inattendues (élément {bit:#x})")
        node[bit] = keys
    blob, ptrs = njm.build_dc(njm.Motion(nf, mtype, inp, [node]))
    pof = njm.pof0_encode(ptrs)
    return b"NCAM" + struct.pack("<I", len(blob)) + blob + b"POF0" + struct.pack("<I", len(pof)) + pof, node


def cameras(gc, iso, say):
    """{chemin: BML d'une seule motion}, au modèle d'un BML de caméra du disque DC."""
    from convert import bml, prs                         # noqa: E402
    out = {}
    for dc, (src, name, frames) in CAMS.items():
        data, node = camera_njm((gc / src).read_bytes(), frames)
        arc = bml.read(iso.read_file("PSO/BOSSOP_CAM_INT1.BML"), False)
        arc.entries = arc.entries[:1]
        e = arc.entries[0]
        e.name, e.data, e.dsize = name, prs.compress(data), len(data)
        out["/PSO/" + dc] = bml.write(arc, False)
        back = bml.read(out["/PSO/" + dc], False).entries
        if [x.name for x in back] != [name] or back[0].payload() != data:
            raise SystemExit(f"{dc} : relecture différente")
        say(f"caméra : {src} -> /PSO/{dc}, {frames} images, clés {[len(v) for v in node.values()]}")
    return out


def sounds(gc, iso, say):
    from convert import mlt                              # noqa: E402
    m = mlt.parse(iso.read_file(SE_BASE))
    enemy168.add_sounds(m, gc, say)
    out = mlt.build(m)
    end = mlt.aica_end(mlt.parse(out))
    say(f"sons : {SE_OUT} = SE_BOSS01.MLT + ceux du Gal Gryphon ; fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
    if end > zone154.AICA_LIMIT:
        raise SystemExit("sons de l'arène : trop de RAM son")
    return out


def models(base):
    def run(gc, iso, work, say):
        if not enemy168.selftest(work, say):
            raise SystemExit("essai du Gal Gryphon en échec")
        out = base(gc, iso, work, say)
        more = enemy168.convert_models(gc, work, say)
        (work / "gc_data168.cpp").write_text(enemy168.gc_data_source(
            *((gc / f).read_bytes() for f in (enemy168.BP_FILE, enemy168.PARTICLES, enemy168.DOL)), say), encoding="utf-8")
        more.update(cameras(gc, iso, say))
        more[SE_OUT] = sounds(gc, iso, say)
        more["/PSO/" + ADX.upper()] = (gc / ADX).read_bytes()
        zone167.EXTRA_FILES.update(more)                 # rien de tout cela n'est chargé dans la jungle
        return out
    return run


def quest_files(base, gc):
    def run(S, iso, rom, mapdir, say):
        for n in ("o.dat", "e.dat", ".evt"):
            S[SET + n] = (gc / (SET + n)).read_bytes()
        return base(S, iso, rom, mapdir, say)
    return run


BASE_ROUTE = zone164.route


def configure(work, gc=None):
    zone167.configure(work, gc)
    zone144.OPS.update(OPS)
    zone154.DIR_STRICT, zone154.OURS = True, "/PSO/EP2"   # second dossier, ext/zone191 (phase 191)
    zone154.INCLUDES.append(zone154.EP2 / "ext" / "zone191" / "core.json")
    zone164.route = route
    zone164.HANDLERS[FLOOR] = handler
    zone167.COAST = zone167.COAST + BOSS                 # dernier « parcours » de la deuxième quête
    zone167.AREAS = zone167.AREAS + [("Gal Gryphon", 1)]
    zone167.QUEST.short = "Episode II on the DC:\nJungle East, Seaside\nand Gal Gryphon."
    zone167.QUEST.long = zone167.QUEST.long.replace("167", "168")
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + [(MAP, MAP)], zone154.LIGHT_ZONES + [LIGHT]
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES) - 1} trouvée")
    zone154.TYPES[GRYPHON], zone154.VARIANTS[GRYPHON, 0], zone154.INSTANCE[GRYPHON] = "Gal Gryphon", "Gal Gryphon", 0x6F8
    p = work / "zone154_tables.cpp"
    s, n = p.read_text(encoding="utf-8"), 6 + len(zone167.CREATE)
    for a, b in ((f"ext154_enemy_create[ENE_TEMPLE + {n}]", f"ext154_enemy_create[ENE_TEMPLE + {n + 1}]"),
                 ("    { 0xFFFF, 0, 250000.0f, 0 },\n",
                  f"    {{ {GRYPHON:#x}, (unsigned long)ext168_gryphon_create, 250000.0f, 0 }},\n"
                  "    { 0xFFFF, 0, 250000.0f, 0 },\n"),
                 ("struct CE154 {", "void *ext168_gryphon_create(void *rec);\nstruct CE154 {")):
        if s.count(a) != 1:
            raise SystemExit(f"zone154_tables.cpp : {a!r} trouvé {s.count(a)} fois")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    zone154.CREATE = zone154.CREATE + [(GRYPHON, "ext168_gryphon_create", 0)]
    zone154.ZONE_WORDS.update({"area_table": {"1": "&ext168_area_init", "2": "&ext168_area_release"},
                               "area_load_demo_camera_models_table": {"0": "&ext168_demo_entries", "1": "00000000"}})
    zone154.INCLUDES += [EXT / "core.json", EP2 / "ext" / "enemy168" / ("core.json" if gc else "ext.json")]
    if gc:
        p = work / "data168.json"
        p.write_text(json.dumps({"name": "zone168-data", "comment": "généré par tools/dc/zone168.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00",
                                 "sources": [str(work / "gc_data168.cpp")]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES, gc)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone168-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
