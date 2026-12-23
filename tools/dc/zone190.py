#!/usr/bin/env python3
"""Phase 190 (docs/dc/310-choix-episode.md) : choisir l'épisode 1 ou 2 hors ligne.

  python3 -I tools/dc/zone190.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone190.py selftest --work DIR

Reprend tools/dc/items176.py (zones et objets), dont les cinq quêtes ne changent pas. Ajoute les placements du jeu libre de
l'épisode 2, aux numéros d'étage du GC (zone GC moins 0x12), et leur table SETDATAE2.REL.
"""
import contextlib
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


items176, zone184 = _load("items176"), _load("zone184")
zone182, zone175, zone168 = zone184.zone182, zone184.zone175, zone184.zone168
zone173, zone174 = _load("zone173"), _load("zone174")
zone164, zone163, zone161, zone154, zone152, zone144 = (
    zone184.zone164, zone184.zone163, zone184.zone161, zone184.zone154, zone184.zone152, zone184.zone144)
enemy154b = zone184.enemy154b

EXT = EP2 / "ext" / "zone190"
GC_TABLE, GC_FIRST, GC_ZONES = "SetDataTableOff.rel", 0x12, 36      # la table de l'Ultimate nomme les mêmes fichiers
DC_TABLE, OUT_TABLE, BUFFER, FLOORS = "PSO/SETDATATABLEOFF.REL", "/PSO/SETDATAE2.REL", 0x1800, 18
SET_DIR, SET_BUFFER, MAX_OBJECTS, MAX_ENEMIES = "/PSO/SET/", 0x8000, 0xBA0, 0x5A8

GOL, GOL_GC = 0x10, 0xF                              # l'étage 15 du DC est le salon : le personnage n'y attaque pas
# étage -> (première variante de carte, cartes) ; les mêmes nombres que ext190_floors (zone190.cpp, vérifié par les tests)
T, V = zone175.MAPS, zone182.MAPS
MAPS = {1: (9, T[:2]), 2: (11, T[2:]), 3: (13, V[:2]), 4: (15, V[2:]), 5: (3, ["map_jungle01_00"]), 6: (2, ["map_jungle02_00"]),
        7: (4, ["map_jungle03_00"]), 8: (0, ["map_jungle04_00", "map_jungle04_01"]), 9: (5, ["map_jungle05_00"])}
BOSSES = {0xC: zone168.BOSS[0], 0xE: zone173.ROUTE[0], GOL: zone174.ROUTE[0]}
BOSS_AFTER = {2: 0xE, 4: GOL, 5: 0xC}                 # téléporteur de boss (0x0019, param4 = 0 sur GC) : étage de l'arène
READY = {0, *MAPS, *BOSSES}
JUNGLE_DROP = {0x020A, 0x0229, 0x02BA}                # jungle : objets sans effet hors du script de zone du GC, comme dans les quêtes


def gc_table(d):
    """[étage][carte][jeu] -> nom des placements (objets), d'après la table du GC."""
    def u(a):
        return struct.unpack_from(">I", d, a)[0]

    def s(a):
        return d[a:d.index(b"\0", a)].decode()
    zones, out = u(u(len(d) - 16)), []
    for z in range(GC_FIRST, GC_ZONES):
        maps = []
        for v in range(u(zones + 8 * z + 4)):
            p = u(zones + 8 * z) + 8 * v
            maps.append([tuple(s(u(u(p) + 12 * k + 4 * j)) for j in range(2)) for k in range(u(p + 4))])
        out.append(maps)
    return out


def dc_table(floors):
    """Table DC : [étage][variante] = [(objets, ennemis, carte)] -> .rel (pointeurs, relocations par écarts de mots)."""
    out, names, rel = bytearray(), {}, []
    for n in sorted({n for f in floors for v in f for e in v for n in e}):
        names[n] = len(out)
        out += n.encode() + b"\0"
        out += bytes(-len(out) % 4)

    def ptr(v):
        rel.append(len(out))
        out.extend(struct.pack("<I", v))
    heads = []
    for f in floors:
        lists = []
        for v in f:
            lists.append((len(out) if v else 0, len(v)))
            for e in v:
                for n in e:
                    ptr(names[n])
        heads.append((len(out) if f else 0, len(f)))
        for a, n in lists:
            if n:
                ptr(a)
            else:
                out.extend(bytes(4))
            out.extend(struct.pack("<I", n))
    root = len(out)
    for a, n in heads:
        if n:
            ptr(a)
        else:
            out.extend(bytes(4))
        out.extend(struct.pack("<I", n))
    top = len(out)
    ptr(root)
    out += struct.pack("<3I", 0, 0, 0)
    out += bytes(-len(out) % 32)
    at, last = len(out), 0
    for r in rel:
        if (r - last) // 4 > 0xFFFF:
            raise SystemExit("table de placements : écart de relocation trop grand")
        out += struct.pack("<H", (r - last) // 4)
        last = r
    out += bytes(-len(out) % 32)
    out += struct.pack("<8I", at, len(rel), 1, 0, top, 0, 0, 0)
    return bytes(out)


def read_table(d):
    """Relecture d'une table DC : même forme que l'entrée de dc_table."""
    def u(a):
        return struct.unpack_from("<I", d, a)[0]

    def s(a):
        return d[a:d.index(b"\0", a)].decode()
    n, out = len(d), []
    root = u(u(n - 16))
    for i in range(FLOORS):
        vs = []
        for v in range(u(root + 8 * i + 4)):
            p = u(root + 8 * i) + 8 * v
            vs.append([tuple(s(u(u(p) + 12 * k + 4 * j)) for j in range(3)) for k in range(u(p + 4))])
        out.append(vs)
    return out


MAIN_WARP = 0x020A                                   # téléporteur principal du Centre de contrôle (docs/dc/494)
FREE_PLAY = False                                    # vrai pendant les placements du jeu libre : les quêtes ne changent pas


def warp_rule(floor):
    """Le param4 du GC est déjà le bon numéro d'étage ; une destination absente est une erreur."""
    def warp(x):
        to = struct.unpack_from("<i", x, 0x34)[0]
        if to not in READY:
            raise SystemExit(f"étage {floor:#x} : téléporteur vers l'étage {to:#x}, absent")
        color = struct.unpack_from("<i", x, 0x3C)[0] % 2 if FREE_PLAY and 5 <= floor <= 9 else 0      # faisceau : 0 rouge, 1 bleu
        struct.pack_into("<3f3i", x, 0x28, 1.0, 1.0, 1.0, to, 0, color)

    def boss(x):
        struct.pack_into("<i", x, 0x34, BOSS_AFTER[floor])
        if floor == 5:                                   # modèle du téléporteur de boss absent de la jungle : celui des zones
            struct.pack_into("<3f3i", x, 0x28, 1.0, 1.0, 1.0, BOSS_AFTER[floor], 0, 0)
    return warp, boss


def rules(floor):
    warp, boss = warp_rule(floor)
    if floor >= 5:
        keep = {MAIN_WARP: (MAIN_WARP, "keep")} if FREE_PLAY and floor == 5 else {}
        return {**zone152.OBJECTS, **{t: (None, "drop") for t in JUNGLE_DROP}, **keep, 0x0201: (0x0002, warp), 0x0019: (0x0002, boss)}
    z = zone175.ME if floor < 3 else zone182.ME
    return {**{t: (t, "keep") for t in z.KEPT}, z.WARP: (z.WARP, warp), z.BOSS_WARP: (z.BOSS_WARP, boss), **z.RULES,
            **{t: (None, "drop") for t in z.DROPPED}}


def convert(o, floor):
    """Objets d'une carte ; les départs du retour (genre 1) sont ceux du GC, et des copies seulement s'il n'y en a pas."""
    table, old = rules(floor), zone152.OBJECTS
    recs = [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)]
    new = {struct.unpack_from("<H", x)[0] for x in recs} - set(table)
    if new:
        raise SystemExit(f"étage {floor:#x} : objets inattendus {sorted(map(hex, new))}")
    zone152.OBJECTS = table
    try:
        objs = zone152.convert_sets(o, b"")[0]
    finally:
        zone152.OBJECTS = old
    kinds = [struct.unpack_from("<i", x, 0x34)[0] for x in recs if struct.unpack_from("<H", x)[0] == 0]
    if 0 not in kinds:
        raise SystemExit(f"étage {floor:#x} : aucun départ")
    return objs[:-len(kinds)] if 1 in kinds else objs


def zone_set(S, mapdir, floor, mp, name, enemy, say):
    """Placements d'une carte : (objets, ennemis, événements)."""
    o, e, evt = S[name + "o.dat"], S[enemy + "e.dat"], S[enemy + ".evt"]
    objs = convert(o, floor)
    busy = zone163.used_switches(objs, evt) & set(range(zone163.KEY_SWITCH, zone163.KEY_SWITCH + 3))
    if busy and any(struct.unpack_from("<H", x)[0] == 0x0205 for x in objs):
        raise SystemExit(f"{name} : interrupteurs {sorted(busy)} déjà pris")
    enes = zone164.to_floor(zone154.convert_enemies(e)[0], floor)
    first = next(x for x in objs if struct.unpack_from("<H", x)[0] in (0x0002, 0x0019))
    at = [(struct.unpack_from("<H", first, 0xC)[0], struct.unpack_from("<3f", first, 0x10))]
    objs, _t, snapped, _high, nofloor = enemy154b.settle(zone144, mapdir, mp.upper(), objs, enes, at)
    to = sorted({struct.unpack_from("<i", x, 0x34)[0] for x in objs if struct.unpack_from("<H", x)[0] in (0x0002, 0x0019)})
    say(f"jeu libre, étage {floor:#x} ({name}) : {len(o) // 0x44} objets GC -> {len(objs)}, {len(enes)} ennemis, "
        f"téléporteurs vers {[hex(t) for t in to]} ; posés au sol {len(snapped)}, sans sol retirés {len(nofloor)}")
    return objs, enes, evt


@contextlib.contextmanager
def one_route(r):
    old = zone164.ROUTES
    zone164.ROUTES = [r]
    try:
        yield
    finally:
        zone164.ROUTES = old


def boss_set(S, mapdir, floor, say):
    """Arène : les placements de la quête, à l'étage du GC ; la sortie mène en ville."""
    with one_route(BOSSES[floor]):
        objs, enes, evt, _t = zone164.route(S, mapdir, 0, lambda s: None)
    say(f"jeu libre, étage {floor:#x} ({BOSSES[floor][2]}) : {len(objs)} objets, {len(enes)} ennemi")
    return objs, zone164.to_floor(enes, floor), evt


def free_sets(S, gc, city, mapdir, say):
    """{fichier du disque: octets} : placements et table du jeu libre ; city : étage 0 de la table d'origine (Pioneer 2)."""
    global FREE_PLAY
    table, floors, out = gc_table((gc / GC_TABLE).read_bytes()), [city] + [[] for _ in range(FLOORS - 1)], {}

    def put(floor, var, rank, name, mp, data):
        objs, enes, evt = data
        blocks = {name + "o.dat": b"".join(objs), name + "e.dat": b"".join(enes), name + ".evt": evt}
        zone152.evt_check(evt)
        if max(map(len, blocks.values())) > SET_BUFFER or len(objs) > MAX_OBJECTS or len(enes) > MAX_ENEMIES:
            raise SystemExit(f"{name} : placements trop grands")
        for n, b in blocks.items():
            p = SET_DIR + n.upper()
            if p in out:
                raise SystemExit(f"{p} : écrit deux fois")
            out[p] = b
        f = floors[floor]
        f += [[] for _ in range(var + 1 - len(f))]
        if len(f[var]) != rank:
            raise SystemExit(f"{name} : rang {rank} inattendu")
        f[var].append((name, name, mp))
    for floor, (first, maps) in MAPS.items():
        for m, mp in enumerate(maps):
            for rank, (name, enemy) in enumerate(table[floor][m]):
                FREE_PLAY = True
                try:
                    done = zone_set(S, mapdir, floor, mp, name, enemy, say)
                finally:
                    FREE_PLAY = False
                put(floor, first + m, rank, name, mp, done)
    for floor, r in BOSSES.items():
        put(floor, r[1], 0, table[GOL_GC if floor == GOL else floor][0][0][0], r[2], boss_set(S, mapdir, floor, say))
    rel = dc_table(floors)
    if len(rel) > BUFFER or read_table(rel) != floors:
        raise SystemExit(f"{OUT_TABLE} : {len(rel)} octets (au plus {BUFFER}), ou relecture différente")
    out[OUT_TABLE] = rel
    say(f"jeu libre : {len(out) - 1} fichiers de placements, {OUT_TABLE} {len(rel)} octets")
    return out


def quest_files(base, gc):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        city = read_table(iso.read_file(DC_TABLE))[0]
        more = free_sets(S, gc, city, mapdir, say)
        if set(more) & (set(add) | set(iso.files)):
            raise SystemExit("placements du jeu libre : fichier déjà présent")
        add.update(more)
        return add, rep
    return run


def check_free(iso, say):
    """Depuis l'image : chaque jeu de la table se lit, à son étage, et ses téléporteurs mènent à des zones prêtes."""
    floors = read_table(iso.read_file(OUT_TABLE.lstrip("/")))
    city = read_table(iso.read_file(DC_TABLE))[0]
    ok, seen = floors[0][:len(city)] == city != [], 0              # étage 0 : la ville d'abord (phase 194 : puis le Labo)
    for floor, vs in enumerate(floors[1:], 1):
        for v in vs:
            for name, enemy, _mp in v:
                o, e = (iso.read_file(SET_DIR.lstrip("/") + n.upper()) for n in (name + "o.dat", enemy + "e.dat"))
                iso.read_file(SET_DIR.lstrip("/") + enemy.upper() + ".EVT")
                recs = [o[i:i + 0x44] for i in range(0, len(o), 0x44)]
                to = {struct.unpack_from("<i", x, 0x34)[0] for x in recs if struct.unpack_from("<H", x)[0] in (2, 0x19)}
                kinds = {struct.unpack_from("<i", x, 0x34)[0] for x in recs if struct.unpack_from("<H", x)[0] == 0}
                at = {struct.unpack_from("<H", e, i + 8)[0] for i in range(0, len(e), 0x48)}
                good = to <= READY and {0, 1} <= kinds and at == {floor}
                if not good:
                    say(f"- {name} : téléporteurs {to}, départs {kinds}, étages {at} : NON")
                ok, seen = ok and good, seen + 1
    say(f"- jeu libre relu : {seen} jeux de placements, téléporteurs et étages : {'conformes' if ok else 'NON'}")
    return ok


def check_quest(base):
    def run(iso, rom, S, say):
        return base(iso, rom, S, say) & check_free(iso, say)
    return run


def configure(work, gc=None):
    items176.configure(work, gc)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext190_area_init", "2": "&ext190_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES, pathlib.Path(gc))
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone190-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
