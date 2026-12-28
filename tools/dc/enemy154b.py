#!/usr/bin/env python3
"""Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md): real Episode II enemies of the GC Mountain
(jungle04) on the DC: 0xD5 Merillia / Meriltas, 0xD9 Gee, 0xD4 Sinow Berill (ext/enemy154b/).

Selftest (no disc data): each class of ext/enemy154b/ is compiled by mwshc with bp154b.cpp and its own
selftest_<class>.cpp (stubs of the game functions), linked at 0x10001000 and run under qemu-sh4 (user mode).

Build (both discs): converts what cannot be versioned, then a GD-ROM image of an offline quest in zone 0x12
(phase 152, map jungle04 of the GC) where the GC enemies of this lot are the real ones:
  1. models:   gsl_jungle04.gsl of the GC disc -> bm_ene_re8_merill_lia.bml, bm_ene_me1_gee.bml,
               bm_ene_me3_stelthshinowa.bml -> DC BML by tools/convert (cli.py conv: NJ, NJM, GJ -> chunk NJ,
               GVM -> PVM), ".gj" entries renamed ".nj" -> /PSO/ZONE154B_MERIL.BML, ZONE154B_GEE.BML,
               ZONE154B_BERIL.BML (loaded by name by the classes);
  2. combat:   BattleParamEntry_lab.dat (GC, Episode II offline): the entries of the five variants (indices of
               the "@bp154b" line of ext/enemy154b/bp154b.cpp), 4 difficulties -> gc_bp154b.cpp
               (ext154b_bp_table), same layout as the DC (checked on the Episode I file of both discs);
  3. sounds:   the "@se154b" lines of the classes (GC ids, set 12 = Jungle) added to bank 3 of SE_DUEL02.MLT
               (Temple bank, the zone 0x12 bank of phase 152) by tools/convert se-add at 11 025 Hz, after
               padding entries (copies of one SOSP entry, no sample data) so that they get the ids
               0x30060.. reserved for this lot -> /PSO/SE_JUNGLE.MLT;
  4. code:     tools/dc/relocate.py on a copy of ext/zone152/zones.json whose zone 0x12 enemy tables point
               to ext154b_enemy_create / ext154b_enemy_assets (ext/enemy154b/zone154b.cpp: Temple enemies +
               0xD4, 0xD5, 0xD9), with ext/zone152 core (area init, objects, light, music) and
               ext/enemy154b/core.json;
  5. quest:    the quest of tools/dc/zone152.py (machinery kept) with the GC enemies 0xD4, 0xD5, 0xD9 kept
               as they are (param6, GC parameters, height: the Gee fly), Gibbons and Gibbles replaced as in
               phase 152;
  6. image:    tools/dc/gdi_build.py from the input CDI, read back, checks, budget (heap, VRAM, sound RAM).

Usage:
  python3 -I tools/dc/enemy154b.py --selftest WORK_DIR [--only merillia,gee,berill]
  python3 -I tools/dc/enemy154b.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
Outputs contain both games: keep them out of the repository.
"""
import argparse
import csv
import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "enemy154b"
CLASSES = ["merillia", "gee", "berill"]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def sha1(b):
    return hashlib.sha1(b).hexdigest()


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4
# ---------------------------------------------------------------------------------------------

SELFTEST_START = """\t.text
\t.global _start
_start:\tmov\t#0,r0
\tlds\tr0,fpscr
\tmov.l\tL_main,r0
\tmov.l\tL_buf,r4
\tjsr\t@r0
\tnop
\tmov\tr0,r6
\tshll2\tr6
\tmov\t#4,r3
\tmov\t#1,r4
\tmov.l\tL_buf,r5
\ttrapa\t#0x13
\tmov\t#1,r3
\tmov\t#0,r4
\ttrapa\t#0x11
\t.balign 4
L_main:\t.long\t_selftest_main
L_buf:\t.long\tselftest_buf
\t.section .bss.buf,"aw",@nobits
\t.balign 4
selftest_buf:\t.zero\t4096
"""


def selftest_one(work, cls):
    """<cls>.cpp + bp154b.cpp + selftest_<cls>.cpp under qemu-sh4: ([(case, ok)], stubs, expected) or an error."""
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work) / f"selftest-{cls}"
    d.mkdir(parents=True, exist_ok=True)
    os.environ["EXT_TMP"] = str(d)
    names = [f"{cls}.cpp", "bp154b.cpp", f"selftest_{cls}.cpp"]
    objs, glob, undef, allowed_at = [], set(), set(), {}
    funcs = {int(r["address"], 16): r["name"] for r in csv.DictReader(open(ROOT / "symbols" / "functions.csv"))}
    for i, name in enumerate(names):
        src = EXT / name
        if not src.exists():
            return f"{name} absent"
        tmp = d / f"src{i}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        mwc.compile_source(src, [], str(tmp))
        t, g, u = ext.object_to_asm((tmp / "out.o").read_bytes(), f"t{i}")
        (d / f"s{i}.s").write_text(t)
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / f"s{i}.o"), str(d / f"s{i}.s")])
        objs.append(str(d / f"s{i}.o"))
        glob |= set(g)
        undef |= u
        if i < 2:
            allowed_at.update({n: v for n, v in ext.at_syms(src.read_text()).items() if v in funcs})
    (d / "start.s").write_text(SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    stubs = sorted(undef - glob)
    allowed = {"_" + n for n in funcs.values()} | set(allowed_at)
    bad = sorted(set(stubs) - allowed)
    if bad:
        return f"symboles sans bouchon qui ne sont pas des fonctions du jeu : {bad}"
    ld = ["ENTRY(_start)", "SECTIONS {", " .all 0x10001000 : { *start.o(.text) *(.text.*) *(.rodata.*) *(.data.*)"
          " *(.bss.*) . = ALIGN(4); }", "}"] + [f"{ext.asm_name(n)} = _stub_generic;" for n in stubs]
    (d / "t.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(d / "t.ld"), "-o", str(d / "t.elf"), str(d / "start.o"), *objs])
    ext.run(["sh-elf-objcopy", "-O", "binary", str(d / "t.elf"), str(d / "t.bin")])
    b = (d / "t.bin").read_bytes()
    eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, 0x10001000, 52, 0, 0, 52,
                     32, 1, 40, 0, 0)
    ph = struct.pack("<8I", 1, 0x1000, 0x10001000, 0x10001000, len(b), len(b), 7, 0x1000)
    (d / "t.exe").write_bytes((eh + ph).ljust(0x1000, b"\0") + b)
    (d / "t.exe").chmod(0o755)
    r = subprocess.run([qemu, str(d / "t.exe")], capture_output=True, timeout=120)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    m = re.search(r"@cases\s+(\d+)", (EXT / f"selftest_{cls}.cpp").read_text())
    return [(w >> 1, bool(w & 1)) for w in words], len(stubs), int(m.group(1)) if m else None


def report_selftest(say, cls, st):
    if st is None:
        say(f"essai sous qemu-sh4 ({cls}) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 ({cls}) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    good = not bad and (want is None or len(cases) == want)
    say(f"essai sous qemu-sh4 ({cls}.cpp + bp154b.cpp + selftest_{cls}.cpp, {nstubs} fonctions du jeu sans effet) : "
        f"{len(cases) - len(bad)}/{len(cases)} cas OK" + (f" (attendu {want})" if want is not None else "")
        + (f", en échec : {bad}" if bad else ""))
    return good


def selftest_all(work, only, say):
    ok = True
    for cls in only:
        ok &= report_selftest(say, cls, selftest_one(work, cls))
    return ok


# ---------------------------------------------------------------------------------------------
# Build: data of the discs, code, quest, GD-ROM image
# ---------------------------------------------------------------------------------------------

GSL = "gsl_jungle04.gsl"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
SE_SET, SE_BANK, SE_FIRST, SE_COUNT = 12, 3, 0x60, 16   # GC set 12 (Jungle), DC ids 0x30060..0x3006F
SE_PITCH = 0x7000                                 # 11 025 Hz (as the Dolmolm of phase 152)
QUEST_NAME, QUEST_TITLE = "zone154b", "Real Ep.II foes (B)"
TYPES_B = {0xD4: "Sinow Berill/Spigell", 0xD5: "Merillia/Meriltas", 0xD9: "Gee"}
FLYING = {0xD9}                                   # GC height kept (no floor under them on purpose)


def aloft(x):
    """GC height kept: Gee, and Sinow Berill hanging from the ceiling (param1 in [1, 2) or >= 3, GC 800F47DC)."""
    t, p1 = struct.unpack_from("<H", x)[0], struct.unpack_from("<f", x, 0x2C)[0]
    return t in FLYING or t == 0xD4 and (1 <= p1 < 2 or p1 >= 3)


SUNK = 15                                         # phase 447: floor looked for this far above a placement written under it
GIGUE = 0xDA


def from_sky(x):
    """Gi Gue that comes from the sky and flies (param1 > 0): the GC puts some over the void (q211, q494, floor 6)."""
    return struct.unpack_from("<H", x)[0] == GIGUE and struct.unpack_from("<f", x, 0x2C)[0] >= 1


def near_floor(col, x, y, z, reach=10):
    """Floor within reach of a point that falls on a seam of the collision."""
    for d in (reach / 2, reach):
        for a, b in ((d, 0), (-d, 0), (0, d), (0, -d)):
            fy = col.floor_under(x + a, y, z + b)
            if fy is not None:
                return fy
    return None


# GC enemies outside the lot: as in phase 152 (tools/dc/zone152.py ENEMIES)
OTHERS = {(0xD7, 0): 0x63, (0xD7, 1): 0x40, (0xD8, 0): 0xA4}


def tags(cls, tag):
    m = re.search(r"//\s*@" + tag + r"\s+(.+)", (EXT / f"{cls}.cpp").read_text())
    if not m:
        raise SystemExit(f"ext/enemy154b/{cls}.cpp : ligne @{tag} absente")
    return m.group(1).split()


def gc_bp_source(bp):
    """gc_bp154b.cpp: [4 difficulties][5 entries][41 words] of the GC Episode II offline file."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    line = re.search(r"@bp154b\s+(.+)", (EXT / "bp154b.cpp").read_text()).group(1).split()
    idx = [[int(x, 16) for x in e.split(",")] for e in line]
    rows, shown = [], []
    for d in range(4):
        for k, ix in enumerate(idx):
            words, base = [], 0
            for part, (size, i) in enumerate(zip(BP_SIZES, ix)):
                o = base + (d * n + i) * size
                words += struct.unpack_from(f"<{size // 4}I", bp, o)
                base += 4 * n * size
            rows.append("    " + ", ".join(f"0x{w:08X}" for w in words) + ",")
            st = struct.unpack_from("<7H", bp, (d * n + ix[0]) * 0x24)
            exp = struct.unpack_from("<I", bp, (d * n + ix[0]) * 0x24 + 0x1C)[0]
            shown.append((d, k, ix, st, exp))
    src = ("// Généré par tools/dc/enemy154b.py depuis " + BP_FILE + " (disque GC) : ne pas versionner.\n"
           "// [difficulté 0..3][Merillia, Meriltas, Gee, Sinow Berill, Sinow Spigell][stats 9, attaque 12, "
           "résistances 8, mouvement 12 mots]\n// @flags -O4\n"
           "extern \"C\" const unsigned long ext154b_gc_bp[4 * 5 * 41] = {\n" + "\n".join(rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext154b_bp_table = ext154b_gc_bp;\n")
    return src, shown


def convert_models(gc, work, cli, say):
    """GC BML -> DC BML of each class (@bml154b lines), .gj entries renamed .nj. {dc path: bytes}."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gsl, bml                       # noqa: E402
    ents = {e.name: e for e in gsl.read((gc / GSL).read_bytes())}
    out = {}
    for cls in CLASSES:
        gc_name, dc_name = tags(cls, "bml154b")[:2]
        if gc_name not in ents:
            raise SystemExit(f"{GSL} : {gc_name} absent")
        src = work / gc_name
        src.write_bytes(ents[gc_name].payload())
        tmp = work / ("conv_" + dc_name)
        cli("conv", src, tmp, "--log", work / (dc_name + ".log.json"))
        arc = bml.read(tmp.read_bytes(), False)
        renamed = []
        for e in arc.entries:
            if e.name.endswith(".gj"):
                renamed.append(e.name)
                e.name = e.name[:-3] + ".nj"
        data = bml.write(arc, False)
        back = bml.read(data, False)
        if [e.name for e in back.entries] != [e.name for e in arc.entries] or \
                any(a.payload() != b.payload() for a, b in zip(arc.entries, back.entries)):
            raise SystemExit(f"{dc_name} : relecture du BML renommé différente")
        path = "/PSO/" + dc_name.upper()
        (work / dc_name.upper()).write_bytes(data)
        out[path] = data
        say(f"modèle {cls} : {gc_name} ({len(src.read_bytes())} octets GC) -> {path} {len(data)} octets, "
            f"sha1 {sha1(data)[:12]}… ; entrées : {', '.join(e.name for e in arc.entries)}"
            + (f" ; renommées .gj -> .nj : {', '.join(renamed)}" if renamed else ""))
    return out


def build_sounds(iso, gc, work, say):
    """SE_DUEL02.MLT + padding of bank 3 up to entry 0x60 + the 16 GC sounds of the lot -> SE_JUNGLE.MLT."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt, musyx, sebank                # noqa: E402
    ids, owners = [], []
    for cls in CLASSES:
        t = [int(x, 0) for x in tags(cls, "se154b")]
        ids += t
        owners += [cls] * len(t)
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se154b, attendu {SE_COUNT}")
    m = mlt.parse(iso.read_file("PSO/SE_DUEL02.MLT"))
    u = m.bank(SE_BANK)
    n0 = len(u.sosb.entries)
    pad_src = next(e for e in u.sosb.entries if e.chunk is not None)
    for _ in range(SE_FIRST - n0):                       # padding: copies of one entry (same sample)
        e = mlt.Sosp(bytes(pad_src.raw))
        e.chunk = pad_src.chunk
        u.sosb.entries.append(e)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    rows = sebank.add_gc_sounds(m, SE_BANK, groups, gt, ids, SE_SET, pitch=SE_PITCH)
    out = mlt.build(m)
    back = mlt.parse(out)
    nb = len(back.bank(SE_BANK).sosb.entries)
    end = mlt.aica_end(m)
    if nb != SE_FIRST + SE_COUNT or [int(r["dc_id"], 16) for r in rows] != list(range(0x30060, 0x30070)):
        raise SystemExit(f"sons : banque 3 de {nb} entrées, ids {[r['dc_id'] for r in rows]}")
    say(f"sons : /PSO/SE_JUNGLE.MLT = SE_DUEL02.MLT, banque 3 : {n0} entrées + {SE_FIRST - n0} de bourrage "
        f"(copies de l'entrée {u.sosb.entries.index(pad_src)}, sans échantillon) + {SE_COUNT} sons GC (jeu {SE_SET}, "
        f"11 025 Hz) = {nb} ; {len(out)} octets ; fin AICA {end:#x}")
    for r, cls in zip(rows, owners):
        say(f"  {cls:8} GC {r['game_id']:>10} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    return out, end, n0


def work_manifest(work, zone152, gen_sources):
    """Copy of ext/zone152/zones.json: zone 0x12 enemy tables -> ext154b_*, sources of this lot included."""
    import json
    man = json.loads(zone152.MANIFEST.read_text())
    n = 0
    for t in man["tables"]:
        for e in t.get("entries", {}).values():
            for k, v in e.get("words", {}).items():
                if v in ("&ext152_enemy_create", "&ext152_enemy_assets"):
                    e["words"][k] = v.replace("ext152_", "ext154b_")
                    n += 1
    if n != 2:
        raise SystemExit(f"zones.json : {n} mots de table d'ennemis remplacés (attendu 2)")
    g = {"name": "enemy154b-gc", "comment": "généré par tools/dc/enemy154b.py", "base": man["base"],
         "limit": man["limit"], "stub_at": man["stub_at"], "sources": [str(s) for s in gen_sources],
         "include": [str(zone152.MANIFEST.parent / "core.json"), str(EXT / "demo.json")]}
    (work / "gen154b.json").write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n")
    man["include"] = [str((zone152.MANIFEST.parent / "../zones148/ext.json").resolve()), str(work / "gen154b.json")]
    p = work / "zones.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return zone152.relocate.load_manifest(p)


def check_tables(reloc, img, say):
    """ext154b_enemy_create / ext154b_enemy_assets (as the stub leaves them) against the image."""
    pk = (reloc / "ext" / "package.bin").read_bytes()
    _m, _v, base, size, _b, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    pay = pk[32 + 8 * n:32 + 8 * n + size]
    sym = {}
    for line in (reloc / "ext" / "ext.map").read_text().splitlines():
        v, nm = line.split()[:2]
        sym[nm.lstrip("_")] = int(v, 16)
    LOAD = 0x8C010000
    rd = lambda a, k: pay[a - base:a - base + k] if base <= a < base + size else img[a - LOAD:a - LOAD + k]
    u32 = lambda a: struct.unpack("<I", rd(a, 4))[0]
    ok = True
    for name, tab, entry, end_word, extra in (
            ("ext154b_enemy_create", 0x8C2FA298, 16, 0xFFFF,
             [(0xD4, sym.get("ext154b_berill_create")), (0xD5, sym.get("ext154b_merillia_create")),
              (0xD9, sym.get("ext154b_gee_create"))]),
            ("ext154b_enemy_assets", 0x8C2FA8A4, 8, 0,
             [(sym.get(f"ext154b_{c}_load_assets"), sym.get(f"ext154b_{c}_release_assets"))
              for c in ("berill", "merillia", "gee")])):
        k = 0
        while u32(tab + k * entry) != end_word:
            k += 1
        a = sym[name]
        same = rd(a, k * entry) == img[tab - LOAD:tab - LOAD + k * entry]
        got = [tuple(struct.unpack("<2I", rd(a + (k + j) * entry, 8))) for j in range(len(extra))]
        end = struct.unpack("<I", rd(a + (k + len(extra)) * entry, 4))[0] == end_word
        good = same and got == extra and end and None not in sum(extra, ())
        ok &= good
        say(f"- {name} ({a:08X}) : {k} entrées identiques à {tab:08X} : {'oui' if same else 'NON'} ; ajouts "
            + ", ".join(f"{x[0]:#x}/{x[1]:08X}" for x in got) + f" ; fin : {'oui' if end else 'NON'}")
    kids = struct.unpack("<I", rd(sym["ext154b_enemy_create"] + 6 * 16 + 12, 4))[0]
    ok &= kids == 4
    say(f"- 0xD4 : {kids} enfants (table GC 804991A8 : 4)")
    return ok, sym


def ext_sizes(reloc, say):
    """Code + data of each source of the lot in the extension (ext.map of relocate)."""
    syms = []
    for line in (reloc / "ext" / "ext.map").read_text().splitlines():
        if "(jeu)" in line:
            continue
        v, nm = line.split()[:2]
        syms.append((int(v, 16), nm))
    return syms


def convert_enemies(e):
    """GC enemy set -> DC: the lot kept (type, param1..6, height), others replaced as in phase 152."""
    out, cnt = [], {}
    for i in range(0, len(e) - 0x47, 0x48):
        x = bytearray(e[i:i + 0x48])
        t, p6 = struct.unpack_from("<H", x)[0], struct.unpack_from("<h", x, 0x40)[0]
        kids = struct.unpack_from("<H", x, 6)[0]
        if t in TYPES_B:
            new = t
            struct.pack_into("<HHHHHH", x, 0, t, 0, 0, kids, 0x11, 0)
        elif (t, p6) in OTHERS:
            new = OTHERS[(t, p6)]
            struct.pack_into("<HHHHHH", x, 0, new, 0, 0, 0, 0x11, 0)
            struct.pack_into("<5f", x, 0x2C, 0, 0, 0, 0, 0)
            struct.pack_into("<hh", x, 0x40, 0, 0)
        else:
            raise SystemExit(f"ennemi GC {t:#x} (param6 {p6}) sans règle")
        struct.pack_into("<I", x, 0x44, 0)
        cnt[(t, p6, new)] = cnt.get((t, p6, new), 0) + 1
        out.append(bytes(x))
    return out, cnt


BOX_TYPES = {0x0161}                 # objects dropped when they have no floor on the DC (GC rocks not placed)


def settle(zone144, mapdir, base, objs, enes, exits):
    """Placements of one map put on its floor: (objects, trigger of the exit, snapped, high, nofloor); enes is edited."""
    rms = zone144.rooms((mapdir / f"{base}N.REL").read_bytes())
    col = zone144.Collision((mapdir / f"{base}C.REL").read_bytes())
    snapped, high = [], []
    for k, x in enumerate(enes):
        t = struct.unpack_from("<H", x)[0]
        room = struct.unpack_from("<H", x, 0xC)[0]
        ex, ey, ez = struct.unpack_from("<3f", x, 0x14)
        wx, wz = zone144.to_world(rms[room], ex, ez)
        fy = col.floor_under(wx, rms[room][1] + ey + 5, wz)
        if fy is None and not aloft(x):
            fy = near_floor(col, wx, rms[room][1] + ey + 5, wz)
            if fy is None:                        # phase 447 (q235, q438): written 6 to 8 units under the floor, put on it
                fy = col.floor_under(wx, rms[room][1] + ey + SUNK, wz)
                if fy is not None:
                    enes[k] = x[:0x18] + struct.pack("<f", fy - rms[room][1]) + x[0x1C:]
                    snapped.append((k, t, room, round(ey, 1), round(fy - rms[room][1], 1)))
                    continue
        if aloft(x) or fy is None and from_sky(x):
            high.append((k, t, room, round(ey, 1), None if fy is None else round(fy - rms[room][1], 1)))
            continue
        if fy is None:
            raise SystemExit(f"ennemi {k} : pas de sol sous ({wx:.0f}, {wz:.0f})")
        if abs(fy - (rms[room][1] + ey)) > 10:
            b = bytearray(x)
            struct.pack_into("<f", b, 0x18, fy - rms[room][1])
            enes[k] = bytes(b)
            snapped.append((k, t, room, round(ey, 1), round(fy - rms[room][1], 1)))
    nofloor = []
    for k, x in enumerate(objs):
        if struct.unpack_from("<H", x)[0] not in BOX_TYPES:
            continue
        room = struct.unpack_from("<H", x, 0xC)[0]
        ox, oy, oz = struct.unpack_from("<3f", x, 0x10)
        wx, wz = zone144.to_world(rms[room], ox, oz)
        fy = col.floor_under(wx, rms[room][1] + oy + 5, wz)
        if fy is None or abs(fy - (rms[room][1] + oy)) > 10:
            nofloor.append((k, room, round(ox), round(oy), round(oz)))
    objs = [x for k, x in enumerate(objs) if k not in {n[0] for n in nofloor}]
    room, (x, y, z) = exits[0]
    wx, wz = zone144.to_world(rms[room], x, z)
    trigger = (int(round(wx)), int(round(rms[room][1] + y)), int(round(wz)))
    return objs, trigger, snapped, high, nofloor


def write_quest(zone152, iso, rom, dat, code, table, quest):
    """Files of the quest: (added, replaced, rank in the menus)."""
    zone144, rd = zone152.zone144, iso.read_file
    add = {f"/PSO/{quest.name.upper()}_J.DAT": dat}
    for i, l in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{quest.name.upper()}_{l}.BIN"] = zone144.quest_bin(code, table, i, quest)
    rep, slots = {}, {}
    for l in zone144.LANGS:
        rep[f"PSO/QTOFFTITLELIST_{l}.REL"], slots[l] = zone144.patch_menu(rd(f"PSO/QTOFFTITLELIST_{l}.REL"), quest)
    fmts = zone144.op_formats(rom)
    for p in sorted(iso.files):
        if p.startswith("/PSO/QUEST/") and p.endswith(".BIN"):
            for _, _, op, _, args in zone144.disasm(rd(p), fmts):
                if op == 0xEB and args[0] == zone152.MUSIC:
                    raise SystemExit(f"{p} utilise enable_bgmctrl {zone152.MUSIC}")
    return add, rep, slots


def quest_files(zone152, iso, rom, mapdir, objs, enes, evt, exits, quest):
    """zone152.quest_files with the GC height of the flying enemies kept (and a quest of its own)."""
    zone144 = zone152.zone144
    rd = iso.read_file
    zone144.check_ops(zone144.op_formats(rom))
    ccol = zone144.Collision(rd("PSO/SCENE/MAP_CITY00_00C.REL"))
    crms = zone144.rooms(rd("PSO/SCENE/MAP_CITY00_00N.REL"))
    cobj, warp, nnpc = zone152.city_layout(rd("PSO/SET/MAP_CITY00_00O.DAT"), rd("PSO/SET/MAP_CITY00_00E.DAT"),
                                          ccol, crms)
    objs, trigger, snapped, high, nofloor = settle(zone144, mapdir, "MAP_JUNGLE04_00", objs, enes, exits)
    F = zone152.FLOOR
    dat = zone144.dat_block(1, 0, b"".join(cobj)) + zone144.dat_block(2, 0, rd("PSO/SET/MAP_CITY00_00E.DAT"))
    dat += zone144.dat_block(1, F, b"".join(objs)) + zone144.dat_block(2, F, b"".join(enes))
    dat += zone144.dat_block(3, F, evt) + bytes(16)
    code, table = zone152.script(trigger)
    add, rep, slots = write_quest(zone152, iso, rom, dat, code, table, quest)
    return add, rep, dict(warp=warp, npcs=nnpc, city_objs=len(cobj), trigger=trigger, slots=slots, snapped=snapped,
                          high=high, nofloor=nofloor)


def check_quest(zone152, iso, rom, quest, say):
    """Quest read back from the image: script, .dat blocks, placements (the lot kept, heights), menus."""
    zone144 = zone152.zone144
    fmts = zone144.op_formats(rom)
    names = {v[0]: k for k, v in zone144.OPS.items()}
    ok = True
    binj = iso.read_file(f"PSO/QUEST/{quest.name.upper()}_E.BIN")
    for i, l in enumerate(zone144.LANGS):
        b = iso.read_file(f"PSO/QUEST/{quest.name.upper()}_{l}.BIN")
        ok &= b[:0x10] + b[0x11:] == binj[:0x10] + binj[0x11:] and b[0x10] == i
    prog = zone144.disasm(binj, fmts)
    head, tab = struct.unpack_from("<2I", binj, 0)
    if prog[-1][2] == 0 and not any(binj[head + prog[-1][1]:tab]):
        prog = prog[:-1]
    known = all(op in names or op == 0 for _, _, op, _, _ in prog)
    ok &= known
    say(f"  script : {len(binj)} octets, {len(prog)} instructions, opcodes connus : {'oui' if known else 'NON'} ; "
        f"map_designate_ex : {sum(1 for x in prog if names.get(x[2]) == 'map_designate_ex')}")
    blocks = zone144.parse_dat(iso.read_file(f"PSO/{quest.name.upper()}_J.DAT"))
    col = zone144.Collision(iso.read_file("PSO/SCENE/MAP_JUNGLE04_00C.REL"))
    rms = zone144.rooms(iso.read_file("PSO/SCENE/MAP_JUNGLE04_00N.REL"))
    F = zone152.FLOOR
    for k, f, d in blocks:
        if f != F or k != 2:
            continue
        types, far, high = {}, 0, 0
        for i in range(0, len(d), 0x48):
            t = struct.unpack_from("<H", d, i)[0]
            types[t] = types.get(t, 0) + 1
            room = struct.unpack_from("<H", d, i + 0xC)[0]
            x, y, z = struct.unpack_from("<3f", d, i + 0x14)
            wx, wz = zone144.to_world(rms[room], x, z)
            fy = col.floor_under(wx, rms[room][1] + y + 5, wz)
            dy = 1e9 if fy is None else abs(fy - (rms[room][1] + y))
            if t in FLYING:
                high += 1
            else:
                far += dy > 10
        ok &= far == 0 and types.get(0xD4) == 2 and types.get(0xD5) == 10 and types.get(0xD9) == 4
        say(f"  étage {f:#x} ennemis : {len(d) // 0x48} ({', '.join(f'{t:#x}×{n}' for t, n in sorted(types.items()))}) ; "
            f"au sol à moins de 10 : {'tous' if far == 0 else f'{far} NON'} (hors {high} Gee en l'air, hauteur GC)")
    evt = [d for k, f, d in blocks if k == 3 and f == F]
    ok &= len(evt) == 1
    if len(evt) == 1:
        say(f"  événements : {len(zone152.evt_check(evt[0]))}, opcodes et types de la table DC")
    menu = True
    for l in zone144.LANGS:
        rel = iso.read_file(f"PSO/QTOFFTITLELIST_{l}.REL")
        root = zone144.rel_root(rel)
        ptr, count = struct.unpack_from("<2I", rel, root)
        hit = [i for i in range(count) if rel[ptr + i * 0x1D8 + 0x1C0:ptr + i * 0x1D8 + 0x1D0].split(b"\0")[0]
               == quest.name.encode()]
        menu = menu and len(hit) == 1
    ok &= menu
    say(f"  menus : {quest.name} dans les 5 QTOFFTITLELIST : {'oui' if menu else 'NON'}")
    return ok


def build(a, say):
    zone152 = _load("zone152")
    zone144, cdi_iso, gdi_build = zone152.zone144, zone152.cdi_iso, zone152.gdi_build
    gdi = pathlib.Path(os.path.expanduser(a.gdi)).resolve()
    work = pathlib.Path(os.path.expanduser(a.work)).resolve() if a.work else gdi.parent / "enemy154b-work"
    for p in (gdi, work):
        if str(p).startswith(str(EP2) + os.sep) or str(p).startswith(str(ROOT) + os.sep):
            raise SystemExit(f"{p} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    gc = pathlib.Path(os.path.expanduser(a.gc_files)).resolve()
    src = os.path.expanduser(a.cdi)
    rom = open(a.rom, "rb").read()
    iso = cdi_iso.CdiIso(src)
    img = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gsl                              # noqa: E402

    if not selftest_all(work, CLASSES, say):
        raise SystemExit("essai sous qemu-sh4 en échec")

    # 1. map (as phase 152)
    mapdir = work / "map"
    if mapdir.exists():
        shutil.rmtree(mapdir)
    out = zone152.cli("map", gc / "Scene", zone152.MAP, mapdir, "--budget", hex(zone152.DBUF),
                      "--log", work / "map-log.json")
    say("carte : " + out.strip().splitlines()[-1])
    if sorted(p.name for p in mapdir.iterdir()) != sorted(zone152.MAP_FILES):
        raise SystemExit("carte : fichiers inattendus")

    # 2. models
    models = convert_models(gc, work, zone152.cli, say)

    # 3. combat parameters (+ check of the layout on the Episode I file of both discs)
    dc_bp = iso.read_file("PSO/BATTLEPARAMENTRY.DAT")
    gc_bp1 = (gc / "BattleParamEntry.dat").read_bytes()
    same = sum(dc_bp[i * 0x24:(i + 1) * 0x24] == gc_bp1[i * 0x24:(i + 1) * 0x24] for i in range(0x60))
    say(f"BattleParam : BattleParamEntry.dat DC et GC (épisode I) : {len(dc_bp)} / {len(gc_bp1)} octets, "
        f"{same}/96 entrées de stats identiques (normal) : même disposition")
    bsrc, shown = gc_bp_source((gc / BP_FILE).read_bytes())
    (work / "gc_bp154b.cpp").write_text(bsrc)
    names = ["Merillia", "Meriltas", "Gee", "Sinow Berill", "Sinow Spigell"]
    for d, k, ix, st, exp in shown:
        say(f"  BP GC difficulté {d} {names[k]:13} (indices {','.join(f'{x:#x}' for x in ix)}) : ATP {st[0]} MST {st[1]} "
            f"EVP {st[2]} PV {st[3]} DFP {st[4]} ATA {st[5]} LCK {st[6]} ; EXP {exp}")

    # 4. light (as phase 152), sounds, music
    lsrc, _ = zone152.gc_light_source((gc / "lightentry.bin").read_bytes())
    (work / "gc_light.cpp").write_text(lsrc)
    mlt_data, mlt_end, n0 = build_sounds(iso, gc, work, say)
    (work / "SE_JUNGLE.MLT").write_bytes(mlt_data)
    adx = (gc / zone152.ADX_GC).read_bytes()

    # 5. code
    man = work_manifest(work, zone152, [work / "gc_light.cpp", work / "gc_bp154b.cpp",
                                        EP2 / "ext" / "enemy145" / "move_dc.cpp"])
    reloc = work / "reloc"
    say("déplacement (tools/dc/relocate.py, copie de ext/zone152/zones.json) :")
    zone152.relocate.build(man, reloc, say=say)
    say("tables de ext/enemy154b/zone154b.cpp :")
    ok, sym = check_tables(reloc, img, say)
    say("essai sous qemu-sh4 des fonctions de zone :")
    q = zone152.qemu_test(work, reloc, sym, say)
    if not ok or q is False:
        raise SystemExit("tables ou essai qemu-sh4 en échec")
    syms = ext_sizes(reloc, say)

    # 6. quest
    S = {}
    for g in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl"):
        for e in gsl.read((gc / g).read_bytes()):
            S[e.name] = e.payload()
    o, e, evt = S[zone152.SET + "o.dat"], S[zone152.SET + "e.dat"], S[zone152.SET + ".evt"]
    zone152.evt_check(evt)
    objs, _, _, _, exits = zone152.convert_sets(o, b"")
    enes, ecnt = convert_enemies(e)
    for (t, p6, new), k in sorted(ecnt.items()):
        say(f"  ennemi GC {t:#x} (param6 {p6}) ×{k:2} -> {new:#x}" + (" (vrai ennemi, paramètres GC gardés)"
                                                                       if t == new else ""))
    quest = zone144.Quest(name=QUEST_NAME, title=QUEST_TITLE,
                          short="Episode II on the DC:\nMerillia, Gee and\nSinow Berill (GC).",
                          long=("The GameCube Mountain\n(jungle04) in zone 0x12\nwith its real Merillia,\n"
                                "Meriltas, Gee and Sinow\nBerill. (phase 154 B)"))
    add, repl, info = quest_files(zone152, iso, rom, mapdir, objs, enes, evt, exits, quest)
    for k, t, room, y0, y1 in info["snapped"]:
        say(f"  ennemi n° {k} ({t:#x}, salle {room}) : posé au sol (y {y0} -> {y1})")
    for k, t, room, y0, fy in info["high"]:
        say(f"  Gee n° {k} (salle {room}) : hauteur GC gardée y {y0} (sol dessous : {fy})")
    for k, room, x, y, z in info["nofloor"]:
        say(f"  boîte n° {k} (salle {room}) : pas de sol dessous sur le DC, retirée")
    say(f"quête {quest.name} : sortie {info['trigger']}, menu {info['slots']}")
    repl["DP_ADDRESS.JPN"] = (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes()
    for f in zone152.MAP_FILES:
        add[f"/PSO/SCENE/{f}"] = (mapdir / f).read_bytes()
    add[zone152.SE_OUT] = mlt_data
    add[zone152.ADX_OUT] = adx
    add.update(models)

    # 7. GDI
    say("")
    say("image GDI :")
    res = gdi_build.build(cdi_iso.CdiIso(src), str(gdi), repl, add, say=say)
    ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("contrôles sur le GDI écrit :")
    back = gdi_build.GdiIso(res["gdi"])
    bj = back.read_file("DP_ADDRESS.JPN")
    ref = gdi_build.gd_fix_file("/DP_ADDRESS.JPN", repl["DP_ADDRESS.JPN"])[0]
    ok &= bj == ref
    say(f"- DP_ADDRESS.JPN relu identique à celui de l'extension : {'oui' if bj == ref else 'NON'}")
    for p, data in sorted(add.items()):
        good = back.read_file(p.lstrip("/")) == data
        ok &= good
        if not p.startswith("/PSO/QUEST/"):
            say(f"- {p} : {len(data)} octets, relu {'identique' if good else 'DIFFÉRENT'}")
    for p, data in sorted(repl.items()):
        if p != "DP_ADDRESS.JPN":
            ok &= back.read_file(p) == data
    b = cdi_iso.CdiIso(src)
    inside = [p for p in b.files if b.base <= b.files[p]["lba"] < b.end]
    fix = lambda p, blob: gdi_build.gd_fix_file(p, blob)[0]
    diff = sorted(p.lstrip("/") for p in inside if p not in back.files or fix(p, b.read_file(p)) != back.read_file(p))
    new = sorted(p.lstrip("/") for p in set(back.files) - set(b.files))
    good = diff == sorted(p.lstrip("/") for p in repl) and new == sorted(p.lstrip("/") for p in add)
    ok &= good
    say(f"- fichiers : {len(inside) - len(diff)} identiques au CDI, modifiés {len(diff)}, ajoutés {len(new)} : "
        f"{'conforme' if good else 'INATTENDU'}")
    say("- quête relue :")
    ok &= check_quest(zone152, back, rom, quest, say)
    first, last = back.free_tail()
    say(f"- secteurs libres restants : {last - first + 1}")

    # 8. budget (model of docs/11)
    say("budget (modèle de docs/11-etude-ram.md) :")
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                  # noqa: E402
    blk = zone_model.blk
    mh, _files = zone_model.map_heap(str(mapdir), "MAP_JUNGLE04_00")
    gpath = work / "GSL_VERSUS02.GSL"
    gpath.write_bytes(iso.read_file("PSO/GSL_VERSUS02.GSL"))
    gh, gv = zone_model.gsl_mem(str(gpath))
    per = {}
    for p in models:
        per[p] = zone_model.loose_mem(str(work), [p.split("/")[-1]])
    dh, dv = sum(x[0] for x in per.values()), sum(x[1] for x in per.values())
    heap = mh + blk(zone152.DBUF) + gh + dh
    vt = zone_model.tex(str(mapdir), ["MAP_JUNGLE04.PVM", "MAP_JUNGLE04_00S.PVM"])
    vram = vt + gv + dv
    for p, (h, v) in per.items():
        say(f"- {p} : tas {h} octets, VRAM {v} octets")
    say(f"- tas : carte {mh} + tampon {blk(zone152.DBUF)} + GSL du Temple {gh} + lot B {dh} = {heap} "
        f"(budget avec réserve {zone152.HEAP_Z_EXT}, marge {zone152.HEAP_Z_EXT - heap})")
    say(f"- VRAM : carte {vt} + GSL {gv} + lot B {dv} = {vram} (budget {zone152.VRAM_V}, marge {zone152.VRAM_V - vram})")
    say(f"- RAM son : fin AICA {mlt_end:#x} ; plus haute MLT du disque {zone152.AICA_MAX_DISC:#x} "
        f"(écart {mlt_end - zone152.AICA_MAX_DISC:+d}) ; fin de la RAM son {zone152.AICA_END:#x} "
        f"(marge {zone152.AICA_END - mlt_end})")
    sums = (gdi / "SHA1SUMS").read_text() if (gdi / "SHA1SUMS").exists() else ""
    say("SHA1SUMS :\n" + sums.strip())
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    return ok, work


# ---------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["build"])
    ap.add_argument("--selftest", metavar="WORK_DIR")
    ap.add_argument("--only", default=",".join(CLASSES))
    ap.add_argument("--cdi")
    ap.add_argument("--gc-files")
    ap.add_argument("--gdi", metavar="DIR")
    ap.add_argument("--work")
    ap.add_argument("--rom", default=str(ROOT / "build" / "baserom.bin"))
    a = ap.parse_args()
    only = [c for c in a.only.split(",") if c]
    if a.selftest:
        work = pathlib.Path(os.path.expanduser(a.selftest)).resolve()
        work.mkdir(parents=True, exist_ok=True)
        return 0 if selftest_all(work, only, print) else 1
    if not (a.cmd == "build" and a.cdi and a.gc_files and a.gdi):
        ap.error("build : --cdi, --gc-files et --gdi sont nécessaires (ou --selftest)")
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    ok, work = build(a, say)
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
