#!/usr/bin/env python3
"""Phase 184 (docs/dc/298-tour.md) : la Tour du Centre de contrôle (GC map_jungle07), cinquième quête.

  python3 -I tools/dc/zone184.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone184.py selftest --work DIR

Reprend tools/dc/zone182.py, dont les quatre quêtes ne changent pas. Une variante de carte de plus (17). Le disque GC n'a
aucun placement pour la Tour : elle ne sert qu'aux quêtes téléchargées. Les placements viennent donc des deux quêtes
officielles « The East Tower » et « The West Tower », lues dans la copie locale de newserv (hors dépôt, données seulement).
"""
import importlib.util
import json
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


zone182 = _load("zone182")
zone175, zone169, zone168 = zone182.zone175, zone182.zone169, _load("zone168")
zone167, zone166, zone164, zone163, zone161, zone154, zone152, zone144 = (
    zone182.zone167, zone182.zone166, zone182.zone164, zone168.zone163, zone182.zone161, zone182.zone154, zone182.zone152,
    zone182.zone144)
enemy154b = zone167.enemy154b

EXT = EP2 / "ext" / "zone184"
ME = zone175.Settings(globals())          # réglages lus par les fonctions de zone175
MAP, VARIANT, LIGHT = "map_jungle07_00", 17, 0x23        # les cinq variantes du GC sont identiques à l'octet
SETS = zone154.ROOT / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests" / "tower"
SET_FLOOR = 0x11                          # étage de la Tour dans ces quêtes (0x05 et 0x0A : le Centre de contrôle, laissés)
TOWER = [(0x11, VARIANT, MAP, "q223-gc"), (0x10, VARIANT, MAP, "q224-gc")]
AREAS = [("East Tower", 1), ("West Tower", 1)]
TOP, EXIT_GROUP, BOSS_EVENT = 30, 1, 0x12D               # dernier niveau ; son téléporteur attend dans le groupe 1
R_CLEAR, WAIT, R_HERE = 46, 100, 48

# monstres : (type, fabrique, enfants quand la fiche n'en dit rien). 0x61 a déjà sa ligne : elle passe par un aiguillage
CREATE = [(0xDC, "ext184a_delbiter_create", 0), (0xDF, "ext184b_recobox_create", 0), (0xE0, "ext184c_epsilon_create", 4),
          (0xE1, "ext184d_illgill_create", 0)]
TYPES = {0xDC: "Delbiter", 0xDF: "Recobox", 0xE0: "Epsilon", 0xE1: "Ill Gill"}
NAMES = {**zone167.TYPES, **TYPES, 0x61: "Del Lily", 0xD8: "Gibbles"}
INSTANCE = {t: 0x500 for t in TYPES}      # ordre de grandeur, pour le seul calcul de la jungle (aucun n'y est)
FLOWER_OLD, FLOWER_NEW = "{ 0x61, 0x8C05CCD0, ", "{ 0x61, (unsigned long)ext184_flower_create, "
enemy184a, enemy184b, enemy184c, enemy184d = LOTS = [_load("enemy184" + x) for x in "abcd"]

FOG, WARP = 0x0018, 0x0201
FOG_DARK = {0x51: 42}                     # nuit du GC (noir dès 0, plein à 400), absente du DC -> noir le plus proche
FORCE_WARP, SAW, TANK = 0x02B9, 0x020F, 0x0223
OBJ_CREATE = [(0x0103, 0x8C1BF5DC), (0x0105, 0x8C1C00BC), (FORCE_WARP, "ext184_warp_create"), (SAW, "ext184_saw_create"),
              (TANK, "ext184_tank_create")]
KEPT = [0x0000, 0x0003, 0x0008, 0x000A, 0x000B, 0x000E, 0x0013, 0x0022, 0x0025, 0x0084, 0x008B, 0x0096, 0x0103, 0x0105, 0x0167,
        0x0191, 0x0193, 0x0200, 0x0202, 0x0203, SAW, 0x0210, TANK, 0x0228, FORCE_WARP]
QUEST = zone144.Quest(name="zone184", title="Ep.II Control Tower",
                      short="Episode II on the DC:\nthe Tower above the\nControl Center. East\nor West.",
                      long=("Talk to the guard near\nthe telepipe gate to pick\na tower. The warp leads\nto the East Tower\n"
                            "(phase 184)."))

# ---- archive : objets de la jungle (zone de duel 2) et fichiers DC des autres objets ----
GSL_OUT, GSL_BASE = "/PSO/GSL_TOWER.GSL", "PSO/GSL_VERSUS02.GSL"
GSL_DROP = {"bm_ene_bm2_moja.bml", "bm_ene_bm3_fly.bml", "bm_ene_grass.bml", "bm_ene_cgrass.bml", "bm_ene_bm1_shark.bml",
            "bm_ene_gyaranzo.bml", "bm_ene_me3_shinowa.bml", "bm_ene_df1_saver.bml", "bm_ene_df2_bringer.bml"}
GSL_ADD = {"bm_fs_obj_cap_moto.bml": "PSO/GSL_MACHINE01.GSL", "bm_fs_obj_monitor.bml": "PSO/GSL_MACHINE01.GSL",
           "fe_obj_tutate.bml": "PSO/GSL_VERSUS01.GSL", "fe_obj_bigtutate.bml": "PSO/GSL_VERSUS01.GSL"}
TOWER_GSL, TANK_SRC, TANK_TEX, TANK_DC = "gsl_jungle07.gsl", "bm_obj_seabed_suiso.bml", "obj_seabed_suiso.GVM", "zone184_tank.bml"
TANK_NAMES = ["suisou_h_obj1.nj", "contena01_obj2.nj", "obj_o_orga.nj", "suisou_h_obj1.njm"]


def unprs(b):
    """PRS des fichiers de quête."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import prs                              # noqa: E402
    return prs.decompress(b)


def blocks(name):
    """Objets, ennemis et événements de la Tour dans une quête officielle, au format d'un jeu de placements du disque."""
    p = SETS / f"{name}.dat"
    if not p.exists():
        raise SystemExit(f"{p} : quête absente (copie locale de newserv)")
    d, i, out = unprs(p.read_bytes()), 0, {}
    while i + 16 <= len(d):
        kind, size, floor, n = struct.unpack_from("<4I", d, i)
        if not kind:
            break
        if floor == SET_FLOOR:
            if kind in out or kind not in (1, 2, 3):
                raise SystemExit(f"{name} : bloc de type {kind} inattendu")
            out[kind] = d[i + 16:i + 16 + n]
        i += size
    return {name + "o.dat": out[1], name + "e.dat": out[2], name + ".evt": out[3]}


def with_exit(evt):
    """La mort de l'Epsilon fait aussi paraître le téléporteur de sortie (le script de la quête GC s'en charge)."""
    so, eo, n, z = struct.unpack_from("<4I", evt, 0)
    b = bytearray(evt)
    for i in range(n):
        at = eo + i * 0x14
        eid, _f, _t, room, _w, _d, sc = struct.unpack_from("<IHHHHII", evt, at)
        if eid != BOSS_EVENT:
            continue
        ops = next(e for e in zone152.evt_check(evt) if e[0] == eid)[4]
        if room != TOP or [op for op, _a in ops] != [0xA, 1]:
            raise SystemExit(f"événement {eid:#x} : {ops}")
        b += bytes(-len(b) % 4)
        struct.pack_into("<I", b, at + 0x10, len(b) - so)
        b += struct.pack("<B2H", 8, TOP, EXIT_GROUP) + evt[so + sc:so + sc + 4]
        b += bytes(-len(b) % 4)
        return bytes(b)
    raise SystemExit("événement de l'Epsilon absent")


def rules():
    def fog(x):
        n = struct.unpack_from("<i", x, 0x34)[0] & 0xFFF
        struct.pack_into("<i", x, 0x34, FOG_DARK.get(n, n))
        zone169.fog_rule(x)
    return {**{t: (t, "keep") for t in KEPT}, FOG: (FOG, fog), WARP: (0x0002, "warp")}


def convert(o):
    table, old = rules(), zone152.OBJECTS
    new = {struct.unpack_from("<H", o, i)[0] for i in range(0, len(o) - 0x43, 0x44)} - set(table)
    if new:
        raise SystemExit(f"objets inattendus : {sorted(map(hex, new))}")
    zone152.OBJECTS = table
    try:
        objs, _e, _c, _n, exits = zone152.convert_sets(o, b"")
    finally:
        zone152.OBJECTS = old
    top = [e for e in exits if e[0] == TOP]
    if len(top) != 1:
        raise SystemExit(f"{len(top)} téléporteurs de sortie au dernier niveau")
    return objs, top


def route(base):
    def run(S, mapdir, k, say):
        r = zone164.ROUTES[k]
        if r not in TOWER:
            return base(S, mapdir, k, say)
        floor, _var, mp, name = r
        o, e, evt = S[name + "o.dat"], S[name + "e.dat"], with_exit(S[name + ".evt"])
        objs, exits = convert(o)
        enes, cnt, _shape = zone154.convert_enemies(e)
        enes = zone164.to_floor(enes, floor)
        objs, trigger, snapped, high, nofloor = enemy154b.settle(zone144, mapdir, mp.upper(), objs, enes, exits)
        per = {t: sum(v for (u, _p), v in cnt.items() if u == t) for t in sorted({u for u, _p in cnt})}
        say(f"Tour, étage {floor:#x} ({name}) : {len(o) // 0x44} objets GC -> {len(objs)}, {len(enes)} ennemis ("
            + ", ".join(f"{NAMES[t]} {v}" for t, v in per.items()) + f"), {len(zone152.evt_check(evt))} événements, fin {trigger} ; "
            f"posés au sol {len(snapped)}, en l'air {len(high)}, sans sol retirés {[n[:2] for n in nofloor]}")
        return objs, enes, evt, trigger
    return run


def handler(floor):
    """Arrivée dans la Tour : musique de la jungle ; la sortie ne compte qu'une fois le dernier niveau vidé."""
    def run(a, trigger):
        wait = WAIT + floor
        a.op("create_bgmctrl")
        a.op("enable_bgmctrl", zone152.MUSIC)
        a.regs(10, zone152.DROP_AREA)
        a.op("ba_set_box_drop_area", 10)
        a.op("thread", wait)
        a.op("ret")
        a.label(wait)
        a.regs(R_CLEAR, floor, TOP)
        a.op("sync")
        a.op("if_zone_clear", R_CLEAR + 2, R_CLEAR)
        a.op("jmpi_ne", R_CLEAR + 2, 1, wait)
        a.regs(20, *trigger, 20, 21)
        a.op("at_coords_call", 20)
        a.op("ret")
    return run


class Fifth(zone167.Second):
    """Réglages de la cinquième quête, le temps d'un appel."""
    KEYS = [(zone164, "ROUTES", lambda: TOWER), (zone166, "AREAS", lambda: AREAS), (zone154, "QUEST", lambda: QUEST),
            (zone152, "FLOOR", lambda: TOWER[0][0]),
            (zone164, "HANDLERS", lambda: {**zone164.HANDLERS, **{r[0]: handler(r[0]) for r in TOWER}})]


BEFORE, SETTINGS = zone182.Fourth, Fifth                 # quête d'avant au menu ; la nôtre


def with_sets(fn):
    """Ajoute les placements des deux quêtes officielles à ceux du disque GC."""
    def run(*a):
        S = next(x for x in a if isinstance(x, dict) and any(str(k).endswith("o.dat") for k in x))
        for _f, _v, _m, name in TOWER:
            if name + "o.dat" not in S:
                S.update(blocks(name))
        return fn(*a)
    return run


# ---------------------------------------------------------------------------------------------
# Archive et sons
# ---------------------------------------------------------------------------------------------

def tank(gc, work, say):
    """Aquarium, caisse et cuve : trois modèles des fonds marins, avec leur banque de textures commune."""
    from convert import bml, gsl, prs                    # noqa: E402
    src, tmp = {e.name: e for e in gsl.read((gc / TOWER_GSL).read_bytes())}, work / "tank184"
    tmp.mkdir(exist_ok=True)
    for n in (TANK_SRC, TANK_TEX):
        (tmp / n).write_bytes(src[n].payload())
        zone152.cli("conv", tmp / n, tmp / ("dc_" + n), "--log", str(tmp / n) + ".log.json")
    arc, pvm = bml.read((tmp / ("dc_" + TANK_SRC)).read_bytes(), False), (tmp / ("dc_" + TANK_TEX)).read_bytes()
    by = {(e.name[:-3] + ".nj" if e.name.endswith(".gj") else e.name): e for e in arc.entries}
    for n, e in by.items():
        e.name = n
    arc.entries = [by[n] for n in TANK_NAMES]
    e = arc.entries[0]
    x = zone163.njtl(pvm) + e.payload()
    e.tex, e.tex_dsize, e.data, e.dsize = prs.compress(pvm), len(pvm), prs.compress(x), len(x)
    data = bml.write(arc, False)
    say(f"aquarium : {TANK_DC} {len(data)} octets, textures {len(pvm)} octets")
    return data


def archive(gc, iso, work, say):
    from convert import gsl                              # noqa: E402
    src = {}

    def read(p):
        if p not in src:
            src[p] = gsl.read(iso.read_file(p))
        return src[p]
    ents = [e for e in read(GSL_BASE) if e.name.lower() not in GSL_DROP]
    if len(read(GSL_BASE)) - len(ents) != len(GSL_DROP):
        raise SystemExit(f"{GSL_BASE} : fichiers d'ennemis inattendus")
    for n, p in GSL_ADD.items():
        ents.append(next(e for e in read(p) if e.name.lower() == n))
    ents.append(gsl.GslEntry(TANK_DC, tank(gc, work, say)))
    data, files = gsl.write(ents), [(e.name, e.payload()) for e in ents]
    if [(e.name, e.payload()) for e in gsl.read(data)] != files:
        raise SystemExit(f"{GSL_OUT} : relecture différente")
    say(f"archive : {GSL_OUT} {len(files)} fichiers, {len(data)} octets")
    return data


# Banque 3 de la jungle : 0x00..0x42 et 0x44..0x57 muettes, Gibbles 0x58..0x5F, autres monstres 0x60..0x6F, objets 0x70..0x74,
# rocher 0x75, Gi Gue 0x76..0x7F. La Tour garde les mêmes numéros, rend muets les absents et remplit le début.
SE_OUT, SE_SET_GC = "/PSO/SE_TOWER.MLT", 20
SE_MUTE = [*range(0x50, 0x58), *range(0x60, 0x70), 0x75]
LOT_END = 0x43                            # les monstres de la Tour se partagent 0x00..0x42 ; 0x43 est l'effet commun


def lot_sounds():
    """[(module, premier numéro, ids GC)] : les SE_BASE des sources, banque 3, sans chevauchement."""
    out = [(m, m.se_bases()[0] if hasattr(m, "se_bases") else m.se_base(), m.se_ids()) for m in LOTS]
    used = [b + i for _m, b, ids in out for i in range(len(ids))]
    if len(set(used)) != len(used) or min(used) < 0x30000 or max(used) >= 0x30000 | LOT_END:
        raise SystemExit(f"sons de la Tour : {[(m.__name__, hex(b), len(ids)) for m, b, ids in out]}")
    return [(m, b & 0xFFFF, ids) for m, b, ids in out]


def sounds(base):
    """SE_TOWER.MLT, faite à partir de la banque de la jungle une fois celle-ci finie."""
    def run(mlt, m, gt, groups, tpl, say):
        done = base(mlt, m, gt, groups, tpl, say) if base else set()
        from convert import aica, sebank                 # noqa: E402
        t = mlt.parse(mlt.build(m))
        S = t.bank(3).sosb
        mute = S.entries[0].chunk
        for k in SE_MUTE:
            S.entries[k] = mlt.make_sosp(tpl, 2, zone154.SILENT)
            S.entries[k].chunk = mute
        total = 0
        for mod, first, ids in lot_sounds():
            for i, g in enumerate(ids):
                pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(g, SE_SET_GC))
                pcm = aica.resample(pcm, rate, tpl.rate)
                pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
                k = mlt.add_sample(S, tpl, pcm)
                S.entries[first + i] = S.entries.pop(k)
            total += len(ids)
        used = sorted({e.chunk for e in S.entries if e.chunk is not None})       # échantillons devenus inutiles
        new = {c: i for i, c in enumerate(used)}
        S.chunks = [S.chunks[c] for c in used]
        for e in S.entries:
            if e.chunk is not None:
                e.chunk = new[e.chunk]
        out = mlt.build(t)
        back = mlt.parse(out)
        end = mlt.aica_end(back)
        say(f"sons : {SE_OUT} : {total} sons des monstres de la Tour ; "
            f"fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
        if end > zone154.AICA_LIMIT or mlt.build(back) != out or len(back.bank(3).sosb.entries) != len(m.bank(3).sosb.entries):
            raise SystemExit("sons de la Tour : trop de RAM son, ou relecture différente")
        zone167.EXTRA_FILES[SE_OUT] = out
        return done
    return run


# ---------------------------------------------------------------------------------------------
# Monstres et réglages
# ---------------------------------------------------------------------------------------------

def enemy_table(work):
    """Les quatre nouveaux types à la fin de la table commune ; la Poison Lily passe par l'aiguillage."""
    zone175.enemy_table(work, zone175.Settings({"CREATE": [(t, 0, k) for t, _f, k in CREATE]}))
    p = work / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    subs = [(f"{{ {t:#x}, 0x00000000, ", f"{{ {t:#x}, (unsigned long){f}, ") for t, f, _k in CREATE] + [(FLOWER_OLD, FLOWER_NEW)]
    names = [f for _t, f, _k in CREATE] + ["ext184_flower_create"]
    subs.append(("struct CE154 {", "".join(f"void *{f}(void *rec);\n" for f in names) + "struct CE154 {"))
    for a, b in subs:
        if s.count(a) != 1:
            raise SystemExit(f"zone154_tables.cpp : {a!r} trouvé {s.count(a)} fois")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    n = len(zone154.CREATE) - len(CREATE)
    zone154.CREATE = [(t, "ext184_flower_create" if t == 0x61 else f, k) for t, f, k in zone154.CREATE[:n]] + CREATE


def lot_d(gc, work, say):
    """Ill Gill et Del Lily : leurs tables dans gc_data184d.cpp, leurs modèles rendus."""
    src = enemy184d.gc_data_source((gc / "BattleParamEntry_lab.dat").read_bytes(), (gc / "particleentrya35.dat").read_bytes(), say)
    (work / "gc_data184d.cpp").write_text(src, encoding="utf-8")
    return enemy184d.convert_models(gc, work, say)


def lots(gc, work, say):
    """Essais, modèles et tables de combat des quatre lots : {fichier du disque: octets}."""
    out = {}
    for m in LOTS:
        if not m.selftest_all(work, say):
            raise SystemExit(f"essai de {m.__name__} en échec")
    enemy184a.build_data(work, gc, "low", enemy184a.KEYS, say)
    enemy184b.build_data(work, gc, say)
    enemy184c.build_data(work, gc, say)
    for m in LOTS[:3]:
        out["/PSO/" + m.DC_BML] = (work / m.DC_BML).read_bytes()
    out.update(lot_d(gc, work, say))
    return out


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        more = {GSL_OUT: archive(gc, iso, work, say), **lots(gc, work, say)}
        if set(more) & (set(zone167.EXTRA_FILES) | set(out)):
            raise SystemExit("fichiers de la Tour déjà présents")
        zone167.EXTRA_FILES.update(more)
        return out
    return run


def configure(work, gc=None):
    zone182.configure(work, gc)
    zone164.route = route(zone164.route)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [(MAP[:-3], MAP)]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + [LIGHT]
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.NO_SKY.add(MAP)
    zone154.TYPES.update(TYPES)
    zone154.INSTANCE.update(INSTANCE)
    zone154.VARIANTS.update({(t, 0): n for t, n in TYPES.items()})
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + OBJ_CREATE
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext184_area_init", "2": "&ext184_area_release"})
    zone154.INCLUDES.append(EXT / ("monstres.json" if gc else "repli.json"))
    if gc:
        p = work / "data184.json"
        p.write_text(json.dumps({"name": "zone184-data", "comment": "généré par tools/dc/zone184.py", "base": "8CF80000",
                                 "limit": "8CFFFC00", "stub_at": "8C296D00",
                                 "sources": [str(work / f"gc_data184{x}.cpp") for x in "abcd"]}) + "\n")
        zone154.INCLUDES.append(p)
        zone154.QUEST_FILES = zone175.quest_files(with_sets(zone154.QUEST_FILES), ME)
        zone154.QUEST_CHECK = with_sets(zone175.check_quest(zone154.QUEST_CHECK, ME))
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)
        zone154.EDIT_MLT = sounds(zone154.EDIT_MLT)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone184-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
