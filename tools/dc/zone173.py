#!/usr/bin/env python3
"""Phase 173 (docs/dc/287-arene-barba-ray.md) : le Barba Ray dans son tunnel, ajouté à la deuxième quête.

  python3 -I tools/dc/zone173.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]

Reprend tools/dc/zone172.py. L'arène (carte GC map_boss07) est la variante 7 de la zone 0x12, à l'étage 5 de la quête. Le GC
n'a pas de fichier de placements pour elle : les départs et l'événement sont ceux du De Rol Le GC (map_boss02jm), dont
l'arène a les mêmes cotes ; le téléporteur de sortie est créé par ext/arena173 quand le quai est raccordé.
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


zone172 = _load("zone172")
zone168 = zone172.zone168
zone167, zone164, zone163, zone161, zone154, zone152, zone144 = (
    zone168.zone167, zone168.zone164, zone168.zone163, zone168.zone161, zone168.zone154, zone168.zone152, zone168.zone144)
enemy173 = _load("enemy173")

EXT, BOSS_EXT = EP2 / "ext" / "arena173", EP2 / "ext" / "enemy173"
MAP, SET, FLOOR, VARIANT, LIGHT = "map_boss07", "map_boss02jm", 0x05, 7, 0x20
ROUTE = [(FLOOR, VARIANT, MAP, SET)]
BARBA, DEROLLE = 0xCB, 0xC1
CHILDREN = 47                            # rangs d'ennemis réservés après le boss (table GC) : articulations, écrevisses
CAMS = {"ZONE173_OPCAM.BML": ("bo07opcam.rel", "bo07opcam.njm", 150),
        "ZONE173_ENCAM.BML": ("Bo07EnCam.rel", "bo07encam.njm", 200)}
SE_BASE, SE_OUT, ADX = "PSO/SE_BOSS02.MLT", "/PSO/SE_BOSS07.MLT", "delo2.adx"
MODEL, TEXTURES = "bm_obj_boss7_common.bml", "obj_boss7_common.GVM"
OUT_BML, OUT_PVM = "/PSO/ZONE173_TUNNEL.BML", "/PSO/ZONE173_TUNNEL.PVM"
EXIT = (285, 25, 0)                      # warp_rec de arena173.cpp, au bout du quai
R_CLEAR, WAIT = 50, 101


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
    """Départs et déclencheur du De Rol Le (joueurs posés sur le radeau du Barba Ray), le boss ; floor_y(x, z)."""
    objs = []
    for i in range(0, len(o) // 2 - 0x43, 0x44):         # la deuxième moitié du fichier répète la première
        x = bytearray(o[i:i + 0x44])
        t = struct.unpack_from("<H", x)[0]
        if t not in (0x0000, 0x0008):
            continue
        px, _py, pz = struct.unpack_from("<3f", x, 0x10)
        if t == 0:
            struct.pack_into("<f", x, 0x14, floor_y(px, pz))
        objs.append(bytes(x))
    if [struct.unpack_from("<H", x)[0] for x in objs] != [0] * 4 + [8] or len(e) != 0x48 or \
            struct.unpack_from("<H", e)[0] != DEROLLE:
        raise SystemExit(f"{SET} : placements inattendus")
    b = bytearray(e)
    struct.pack_into("<H", b, 0, BARBA)
    struct.pack_into("<H", b, 6, CHILDREN)             # le jeu et le serveur prennent ce nombre-ci (doc 564) ; De Rol Le : 19
    return b"".join(objs), bytes(b)


def route(base):
    def run(S, mapdir, k, say):
        if zone164.ROUTES[k] != ROUTE[0]:
            return base(S, mapdir, k, say)
        col = zone144.Collision((mapdir / f"{MAP.upper()}C.REL").read_bytes())
        o, e = placements(S[SET + "o.dat"], S[SET + "e.dat"], lambda x, z: col.floor_under(x, 50.0, z))
        objs, _, _cnt, _, exits = zone152.convert_sets(o, b"")
        enes, _cnt, _shape = zone154.convert_enemies(e)
        enes, evt = zone164.to_floor(enes, FLOOR), S[SET + ".evt"]
        if exits or [x[4][0] for x in zone152.evt_check(evt)] != [(8, struct.pack("<2H", 1, 1))]:
            raise SystemExit(f"{SET} : événement inattendu")
        y = col.floor_under(EXIT[0], 50.0, EXIT[2])
        if y is None or abs(y - EXIT[1]) > 0.5:
            raise SystemExit(f"{MAP} : sol du quai à {y}, attendu {EXIT[1]}")
        say(f"arène du Barba Ray (étage {FLOOR:#x}) : {len(objs)} objets de {SET}, sortie {EXIT} au bout du quai")
        return objs, enes, evt, EXIT
    return run


def tunnel(gc, work, say):
    """Modèles et motions du tunnel, sans textures ; le PVM est à part, trop grand pour le tampon du chargeur."""
    from convert import bml                              # noqa: E402
    tmp, pvm = work / "conv_arena173.bml", work / "arena173.pvm"
    for src, dst in ((MODEL, tmp), (TEXTURES, pvm)):
        zone152.cli("conv", gc / src, dst, "--log", str(dst) + ".log.json", "--double-names", "bosstenkyu")   # ciel vu de dedans (332)
    arc, tex = bml.read(tmp.read_bytes(), False), pvm.read_bytes()
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    first = arc.entries[0]
    x = first.payload()
    mine = zone163.njtl(tex)
    if not x.startswith(mine[:mine.rindex(b"POF0")]):    # la liste du GC doit suivre l'ordre du PVM
        raise SystemExit(f"{MODEL} : liste de textures différente de {TEXTURES}")
    src = (EXT / "arena173.cpp").read_text(encoding="utf-8")
    want = re.findall(r'"([\w]+\.njm?)"', src[:src.index("tunnel_bml")])
    if want != [e.name for e in arc.entries] or any(e.tex_dsize for e in arc.entries):
        raise SystemExit(f"{OUT_BML} : entrées {[e.name for e in arc.entries]}, descripteur {want}")
    if max(e.dsize for e in arc.entries) > zone168.enemy168.TEX_BUFFER:
        raise SystemExit(f"{OUT_BML} : une entrée dépasse le tampon du jeu")
    data = bml.write(arc, False)
    say(f"tunnel : {OUT_BML} {len(data)} octets ({sum(e.dsize for e in arc.entries)} en mémoire), {OUT_PVM} {len(tex)}")
    return {OUT_BML: data, OUT_PVM: tex}


def cameras(gc, iso, say):
    old, zone168.CAMS = zone168.CAMS, CAMS
    try:
        return zone168.cameras(gc, iso, say)
    finally:
        zone168.CAMS = old


def sounds(gc, iso, say):
    from convert import mlt                              # noqa: E402
    m = mlt.parse(iso.read_file(SE_BASE))
    enemy173.add_sounds(m, gc, say)
    out = mlt.build(m)
    end = mlt.aica_end(mlt.parse(out))
    say(f"sons : {SE_OUT} = SE_BOSS02.MLT + ceux du Barba Ray ; fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
    if end > zone154.AICA_LIMIT:
        raise SystemExit("sons du tunnel : trop de RAM son")
    return out


def models(base):
    def run(gc, iso, work, say):
        if not enemy173.selftest(work, say):
            raise SystemExit("essai du Barba Ray en échec")
        out = base(gc, iso, work, say)
        more = enemy173.convert_models(gc, work, say)
        (work / "gc_data173.cpp").write_text(enemy173.gc_data_source(
            *((gc / f).read_bytes() for f in (enemy173.BP_FILE, enemy173.PARTICLES, enemy173.DOL)), say), encoding="utf-8")
        more.update(cameras(gc, iso, say))
        more.update(tunnel(gc, work, say))
        more[SE_OUT] = sounds(gc, iso, say)
        more["/PSO/" + ADX.upper()] = (gc / ADX).read_bytes()
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def quest_files(base, gc):
    def run(S, iso, rom, mapdir, say):
        for n in ("o.dat", "e.dat", ".evt"):
            S[SET + n] = (gc / (SET + n)).read_bytes()
        return base(S, iso, rom, mapdir, say)
    return run


def check_quest(base):
    def run(iso, rom, S, say):
        e = bytearray(S[SET + "e.dat"])
        struct.pack_into("<H", e, 0, BARBA)              # la relecture compare au type et aux enfants posés
        struct.pack_into("<H", e, 6, CHILDREN)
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
    s = s.replace(end, f"    {{ {BARBA:#x}, (unsigned long)ext173_barba_create, 250000.0f, {CHILDREN} }},\n" + end)
    s = s.replace("struct CE154 {", "void *ext173_barba_create(void *rec);\nstruct CE154 {")
    p.write_text(s, encoding="utf-8")
    zone154.CREATE = zone154.CREATE + [(BARBA, "ext173_barba_create", CHILDREN)]


def configure(work, gc=None):
    zone172.configure(work, gc)
    zone164.route = route(zone164.route)
    zone164.HANDLERS[FLOOR] = handler
    zone167.COAST = zone167.COAST + ROUTE
    zone167.AREAS = zone167.AREAS + [("Barba Ray", 1)]
    zone167.QUEST.short = "Episode II on the DC:\nJungle East, Seaside,\nGal Gryphon, Barba Ray."
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + [(MAP, MAP)], zone154.LIGHT_ZONES + [LIGHT]
    zone154.NO_SKY.add(MAP)                              # le ciel est dans le tunnel
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES) - 1} trouvée")
    zone154.TYPES[BARBA], zone154.VARIANTS[BARBA, 0], zone154.INSTANCE[BARBA] = "Barba Ray", "Barba Ray", enemy173.INSTANCE
    zone167.enemy154b.FLYING = set(zone167.enemy154b.FLYING) | {BARBA}       # il nage : pas de sol dessous
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext173_area_init", "2": "&ext173_area_release"})
    zone154.ZONE_WORDS["area_load_demo_camera_models_table"]["0"] = "&ext173_demo_entries"
    zone154.INCLUDES += [EXT / "core.json", BOSS_EXT / ("core.json" if gc else "repli.json")]
    if gc:
        p = work / "data173.json"
        p.write_text(json.dumps({"name": "zone173-data", "comment": "généré par tools/dc/zone173.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00",
                                 "sources": [str(work / "gc_data173.cpp")]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES, gc)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone173-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
