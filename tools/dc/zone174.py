#!/usr/bin/env python3
"""Phase 174 (docs/dc/289-arene-gol-dragon.md) : le Gol Dragon dans son arène, ajouté à la deuxième quête.

  python3 -I tools/dc/zone174.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]

Reprend tools/dc/zone173.py. L'arène (carte GC map_boss08) est la variante 8 de la zone 0x12, à l'étage 4 de la quête. Le GC
n'a pas de fichier de placements pour elle : départs, événement et téléporteur de sortie sont ceux du Dragon du DC (MAP_BOSS01).
"""
import importlib.util
import json
import pathlib
import re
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


zone173 = _load("zone173")
zone168 = zone173.zone168
zone167, zone164, zone161, zone154, zone152, zone144 = (
    zone168.zone167, zone168.zone164, zone168.zone161, zone168.zone154, zone168.zone152, zone168.zone144)
enemy174 = _load("enemy174")

EXT, BOSS_EXT = EP2 / "ext" / "arena174", EP2 / "ext" / "enemy174"
MAP, SET, FLOOR, VARIANT, LIGHT = "map_boss08", "map_boss01", 0x04, 8, 0x21
ROUTE = [(FLOOR, VARIANT, MAP, SET)]
GOL, DRAGON = 0xCC, 0xC0
CHILDREN = 5                             # rangs d'ennemis réservés après le boss (table GC) : ses copies
CAMS = {"ZONE174_OPCAM.BML": ("Bo08OpCam.rel", "bo08opcam.njm", 0), "ZONE174_ENCAM.BML": ("Bo08EnCam.rel", "bo08encam.njm", 0)}
SE_BASE, SE_OUT, ADX = "PSO/SE_BOSS01.MLT", "/PSO/SE_BOSS08.MLT", ("DRAGON2.adx", "goldeath.adx")
MODELS = [("bm_obj_boss8_monitor.bml", ["fe_obj_monitor_sho.gj", "fe_obj_monitor_dai.gj"]),
          ("bm_obj_boss8_piller.bml", ["fe_obj_gol_hasira5m.nj"]), ("bm_obj_boss8_demoroom.bml", ["fe_obj_cyl_soto.nj"]),
          ("bm_obj_boss8_piller.bml", ["fe_obj_gol_hasira5m.njm"])]
SPLIT = "120,-20,20"                     # sol : triangles de 401 unités sur GC, jetés par le DC près de la caméra (60 avant la 354)
OUT_BML = "/PSO/ZONE174_ARENA.BML"
R_CLEAR, WAIT = 54, 102


def handler(a, trigger):
    """Arrivée : musique laissée à la zone ; la sortie ne compte qu'après la mort du boss."""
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


def placements(o, e, floor_y):
    """(départs et déclencheur, boss, téléporteur) d'après le Dragon du DC ; ses caisses et pièges (0x92) restent à lui."""
    objs, warp = [], None
    for i in range(0, len(o), 0x44):
        x = bytearray(o[i:i + 0x44])
        t = struct.unpack_from("<H", x)[0]
        if t not in (0x0000, 0x0002, 0x0008):
            continue
        px, _py, pz = struct.unpack_from("<3f", x, 0x10)
        y = floor_y(px, pz)
        if y is None:
            raise SystemExit(f"{MAP} : pas de sol en ({px:.0f}, {pz:.0f})")
        if t != 8:
            struct.pack_into("<f", x, 0x14, y)
        if t == 2:
            warp = bytes(x)
        else:
            objs.append(bytes(x))
    if [struct.unpack_from("<H", x)[0] for x in objs] != [0] * 4 + [8] or not warp or len(e) != 0x48 or \
            struct.unpack_from("<H", e)[0] != DRAGON:
        raise SystemExit(f"{SET} : placements inattendus")
    b = bytearray(e)
    struct.pack_into("<H", b, 0, GOL)
    return objs, bytes(b), warp


def route(base):
    def run(S, mapdir, k, say):
        if zone164.ROUTES[k] != ROUTE[0]:
            return base(S, mapdir, k, say)
        col = zone144.Collision((mapdir / f"{MAP.upper()}C.REL").read_bytes())
        o, e, src = placements(S[SET + "o.dat"], S[SET + "e.dat"], lambda x, z: col.floor_under(x, 50.0, z))
        objs, _, _cnt, _, exits = zone152.convert_sets(b"".join(o), b"")
        enes, _cnt, _shape = zone154.convert_enemies(e)
        enes, evt = zone164.to_floor(enes, FLOOR), S[SET + ".evt"]
        ev = [x[4][0] for x in zone152.evt_check(evt)]
        group = struct.unpack_from("<H", src, 0xA)[0]
        if exits or ev != [(8, struct.pack("<2H", 1, group))]:
            raise SystemExit(f"{SET} : événement inattendu {ev}, téléporteur du groupe {group}")
        x, pos = bytearray(0x44), struct.unpack_from("<3f", src, 0x10)
        struct.pack_into("<H", x, 0, 0x0002)             # TObjAreaWarpForest, vers l'étage 0
        struct.pack_into("<2H", x, 0xA, group, 1)
        struct.pack_into("<3f", x, 0x10, *pos)
        struct.pack_into("<3f", x, 0x28, 1.0, 1.0, 1.0)
        trigger = tuple(round(v) for v in pos)
        say(f"arène du Gol Dragon (étage {FLOOR:#x}) : {len(objs)} objets de {SET}, sortie {trigger} à sa mort")
        return objs + [bytes(x)], enes, evt, trigger
    return run


def decor(gc, work, say):
    """Écrans, colonne et salle de démo dans un seul BML, chacun avec ses textures."""
    from convert import bml                              # noqa: E402
    arcs, out = {}, []
    for src, names in MODELS:
        if src not in arcs:
            tmp = work / f"conv_{src}"
            zone152.cli("conv", gc / src, tmp, "--log", str(tmp) + ".log.json")
            arcs[src] = bml.read(tmp.read_bytes(), False)
        for n in names:
            e = next(x for x in arcs[src].entries if x.name == n)
            if e.name.endswith(".gj"):
                e.name = e.name[:-3] + ".nj"
            out.append(e)
    src = (EXT / "arena174.cpp").read_text(encoding="utf-8")
    want = re.findall(r'"([\w]+\.njm?)"', src[src.index("model_names[MODELS] ="):src.index("arena_bml")])
    tex = [bool(e.tex_dsize) for e in out]
    if want != [e.name for e in out] or tex != [True, False, True, True, False]:
        raise SystemExit(f"{OUT_BML} : entrées {[e.name for e in out]}, textures {tex}, descripteur {want}")
    if max(max(e.dsize, e.tex_dsize) for e in out) > zone168.enemy168.TEX_BUFFER:
        raise SystemExit(f"{OUT_BML} : une entrée dépasse le tampon du jeu")
    arc = arcs[MODELS[0][0]]
    arc.entries = out
    data = bml.write(arc, False)
    back = bml.read(data, False).entries
    if [(e.name, e.payload(), e.texture()) for e in back] != [(e.name, e.payload(), e.texture()) for e in out]:
        raise SystemExit(f"{OUT_BML} : relecture différente")
    say(f"décor : {OUT_BML} {len(data)} octets ({sum(e.dsize for e in out)} en mémoire, {sum(e.tex_dsize for e in out)} de textures)")
    return {OUT_BML: data}


def camera_frames(rel):
    """Nombre d'images d'une caméra GC (racine -> table -> NJS_MOTION)."""
    root, = struct.unpack_from(">I", rel, len(rel) - 16)
    table, = struct.unpack_from(">I", rel, root)
    head, = struct.unpack_from(">I", rel, table)
    return struct.unpack_from(">I", rel, head + 4)[0]


def cameras(gc, iso, say):
    old = zone168.CAMS
    zone168.CAMS = {k: (src, name, camera_frames((gc / src).read_bytes())) for k, (src, name, _n) in CAMS.items()}
    try:
        return zone168.cameras(gc, iso, say)
    finally:
        zone168.CAMS = old


def sounds(gc, iso, say):
    from convert import mlt                              # noqa: E402
    m = mlt.parse(iso.read_file(SE_BASE))
    enemy174.add_sounds(m, gc, say)
    out = mlt.build(m)
    end = mlt.aica_end(mlt.parse(out))
    say(f"sons : {SE_OUT} = SE_BOSS01.MLT + ceux du Gol Dragon ; fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
    if end > zone154.AICA_LIMIT:
        raise SystemExit("sons du Gol Dragon : trop de RAM son")
    return out


def models(base):
    def run(gc, iso, work, say):
        if not enemy174.selftest(work, say):
            raise SystemExit("essai du Gol Dragon en échec")
        out = base(gc, iso, work, say)
        more = enemy174.convert_models(gc, work, say)
        (work / "gc_data174.cpp").write_text(enemy174.gc_data_source(
            *((gc / f).read_bytes() for f in (enemy174.BP_FILE, enemy174.PARTICLES, enemy174.DOL)), say), encoding="utf-8")
        more.update(cameras(gc, iso, say))
        more.update(decor(gc, work, say))
        more[SE_OUT] = sounds(gc, iso, say)
        for f in ADX:
            more["/PSO/" + f.upper()] = (gc / f).read_bytes()
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        for n in ("o.dat", "e.dat", ".evt"):
            S[SET + n] = iso.read_file(f"PSO/SET/{SET}{n}".upper())
        return base(S, iso, rom, mapdir, say)
    return run


def check_quest(base):
    def run(iso, rom, S, say):
        e = bytearray(S[SET + "e.dat"])
        struct.pack_into("<H", e, 0, GOL)                # la relecture compare au type posé
        S[SET + "e.dat"] = bytes(e)
        return base(iso, rom, S, say)
    return run


def enemy_table(work):
    p = work / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    end = "    { 0xFFFF, 0, 250000.0f, 0 },\n"
    s, n = re.subn(r"ext154_enemy_create\[ENE_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_create[ENE_TEMPLE + {int(m[1]) + 1}]", s)
    if n != 1 or s.count(end) != 1 or s.count("struct CE154 {") != 1:
        raise SystemExit("zone154_tables.cpp : table des ennemis inattendue")
    s = s.replace(end, f"    {{ {GOL:#x}, (unsigned long)ext174_dragon_create, 250000.0f, {CHILDREN} }},\n" + end)
    s = s.replace("struct CE154 {", "void *ext174_dragon_create(void *rec);\nstruct CE154 {")
    p.write_text(s, encoding="utf-8")
    zone154.CREATE = zone154.CREATE + [(GOL, "ext174_dragon_create", CHILDREN)]


def configure(work, gc=None):
    zone173.configure(work, gc)
    zone164.route = route(zone164.route)
    zone164.HANDLERS[FLOOR] = handler
    zone167.COAST = zone167.COAST + ROUTE
    zone167.AREAS = zone167.AREAS + [("Gol Dragon", 1)]
    zone167.QUEST.short = "Episode II on the DC:\nJungle East, Seaside and\nthree of its bosses."
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + [(MAP, MAP)], zone154.LIGHT_ZONES + [LIGHT]
    zone154.STILL_SKY.add(MAP)
    zone154.MAP_ARGS[MAP] = ("--split-floor", SPLIT)
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES) - 1} trouvée")
    zone154.TYPES[GOL], zone154.VARIANTS[GOL, 0], zone154.INSTANCE[GOL] = "Gol Dragon", "Gol Dragon", enemy174.INSTANCE
    zone167.enemy154b.FLYING = set(zone167.enemy154b.FLYING) | {GOL}         # il sort du sol : placé dessous
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext174_area_init", "2": "&ext174_area_release"})
    zone154.ZONE_WORDS["area_load_demo_camera_models_table"]["0"] = "&ext174_demo_entries"
    zone154.INCLUDES += [EXT / "core.json", BOSS_EXT / ("core.json" if gc else "repli.json")]
    if gc:
        p = work / "data174.json"
        p.write_text(json.dumps({"name": "zone174-data", "comment": "généré par tools/dc/zone174.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00",
                                 "sources": [str(work / "gc_data174.cpp")]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone174-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
