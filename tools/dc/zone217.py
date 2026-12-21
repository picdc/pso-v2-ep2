#!/usr/bin/env python3
"""Phase 217 (docs/dc/335-quetes-labo-2.md) : séries 5 et 6 des quêtes du Labo (5-1 à 6-5, q421 à q430).

  python3 -I tools/dc/zone217.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone234.py (qui reprend zone216.py) (garde des drapeaux, opcode F8BC, crochets de la 232, 0x15 dans la table d'objets) et remplace
sa seule quête par les dix des séries 5 et 6, construites par une même chaîne (5-1 comprise). Le traducteur reste
tools/dc/quest216.py, étendu (un seul traducteur pour toutes les phases des quêtes du Labo).

- Étages : 0 = Labo (phase 194, PNJ de quête parlants) ; 1 à 4 = Temple et Vaisseau (règles du jeu libre, zone190.zone_set),
  cartes _02 (variantes 23 à 26, phase 233) pour 5-3 et 6-3 ; 0xE = Barba Ray, 0x10 = Gol Dragon (étage 15 du GC) : les
  placements de la quête, convertis comme l'arène du jeu libre (zone190.boss_set).
- Objets : 0x2B8 -> 0x15 TObjQuestColA (phase 216) ; capsules 0x229 -> 0x8B TObjComputer (terminal visible de la table de la
  zone 0x12, TObjMesBase : bouton d'action -> étiquette param4 dans le script de la quête) ; étiquette gardée si le script
  l'a, 0 sinon. Temple : TObjFogCollisionSwitch 0x18 retiré (absent de la table) ; Vaisseau : gardé (règle de la 182).
- Menu hors ligne : dix entrées après la Tour, dans l'ordre 5-1 .. 6-5. 5-1 toujours visible ; la quête k demande le
  drapeau de fin de la précédente (0x213 + 2(k-1)) et affiche le sien (0x213 + 2k) comme fait.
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


zone234 = _load("zone234")                 # chaîne : 216 -> 234 (Lieux, module ZONE215_CODE) -> 217
zone216 = zone234.zone216
quest216, zone194, zone233 = zone216.quest216, zone216.zone194, zone216.zone233
zone154, zone161, zone184, zone190 = zone216.zone154, zone216.zone161, zone216.zone184, zone216.zone190
zone175, zone152, zone144 = zone216.zone175, zone216.zone152, zone216.zone144
zone182, zone164 = zone190.zone182, zone190.zone164

QUESTS = list(range(421, 431))                           # 5-1 .. 5-5, 6-1 .. 6-5
FIRST = quest216.FIRST_QUEST
COMPUTER = 0x008B                                        # TObjComputer (table d'objets de la zone 0x12, 8C086224)
CAPSULE = 0x0229                                         # TOCapsuleLabo du GC : param4 activation, param6 étiquette
FOG = 0x0018                                             # TObjFogCollisionSwitch : Vaisseau oui (zone182.FOG), Temple non
FOG_ENTRIES = 64                                         # FOGENTRY.DAT du DC (zone169.FOG_ENTRIES) ; le GC en a 128
# Types des quêtes absents des règles du jeu libre, mais dans la table d'objets de la zone 0x12 (ext152_object_create,
# types de l'épisode 1, mêmes codes au GC et au DC) : 5-2 0x165 (×7), 5-3 0x1A3 (×2), 6-3 0x163 (×1).
QUEST_KEEP = [0x0163, 0x0165, 0x01A3]
ARENA_EXITS = {0x0280, 0x0002}                           # sortie des arènes de quête (Barba Ray, Gol Dragon) -> 0x0201
MAPS = {**{9 + k: m for k, m in enumerate(zone175.MAPS)}, **{13 + k: m for k, m in enumerate(zone182.MAPS)},
        **{zone233.FIRST + k: m for k, m in enumerate(zone233.MAPS)}}
BOSS_FLOORS = {0xE: zone190.BOSSES[0xE], zone190.GOL: zone190.BOSSES[zone190.GOL]}   # étage DC -> (_, variante, carte, _)


def name(n):
    return f"labo{n}"


def end_flag(n):
    return quest216.END_FLAG + 2 * (n - FIRST)


def menu_flags(n):
    """(drapeau demandé, drapeau de fait) de l'entrée du menu : chaîne 5-1 -> 6-5."""
    return (-1, -1) if n == FIRST else (end_flag(n - 1), end_flag(n))


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------

def capsule_rule(labels):
    """Capsule -> TObjComputer : étiquette (param6 du GC) en param4 si le script DC la définit, variante 0."""
    def rule(x):
        lab = struct.unpack_from("<i", x, 0x3C)[0]
        keep = lab if 0 < lab < len(labels) and labels[lab] != 0xFFFFFFFF else 0
        struct.pack_into("<3f3i", x, 0x28, 1.0, 1.0, 1.0, keep, 0, 0)
    return rule


class Rules:
    """Règles du jeu libre, le temps d'un étage de quête : 0x15 gardé, capsule -> terminal, 0x18 retiré au Temple."""
    def __init__(self, labels):
        self.labels = labels

    def __enter__(self):
        self.old = [(m, m.KEPT, m.DROPPED, m.RULES) for m in (zone175, zone182)]
        for m in (zone175, zone182):
            m.KEPT = m.KEPT + [zone216.QUEST_COL_A] + QUEST_KEEP
            m.DROPPED = [t for t in m.DROPPED if t != CAPSULE] + ([FOG] if m is zone175 else [])
            m.RULES = {**m.RULES, CAPSULE: (COMPUTER, capsule_rule(self.labels))}
        self.obj = zone152.OBJECTS.get(CAPSULE)
        zone152.OBJECTS[CAPSULE] = (COMPUTER, capsule_rule(self.labels))      # arènes (zone164.route)
        return self

    def __exit__(self, *_a):
        for m, k, d, r in self.old:
            m.KEPT, m.DROPPED, m.RULES = k, d, r
        if self.obj is None:
            zone152.OBJECTS.pop(CAPSULE, None)
        else:
            zone152.OBJECTS[CAPSULE] = self.obj


def count(o, t):
    return sum(struct.unpack_from("<H", o, i)[0] == t for i in range(0, len(o) - 0x43, 0x44))


def no_fog(o):
    """Brouillards du GC dont l'entrée dépasse la table du DC (zone169.fog_rule les refuserait) : retirés."""
    out, n = [], 0
    for x in objects(o):
        if struct.unpack_from("<H", x)[0] == FOG and struct.unpack_from("<i", x, 0x34)[0] & 0xFFF >= FOG_ENTRIES:
            n += 1
            continue
        out.append(x)
    return b"".join(out), n


def arena_exit(o):
    """Sortie de l'arène de quête (0x280 de Barba Ray, 0x0002 du Gol Dragon) -> 0x0201, param6 0 : la sortie de fin que
    zone164.route attend (téléporteur vers l'étage 0, ici le Labo)."""
    out = []
    for x in objects(o):
        x = bytearray(x)
        if struct.unpack_from("<H", x)[0] in ARENA_EXITS:
            struct.pack_into("<H", x, 0, 0x0201)
            struct.pack_into("<I", x, 0x3C, 0)
        out.append(bytes(x))
    return b"".join(out)


def field(n, blocks, floor, var, mapdir, labels, say):
    """(objets, ennemis, événements) d'un étage de Temple ou de Vaisseau."""
    o, k = zone216.retype(blocks[(1, floor)])
    o, fog = no_fog(o)
    if fog:
        say(f"q{n} étage {floor} : {fog} brouillards GC (entrée >= {FOG_ENTRIES}) retirés, absents du DC")
    nm = f"q{n}_{floor}"
    e = blocks[(2, floor)]
    junk = [i for i in range(0, len(e) - 0x47, 0x48) if struct.unpack_from("<H", e, i)[0] == 0]
    if junk:                                             # 6-2 (427), étage 4 : une fiche de type 0 (aucun ennemi)
        e = b"".join(e[i:i + 0x48] for i in range(0, len(e) - 0x47, 0x48) if i not in junk)
        say(f"q{n} étage {floor} : {len(junk)} fiche(s) d'ennemi de type 0 retirée(s)")
    S = {nm + "o.dat": o, nm + "e.dat": e, nm + ".evt": blocks.get((3, floor), bytes(16))}
    with Rules(labels):
        objs, enes, evt = zone190.zone_set(S, mapdir, floor, MAPS[var], nm, nm, say)
    if count(b"".join(objs), zone216.QUEST_COL_A) != k:
        raise SystemExit(f"q{n} étage {floor} : {k} TObjQuestColALock2, {count(b''.join(objs), zone216.QUEST_COL_A)} gardés")
    if floor <= 2 and count(o, FOG):
        say(f"q{n} étage {floor} : {count(o, FOG)} TObjFogCollisionSwitch (0x18) retirés (Temple : pas de règle)")
    return objs, enes, evt


def boss(n, blocks, floor, gc_floor, mapdir, labels, say):
    """Arène : les placements de la quête, convertis comme ceux du jeu libre (zone190.boss_set), à l'étage DC."""
    _f, var, mp, _s = BOSS_FLOORS[floor]
    nm = f"q{n}_{floor}"
    S = {nm + "o.dat": arena_exit(blocks[(1, gc_floor)]), nm + "e.dat": blocks[(2, gc_floor)],
         nm + ".evt": blocks.get((3, gc_floor), bytes(16))}
    with Rules(labels), zone190.one_route((_f, var, mp, nm)):
        objs, enes, evt, _t = zone164.route(S, mapdir, 0, say)
    return objs, zone164.to_floor(enes, floor), evt


def gc_floor(floor):
    back = {v: k for k, v in quest216.FLOOR_MAP.items()}
    return back.get(floor, floor)


def quest_dat(n, blocks, floors, mapdir, labels, say):
    """.dat DC : Labo, puis chaque étage désigné par le script ({étage DC: variante})."""
    objs, cnt = zone194.labo_objects(blocks[(1, 0)])
    npcs, talk = zone216.labo_npcs(blocks[(2, 0)])
    say(f"q{n} étage 0 (Labo) : {sum(cnt.values())} objets GC -> {len(objs)}, {len(npcs)} PNJ dont parlants "
        + ", ".join(f"{t:#x} talk {m} étiquette {lab}" for t, m, lab in talk))
    dat = zone144.dat_block(1, 0, b"".join(objs)) + zone144.dat_block(2, 0, b"".join(npcs))
    for floor in sorted(f for f in floors if f):
        g = gc_floor(floor)
        if (1, g) not in blocks:
            raise SystemExit(f"q{n} : étage {floor:#x} désigné, aucun placement (bloc GC {g})")
        o, e, evt = (boss(n, blocks, floor, g, mapdir, labels, say) if floor in BOSS_FLOORS
                     else field(n, blocks, floor, floors[floor], mapdir, labels, say))
        dat += zone144.dat_block(1, floor, b"".join(o)) + zone144.dat_block(2, floor, b"".join(e))
        dat += zone144.dat_block(3, floor, evt)
    left = sorted({f for _k, f in blocks} - {gc_floor(f) for f in floors})
    if left:
        say(f"q{n} : blocs d'étages GC {left} laissés (aucun map_designate_ex)")
    return dat + bytes(16)


# ---------------------------------------------------------------------------------------------
# Script, fichiers, menu
# ---------------------------------------------------------------------------------------------

def script(n, q, fmts, say):
    t = quest216.translate(q, fmts, quest216.end_flag(n))
    k = quest216.check(bytes(t.code), t.labels, fmts)
    floors = {f: v for f, _z, v in zone216.designated(t, fmts)}
    for f, v in floors.items():
        if f and f not in BOSS_FLOORS and v not in MAPS:
            raise SystemExit(f"q{n} : étage {f:#x} en variante {v}, sans carte")
        if f in BOSS_FLOORS and v != BOSS_FLOORS[f][1]:
            raise SystemExit(f"q{n} : arène {f:#x} en variante {v}")
    if floors.get(0) != 1:
        raise SystemExit(f"q{n} : le Labo (étage 0, variante 1) n'est pas désigné")
    say(f"q{n} « {q.title} » : script GC {len(q.code)} octets -> DC {len(t.code)} octets, {k} instructions, "
        f"{sum(o != 0xFFFFFFFF for o in t.labels)} étiquettes ; étages {[hex(f) for f in sorted(floors)]}")
    quest216.say_report(t, say)
    return t, floors


def files(n, q, t, dat):
    title, short, long_ = zone216.dc_texts(q)
    hq = quest216.Quest.__new__(quest216.Quest)
    hq.title, hq.short, hq.long, hq.number = title, short, long_, q.number
    add = {f"/PSO/{name(n).upper()}_J.DAT": dat}
    for i, l in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{name(n).upper()}_{l}.BIN"] = quest216.dc_bin(bytes(t.code), t.labels, i, hq)
    return add


class After:
    """zone167.append_menu insère après zone154.QUEST.name."""
    def __init__(self, nm):
        self.name = nm


def menu(rep, quests, say):
    """QtOffTitleList des 5 langues : les entrées à la suite de la Tour, drapeaux en chaîne."""
    zone167 = zone216.zone167
    old, out, ranks = zone154.QUEST, {}, []
    try:
        for p, b in rep.items():
            if "QTOFFTITLELIST" not in p:
                continue
            prev = zone184.QUEST.name
            for n, q in quests:
                zone154.QUEST = After(prev)
                title, short, long_ = zone216.dc_texts(q)
                b, k = zone167.append_menu(b, zone144.Quest(name=name(n), title=title, short=short, long=long_))
                b = bytearray(b)
                struct.pack_into("<hh", b, k * 0x1D8 + 0x1D0, *menu_flags(n))
                b = bytes(b)
                ranks.append(k)
                prev = name(n)
            out[p] = b
    finally:
        zone154.QUEST = old
    if len(out) != len(zone144.LANGS):
        raise SystemExit(f"menus trouvés : {sorted(out)}")
    say(f"menu de la guilde : {len(quests)} quêtes du Labo aux rangs {min(ranks)} à {max(ranks)}, après "
        f"{zone184.QUEST.name} ; 5-1 toujours, puis chacune après la fin de la précédente (0x213 + 2k)")
    return out


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        fmts, done = zone144.op_formats(rom), []
        for n in QUESTS:
            q, blocks = zone216.source(n)
            t, floors = script(n, q, fmts, say)
            dat = quest_dat(n, blocks, floors, mapdir, t.labels, say)
            more = files(n, q, t, dat)
            if set(more) & (set(add) | set(iso.files)):
                raise SystemExit(f"q{n} : fichier déjà présent")
            add.update(more)
            done.append((n, q))
            say(f"quête {name(n)} : .dat {len(dat)} octets, .bin {len(more[f'/PSO/QUEST/{name(n).upper()}_E.BIN'])} octets")
        rep.update(menu(rep, done, say))
        return add, rep
    return run


def check_quest(base):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_files(iso, rom, say)
    return run


def objects(o):
    return [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)]


def check_one(iso, rom, fmts, n, say):
    q, blocks = zone216.source(n)
    nm = name(n).upper()
    be = iso.read_file(f"PSO/QUEST/{nm}_E.BIN")
    langs = all((lambda b: b[:0x10] + b[0x11:] == be[:0x10] + be[0x11:] and b[0x10] == i)(
        iso.read_file(f"PSO/QUEST/{nm}_{l}.BIN")) for i, l in enumerate(zone144.LANGS))
    dq = quest216.Quest(be)
    try:
        k, good = quest216.check(dq.code, dq.labels, fmts), True
    except SystemExit as e:
        k, good = 0, False
        say(f"  {e}")
    t = quest216.translate(q, fmts, quest216.end_flag(n))
    same = bytes(t.code) + bytes(-len(t.code) % 4) == dq.code and t.labels == dq.labels
    floors = {f: v for f, _z, v in zone216.designated(t, fmts)}
    blk = {(a, f): d for a, f, d in zone144.parse_dat(iso.read_file(f"{zone154.OURS or '/PSO'}/{nm}_J.DAT"))}
    want_blk = sorted([(1, 0), (2, 0)] + [(a, f) for f in floors if f for a in (1, 2, 3)])
    want = sorted((zone216.NPC_TYPES[(t_, r)], m, lab) for t_, r, m, lab in zone216.npc_talk(blocks[(2, 0)])
                  if int(m) in zone216.TALK and lab > 0)
    got = sorted((t_, m, lab) for t_, _r, m, lab in zone216.npc_talk(blk[(2, 0)]))
    gc_cols, dc_cols, gc_caps, dc_caps = [], [], 0, []
    for f in floors:
        if not f:
            continue
        g = gc_floor(f)
        for x in objects(blocks[(1, g)]):
            t_ = struct.unpack_from("<H", x)[0]
            gc_cols += [struct.unpack_from("<I", x, 0x34)[0]] if t_ == zone216.ALOCK2 else []
            gc_caps += t_ == CAPSULE
        for x in objects(blk.get((1, f), b"")):
            t_ = struct.unpack_from("<H", x)[0]
            dc_cols += [struct.unpack_from("<I", x, 0x34)[0]] if t_ == zone216.QUEST_COL_A else []
            dc_caps += [struct.unpack_from("<i", x, 0x34)[0]] if t_ == COMPUTER else []
        ens = blk.get((2, f), b"")
        if {struct.unpack_from("<H", ens, i + 8)[0] for i in range(0, len(ens), 0x48)} - {f}:
            good = False
            say(f"  q{n} étage {f:#x} : ennemis à un autre étage")
    labs = all(c == 0 or (c < len(dq.labels) and dq.labels[c] != 0xFFFFFFFF) for c in dc_caps + dc_cols)
    dgood = (sorted(blk) == want_blk and got == want and sorted(gc_cols) == sorted(dc_cols) and gc_caps == len(dc_caps)
             and labs)
    say(f"  {name(n)} : 5 langues {'oui' if langs else 'NON'} ; script {k} instructions conforme {'oui' if good else 'NON'}, "
        f"identique à la traduction {'oui' if same else 'NON'} ; étages {[hex(f) for f in sorted(floors)]} ; PNJ parlants "
        f"{len(got)}/{len(want)} ; sphères 0x15 {len(dc_cols)}/{len(gc_cols)} ; terminaux 0x8B {len(dc_caps)}/{gc_caps} "
        f"(étiquettes {sorted(set(c for c in dc_caps if c))}) : {'oui' if dgood else 'NON'}")
    return langs and good and same and dgood


def check_files(iso, rom, say):
    """Relu dans l'image : chaque quête (5 .bin, script, .dat), puis le menu (ordre et drapeaux)."""
    fmts = zone144.op_formats(rom)
    ok = all([check_one(iso, rom, fmts, n, say) for n in QUESTS])
    rel = iso.read_file("PSO/QTOFFTITLELIST_E.REL")
    names = [rel[i * 0x1D8 + 0x1C0:i * 0x1D8 + 0x1D0].split(b"\0")[0].decode() for i in range(len(rel) // 0x1D8)]
    want = [zone184.QUEST.name] + [name(n) for n in QUESTS]
    k = names.index(want[0]) if want[0] in names else -1
    flags = [struct.unpack_from("<hh", rel, (k + 1 + i) * 0x1D8 + 0x1D0) for i in range(len(QUESTS))] if k >= 0 else []
    mgood = k >= 0 and names[k:k + len(want)] == want and flags == [menu_flags(n) for n in QUESTS] and len(names) <= 64
    say(f"  menu : {len(names)} entrées ; {', '.join(want[1:3])}… après {want[0]} au rang {k + 1}, drapeaux en chaîne : "
        f"{'oui' if mgood else 'NON'}")
    return ok and mgood


# ---------------------------------------------------------------------------------------------

def configure(work, gc=None):
    keep = zone216.quest_files, zone216.check_quest
    zone216.quest_files = zone216.check_quest = lambda base: base       # la 5-1 seule de la 216 : remplacée par les dix
    try:
        zone234.configure(work, gc)
    finally:
        zone216.quest_files, zone216.check_quest = keep
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone217-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
