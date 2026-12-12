#!/usr/bin/env python3
"""Phase 154, lot A : Ul Gibbon / Zol Gibbon (GC 0xD7) et Gibbles (GC 0xD8) sur le DC (docs/dc/256a-gibbon.md).

Code : ext/enemy154a (gibbon.cpp, gibbles.cpp ; core.json seul ou inclus). Cet outil fait le reste :
  --selftest : gibbon.cpp + gibbles.cpp + selftest.cpp sous qemu-sh4 (sans disque) ;
  build      : démo = zone 0x12 de la phase 152 (tools/dc/zone152.py, importé, non modifié) où les Gibbon et le
               Gibbles du placement GC restent eux-mêmes au lieu d'être remplacés :
    1. modèles : bm_ene_bm5_gibon_u.bml et bm_ene_gibbles.bml de gsl_jungle04.gsl, tools/convert conv ->
       /PSO/ZONE154A_GIBON.BML, /PSO/ZONE154A_GIBB.BML (ordre des entrées = descripteurs des sources) ;
    2. paramètres : entrées 0x3B..0x3F de BattleParamEntry_lab.dat -> gc_bp.cpp (ext154a_bp_table) ;
    3. sons : SE_JUNGLE.MLT de la phase 152 (Dolmolm 0x30044..0x30049) + 6 entrées muettes (0x3004A..0x3004F)
       + 16 sons GC du jeu 12 (Montagne) -> ids 0x30050..0x3005F (tools/convert, appelé en bibliothèque) ;
    4. code : copie de ext/zone152/zone152.cpp avec 0xD7 et 0xD8 dans les tables de création et de ressources,
       + dolmolm.cpp, gibbon.cpp, gibbles.cpp, sources générées ; zones.json de la phase 152 ;
    5. quête zone152 (placements GC : 0xD7/0xD8 gardés avec leurs paramètres GC), GDI, relecture, budget.

  python3 -I tools/dc/enemy154a.py --selftest WORK_DIR
  python3 -I tools/dc/enemy154a.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
Les sorties contiennent les deux jeux : hors du dépôt.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "enemy154a"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


enemy145 = _load("enemy145")
zone152 = None                                # tools/dc/zone152.py, chargé par build
SELFTEST_CASES = 35

GSL = "gsl_jungle04.gsl"
MODELS = {   # BML GC -> (chemin DC, entrées dans l'ordre des descripteurs de gibbon.cpp / gibbles.cpp)
    "bm_ene_bm5_gibon_u.bml": ("/PSO/ZONE154A_GIBON.BML", ["gibon.nj", "gibonb_gibon.nj"] + [
        f"{m}_gibon.njm" for m in ("attack", "back", "damage", "dead", "fire", "hoe", "run", "wait", "walk")]),
    "bm_ene_gibbles.bml": ("/PSO/ZONE154A_GIBB.BML", ["gibb_body.nj"] + [
        f"{m}_gibb_body.njm" for m in ("attack", "damage", "dead", "guard", "jump", "kamae", "landing", "punch",
                                       "wait", "walk")]),
}
BP_FILE = "BattleParamEntry_lab.dat"
BP_ENTRIES = [0x3B, 0x3C, 0x3D, 0x3E, 0x3F]   # Ul, Zol, Gibbles (fiche, attaque 0), attaque 2, attaque 1
BP_WORDS = 41                                 # fiche 9 + attaque 12 + résistances 8 + mouvement 12
SE_SET = 12                                   # jeu de sons GC de la Montagne (zone GC 0x1A, table du DOL)
SE_PAD = 6                                    # entrées muettes 0x3004A..0x3004F
SE_IDS = [0x4003BC21, 0x4003AA22, 0x4003A523, 0x4003A824, 0x4003A826, 0x4003A828, 0x4003A529, 0x4003B22A,
          0x4003AD34, 0x4003A330, 0x4003AD32, 0x4003A82F, 0x4003AD2E, 0x4003A82D, 0x4003A333, 0x4003A82B]
SE_NAMES = ["Gibbon : pas", "Gibbon : rage", "Gibbon : cri", "Gibbon : coup reçu", "Gibbon : mort",
            "Gibbon : saut", "Gibbon : réception", "Gibbon : saut arrière", "Gibbles : coup / recul",
            "Gibbles : garde", "Gibbles : atterrissage", "Gibbles : saut", "Gibbles : coup 2 (début)",
            "Gibbles : coup 2 (image 10)", "Gibbles : mort", "Gibbles : pas"]
SE0 = 0x30050
SE_MAX = 16000                                # échantillons à 11 025 Hz (1,45 s) : la RAM son déborde sinon
KEEP = {(0xD7, 0): "Ul Gibbon", (0xD7, 1): "Zol Gibbon", (0xD8, 0): "Gibbles"}


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def selftest(work):
    """gibbon.cpp + gibbles.cpp + selftest.cpp sous qemu-sh4 : ([(cas, ok)], bouchons) ou None sans qemu-sh4."""
    import csv
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    ext = enemy145._load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work) / "selftest"
    d.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("EXT_TMP", str(d))
    objs, glob, undef = [], set(), set()
    names = ("gibbon.cpp", "gibbles.cpp", "selftest.cpp")
    for i, name in enumerate(names):
        tmp = d / f"src{i}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        mwc.compile_source(EXT / name, [], str(tmp))
        t, g, u = ext.object_to_asm((tmp / "out.o").read_bytes(), f"t{i}")
        (d / f"s{i}.s").write_text(t)
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / f"s{i}.o"), str(d / f"s{i}.s")])
        objs.append(str(d / f"s{i}.o"))
        glob |= set(g)
        undef |= u
    (d / "start.s").write_text(enemy145.SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    stubs = sorted(undef - glob)
    funcs = {int(r["address"], 16): r["name"] for r in csv.DictReader(open(ROOT / "symbols" / "functions.csv"))}
    allowed = {"_" + n for n in funcs.values()}
    for name in names[:2]:
        allowed |= {n for n, v in ext.at_syms((EXT / name).read_text()).items() if v in funcs}
    if set(stubs) - allowed:
        return f"symboles sans bouchon qui ne sont pas des fonctions du jeu : {sorted(set(stubs) - allowed)}"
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
    return [(w >> 1, bool(w & 1)) for w in words], len(stubs)


def report_selftest(say, st):
    if st is None:
        say("essai sous qemu-sh4 : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 : ÉCHEC (exécution : {st})")
        return False
    cases, nstubs = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (gibbon.cpp + gibbles.cpp + selftest.cpp, {nstubs} fonctions du jeu sans effet) : "
        f"{len(cases) - len(bad)}/{len(cases)} cas OK" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == SELFTEST_CASES


def code_sizes(work):
    """Octets par source (.text + .rodata + .data, .bss à part) des objets de l'essai qemu (mêmes options)."""
    out = {}
    for i, name in enumerate(("gibbon.cpp", "gibbles.cpp")):
        r = subprocess.run(["sh-elf-size", "-A", str(pathlib.Path(work) / "selftest" / f"s{i}.o")],
                           capture_output=True, text=True)
        if r.returncode:
            continue
        sec = {}
        for line in r.stdout.splitlines()[2:]:
            f = line.split()
            if len(f) >= 2 and f[1].isdigit():
                k = f[0].split(".")[1] if f[0].count(".") >= 1 else f[0]
                sec[k] = sec.get(k, 0) + int(f[1])
        out[name] = (sec.get("text", 0), sec.get("rodata", 0) + sec.get("data", 0), sec.get("bss", 0))
    return out


def gc_bp_source(bp):
    """gc_bp.cpp : 4 difficultés x 5 entrées (0x3B..0x3F) x 41 mots (fiche, attaque, résistances, mouvement)."""
    if len(bp) != 0x180 * (0x24 + 0x30 + 0x20 + 0x30):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    secs = [(0, 0x24), (0x24 * 0x180, 0x30), ((0x24 + 0x30) * 0x180, 0x20), ((0x24 + 0x30 + 0x20) * 0x180, 0x30)]
    rows, shown = [], []
    for diff in range(4):
        for k in BP_ENTRIES:
            w = []
            for base, size in secs:
                w += struct.unpack_from(f"<{size // 4}I", bp, base + (diff * 0x60 + k) * size)
            atp, mst, evp, hp, dfp, ata, lck = struct.unpack_from("<7H", bp, (diff * 0x60 + k) * 0x24)
            height = struct.unpack_from("<f", bp, (diff * 0x60 + k) * 0x24 + 0x10)[0]
            ao = secs[1][0] + (diff * 0x60 + k) * 0x30
            power = struct.unpack_from("<h", bp, ao)[0]
            rng, half = struct.unpack_from("<fI", bp, ao + 8)
            mv = struct.unpack_from("<4f", bp, secs[3][0] + (diff * 0x60 + k) * 0x30)
            good = 0 <= power < 5000 and 0 < rng < 200 and 0 < half <= 0x8000       # attaque : les 5 entrées
            if k <= 0x3D:                                                          # fiche : Ul, Zol, Gibbles
                good &= 0 < hp < 60000 and 0 < height < 100
            if k == 0x3D:                                                          # mouvement : Gibbles seul
                good &= 0 < mv[0] < 5 and 0 < mv[1] < 50
            if not good:
                raise SystemExit(f"{BP_FILE} : entrée {k:#x} difficulté {diff} inattendue")
            rows.append("    " + ", ".join(f"0x{x:08X}" for x in w) + ",")
            shown.append((diff, k, dict(atp=atp, mst=mst, evp=evp, hp=hp, dfp=dfp, ata=ata, lck=lck,
                                        height=round(height, 1), power=power, range=round(rng, 1), half=half,
                                        move=[round(x, 2) for x in mv])))
    src = ("// Généré par tools/dc/enemy154a.py depuis " + BP_FILE + " (disque GC) : ne pas versionner.\n"
           "// Entrées 0x3B (Ul Gibbon), 0x3C (Zol Gibbon), 0x3D (Gibbles), 0x3E, 0x3F (attaques 2 et 1 du Gibbles),\n"
           "// difficultés 0 à 3 ; par entrée : fiche (9 mots), attaque (12), résistances (8), mouvement (12).\n"
           "// @flags -O4\n"
           f"extern \"C\" const unsigned long ext154a_gc_bp[4 * 5 * {BP_WORDS}] = {{\n" + "\n".join(rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext154a_bp_table = ext154a_gc_bp;\n")
    return src, shown


def njm_frames(p):
    """nb_frame d'une motion NJM convertie (bloc NMDM : pointeur, nombre d'images)."""
    if p[:4] != b"NMDM":
        return 0
    return struct.unpack_from("<I", p, 12)[0]


def add_sounds(mlt_path, gc, out_path, say):
    """SE_JUNGLE.MLT (phase 152) + entrées muettes + 16 sons GC -> 0x30050..0x3005F (bibliothèque tools/convert)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import aica, mlt, musyx, sebank  # noqa: E402
    m = mlt.parse(mlt_path.read_bytes())
    u = m.bank(3)
    n0 = len(u.sosb.entries)
    if n0 != SE0 - 0x30000 - SE_PAD:
        raise SystemExit(f"SE_JUNGLE.MLT : banque 3 de {n0} entrées (attendu {SE0 - 0x30000 - SE_PAD})")
    tb, ti, tpl = mlt.find_template(m, pitch=0x7000)
    for _ in range(SE_PAD):
        mlt.add_sample(u.sosb, tpl, [0] * 16)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    if gt.area_set[0x1A] != SE_SET:
        raise SystemExit(f"PsoV3.dol : zone GC 0x1A -> jeu {gt.area_set[0x1A]} (attendu {SE_SET})")
    rows = []                       # comme sebank.add_gc_sounds, avec une longueur bornée (RAM son)
    for gid in SE_IDS:
        sfx = gt.sfx_id(gid, SE_SET)
        pcm, rate, info = sebank.gc_sfx_pcm(groups, sfx)
        pcm2 = aica.resample(pcm, rate, tpl.rate)
        full = max(aica.active_length(pcm2, 256), 1)
        pcm2 = pcm2[:min(full, SE_MAX)]
        num = mlt.add_sample(u.sosb, tpl, pcm2)
        info.update(game_id=f"{gid:#x}", sfx=sfx, dc_id=f"{(3 << 16) | num:#x}", dc_samples=len(pcm2), full=full,
                    dc_bytes=len(u.sosb.chunks[-1]) + 8 + 0x40 + 4)
        rows.append(info)
    out = mlt.build(m)
    m2 = mlt.parse(out)
    end = mlt.aica_end(m2)
    got = [int(r["dc_id"], 16) for r in rows]
    if got != list(range(SE0, SE0 + 16)) or len(m2.bank(3).sosb.entries) != SE0 - 0x30000 + 16:
        raise SystemExit(f"sons : ids DC {[hex(x) for x in got]}")
    out_path.write_bytes(out)
    say(f"sons : /PSO/SE_JUNGLE.MLT = celui de la phase 152 + {SE_PAD} entrées muettes "
        f"({SE0 - SE_PAD:#x}..{SE0 - 1:#x}) + 16 sons GC (jeu {SE_SET}, modèle {tb}:{ti}, 11 025 Hz) ; banque 3 : "
        f"{n0} -> {n0 + SE_PAD + 16} entrées ; {len(out)} octets ; fin AICA {end:#x}")
    for r, nm in zip(rows, SE_NAMES):
        cut = f" (coupé, {r['full']} à l'origine)" if r["full"] > r["dc_samples"] else ""
        say(f"  {r['dc_id']} <- GC {r['game_id']} (MusyX {r['sfx']}) {nm} : {r['dc_samples']} éch.{cut}, {r['dc_bytes']} o")
    return end, rows


def zone_source(work):
    """Copie de ext/zone152/zone152.cpp : 0xD7 et 0xD8 ajoutés aux tables de création et de ressources."""
    d = work / "src152"
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(EP2 / "ext" / "zone152" / "include", d / "include")
    s = (EP2 / "ext" / "zone152" / "zone152.cpp").read_text(encoding="utf-8")
    subs = [
        ("void ext145_dolm_release_assets(void);\n",
         "void ext145_dolm_release_assets(void);\n"
         "// ---- phase 154, lot A (ext/enemy154a) ----\n"
         "void *ext154a_gibbon_create(void *rec);\nvoid ext154a_gibbon_load_assets(void);\n"
         "void ext154a_gibbon_release_assets(void);\nvoid *ext154a_gibbles_create(void *rec);\n"
         "void ext154a_gibbles_load_assets(void);\nvoid ext154a_gibbles_release_assets(void);\n"),
        ("CE152 ext152_enemy_create[ENE_TEMPLE + 2] = {", "CE152 ext152_enemy_create[ENE_TEMPLE + 4] = {"),
        ("    { 0xDD, (unsigned long)ext152_dolm_create, 250000.0f, 0 },   // Dolmolm / Dolmdarl (phase 145)\n",
         "    { 0xDD, (unsigned long)ext152_dolm_create, 250000.0f, 0 },   // Dolmolm / Dolmdarl (phase 145)\n"
         "    { 0xD7, (unsigned long)ext154a_gibbon_create, 250000.0f, 0 },    // Ul / Zol Gibbon (phase 154)\n"
         "    { 0xD8, (unsigned long)ext154a_gibbles_create, 250000.0f, 0 },   // Gibbles (phase 154)\n"),
        ("AE152 ext152_enemy_assets[ASSET_TEMPLE + 2] = {", "AE152 ext152_enemy_assets[ASSET_TEMPLE + 4] = {"),
        ("    { (unsigned long)ext145_dolm_load_assets, (unsigned long)ext145_dolm_release_assets },\n",
         "    { (unsigned long)ext145_dolm_load_assets, (unsigned long)ext145_dolm_release_assets },\n"
         "    { (unsigned long)ext154a_gibbon_load_assets, (unsigned long)ext154a_gibbon_release_assets },\n"
         "    { (unsigned long)ext154a_gibbles_load_assets, (unsigned long)ext154a_gibbles_release_assets },\n"),
    ]
    for a, b in subs:
        if s.count(a) != 1:
            raise SystemExit(f"ext/zone152/zone152.cpp : motif introuvable ou multiple : {a[:60]!r}")
        s = s.replace(a, b)
    s = ("// Généré par tools/dc/enemy154a.py (phase 154, lot A) : copie de ext/zone152/zone152.cpp avec les Gibbon et\n"
         "// le Gibbles dans les tables de la zone 0x12. Ne pas versionner.\n") + s
    (d / "zone152.cpp").write_text(s, encoding="utf-8")
    return d / "zone152.cpp"


def work_manifest(work, sources):
    """zones.json de la phase 152 dont la liste d'inclusion prend nos sources (crochets de ext/zone152/core.json)."""
    core = json.loads((EP2 / "ext" / "zone152" / "core.json").read_text())
    man = json.loads(zone152.MANIFEST.read_text())
    g = {"name": "zone152-154a", "comment": "généré par tools/dc/enemy154a.py", "base": man["base"],
         "limit": man["limit"], "stub_at": man["stub_at"], "sources": [str(s) for s in sources],
         "hooks": core["hooks"]}
    (work / "gen154a.json").write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n")
    man["include"] = [str((zone152.MANIFEST.parent / "../zones148/ext.json").resolve()), str(work / "gen154a.json")]
    p = work / "zones.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return zone152.relocate.load_manifest(p)


def check_tables(reloc, img, say):
    """Tables de la copie de zone152.cpp contre l'image : préfixe du Temple, ajouts (Dolmolm, Gibbon, Gibbles)."""
    LOAD = zone152.LOAD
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
            ("ext152_enemy_create", 0x8C2FA298, 16, 0xFFFF, [(0xDD, sym.get("ext152_dolm_create")),
                                                              (0xD7, sym.get("ext154a_gibbon_create")),
                                                              (0xD8, sym.get("ext154a_gibbles_create"))]),
            ("ext152_enemy_assets", 0x8C2FA8A4, 8, 0, [
                (sym.get("ext145_dolm_load_assets"), sym.get("ext145_dolm_release_assets")),
                (sym.get("ext154a_gibbon_load_assets"), sym.get("ext154a_gibbon_release_assets")),
                (sym.get("ext154a_gibbles_load_assets"), sym.get("ext154a_gibbles_release_assets"))])):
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
    bp = sym.get("ext154a_bp_table")
    gcbp = sym.get("ext154a_gc_bp")
    good = bp is not None and gcbp is not None and u32(bp) == gcbp
    ok &= good
    say(f"- ext154a_bp_table ({bp or 0:08X}) -> {u32(bp) if bp else 0:08X} = ext154a_gc_bp : {'oui' if good else 'NON'}")
    return ok, sym


def budget(work, mapdir, iso, bmls, mlt_end, say):
    """Tas, VRAM, RAM son de la zone 0x12 (modèle de docs/11, comme tools/dc/zone152.py) avec les deux BML."""
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                  # noqa: E402
    blk = zone_model.blk
    mh, _files = zone_model.map_heap(str(mapdir), "MAP_JUNGLE04_00")
    g = work / "GSL_VERSUS02.GSL"
    g.write_bytes(iso.read_file("PSO/GSL_VERSUS02.GSL"))
    gh, gv = zone_model.gsl_mem(str(g))
    parts = {}
    for p in bmls:
        parts[p.name] = zone_model.loose_mem(str(p.parent), [p.name])
    dh = sum(h for h, _ in parts.values())
    dv = sum(v for _, v in parts.values())
    heap = mh + blk(zone152.DBUF) + gh + dh
    vt = zone_model.tex(str(mapdir), ["MAP_JUNGLE04.PVM", "MAP_JUNGLE04_00S.PVM"])
    vram = vt + gv + dv
    say("- BML (tas, VRAM) : " + ", ".join(f"{k} {h} / {v}" for k, (h, v) in parts.items()))
    say(f"- tas : carte {mh} + tampon d.rel {blk(zone152.DBUF)} + GSL du Temple {gh} + BML {dh} = {heap} octets "
        f"({heap / 1e6:.2f} Mo) ; budget {zone152.HEAP_Z} (marge {zone152.HEAP_Z - heap}), avec la réserve de "
        f"l'extension {zone152.HEAP_Z_EXT} (marge {zone152.HEAP_Z_EXT - heap})")
    say(f"- VRAM : carte {vt} + GSL {gv} + BML {dv} = {vram} octets ; budget {zone152.VRAM_V} "
        f"(marge {zone152.VRAM_V - vram})")
    say(f"- RAM son : fin AICA de /PSO/SE_JUNGLE.MLT {mlt_end:#x} ; fin de la RAM son {zone152.AICA_END:#x} "
        f"(marge {zone152.AICA_END - mlt_end})")
    return heap, vram


def main():
    global zone152
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["build"])
    ap.add_argument("--selftest", metavar="WORK_DIR", help="essai sous qemu-sh4 seulement")
    ap.add_argument("--cdi")
    ap.add_argument("--gc-files")
    ap.add_argument("--gdi", metavar="DIR")
    ap.add_argument("--work")
    ap.add_argument("--rom", default=str(ROOT / "build" / "baserom.bin"))
    a = ap.parse_args()
    if a.selftest:
        return 0 if report_selftest(print, selftest(os.path.abspath(a.selftest))) else 1
    if a.cmd != "build" or not (a.cdi and a.gc_files and a.gdi):
        ap.error("build --cdi --gc-files --gdi (ou --selftest WORK_DIR)")
    gdi = pathlib.Path(os.path.expanduser(a.gdi)).resolve()
    work = pathlib.Path(os.path.expanduser(a.work)).resolve() if a.work else gdi.parent / "enemy154a-work"
    for p in (gdi, work):
        if str(p).startswith(str(EP2) + os.sep) or str(p).startswith(str(ROOT) + os.sep):
            raise SystemExit(f"{p} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    zone152 = _load("zone152")
    cdi_iso, gdi_build = zone152.cdi_iso, zone152.gdi_build
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    st = selftest(work)
    if not report_selftest(say, st):
        raise SystemExit("essai sous qemu-sh4 en échec")
    for name, (t, d, b) in code_sizes(work).items():
        say(f"code : {name} : .text {t} octets, données {d}, .bss {b} (objet de l'essai, mêmes options)")

    gc = pathlib.Path(os.path.expanduser(a.gc_files)).resolve()
    src = os.path.expanduser(a.cdi)
    rom = open(a.rom, "rb").read()
    iso = cdi_iso.CdiIso(src)
    img = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    gsl, bml, prs = enemy145.convert_tools(str(EP2))

    # 1. modèles
    g = {e.name: e for e in gsl.read((gc / GSL).read_bytes())}
    bmls, frames = [], {}
    for gname, (dc_path, want) in MODELS.items():
        (work / gname).write_bytes(g[gname].payload())
        out = work / dc_path.split("/")[-1]
        zone152.cli("conv", work / gname, out, "--log", work / (gname + ".log.json"))
        data = out.read_bytes()
        _arc, ents = enemy145.read_bml(bml, prs, data)
        names = [n for n, _, _ in ents]
        if names != want:
            raise SystemExit(f"{dc_path} : entrées {names}, attendu {want}")
        tot = sum(len(p) for _, p, _ in ents)
        tex = [x for _, _, t in ents if t for x in enemy145.pvm_textures(t)]
        for n, p, _ in ents:
            if n.endswith(".njm"):
                frames[n] = njm_frames(p)
        say(f"modèle : {gname} ({GSL}) -> {dc_path} : {len(data)} octets, {len(ents)} entrées dans l'ordre du "
            f"descripteur, décompressé {tot} octets, textures " + ", ".join(f"{n} {w}x{h} {sz} o" for n, w, h, sz, _ in tex)
            + f" ; sha1 {sha1(data)[:12]}…")
        bmls.append((dc_path, out))
    say("  images par motion : " + ", ".join(f"{k.split('_')[0]}/{k.split('_', 1)[1][:4]} {v}" for k, v in frames.items()))
    na, npn = frames["attack_gibb_body.njm"], frames["punch_gibb_body.njm"]
    say(f"  tables de points du Gibbles (2 nœuds x images x 12 octets) : attack {na} images -> {2 * na * 12} o, "
        f"punch {npn} images -> {2 * npn * 12} o (tas malloc9, au chargement)")

    # 2. paramètres
    bsrc, shown = gc_bp_source((gc / BP_FILE).read_bytes())
    (work / "gc_bp.cpp").write_text(bsrc, encoding="utf-8")
    for diff, k, v in shown:
        say(f"BattleParam GC {k:#x} difficulté {diff} : " + ", ".join(f"{a}={b}" for a, b in v.items()))

    # 3. sons : SE_JUNGLE.MLT de la phase 152 puis les nôtres
    base_mlt = work / "SE_DUEL02.MLT"
    base_mlt.write_bytes(iso.read_file(zone152.SE_BASE))
    se152 = work / "SE_JUNGLE152.MLT"
    zone152.cli("se-add", base_mlt, gc / "sound.bin", gc / "PsoV3.dol", se152, "--set", "16", "--ids",
                ",".join(zone152.DOLM_IDS), "--pitch", zone152.SE_PITCH)
    se_path = work / "SE_JUNGLE.MLT"
    mlt_end, _rows = add_sounds(se152, gc, se_path, say)
    if mlt_end > zone152.AICA_END:
        raise SystemExit("RAM son dépassée")

    # 4. carte, Dolmolm, lumière (comme tools/dc/zone152.py)
    mapdir = work / "map"
    if mapdir.exists():
        shutil.rmtree(mapdir)
    zone152.cli("map", gc / "Scene", zone152.MAP, mapdir, "--budget", hex(zone152.DBUF), "--log", work / "map-log.json")
    if sorted(p.name for p in mapdir.iterdir()) != sorted(zone152.MAP_FILES):
        raise SystemExit("carte : fichiers inattendus")
    ent = [e for e in gsl.read((gc / enemy145.GSL).read_bytes()) if e.name == enemy145.GC_BML]
    (work / enemy145.GC_BML).write_bytes(ent[0].payload())
    dolm = work / "ZONE145_DOLM.BML"
    zone152.cli("conv", work / enemy145.GC_BML, dolm)
    (work / "gc_move.cpp").write_text(enemy145.gc_move_source((gc / enemy145.BP_FILE).read_bytes())[0])
    (work / "gc_light.cpp").write_text(zone152.gc_light_source((gc / "lightentry.bin").read_bytes())[0])

    # 5. code
    zsrc = zone_source(work)
    man = work_manifest(work, [zsrc, EP2 / "ext" / "enemy145" / "dolmolm.cpp", EXT / "gibbon.cpp", EXT / "gibbles.cpp",
                               work / "gc_light.cpp", work / "gc_move.cpp", work / "gc_bp.cpp"])
    reloc = work / "reloc"
    say("déplacement (tools/dc/relocate.py, zones.json de la phase 152) :")
    zone152.relocate.build(man, reloc, say=say)
    say("tables :")
    ok, sym = check_tables(reloc, img, say)
    say("essai sous qemu-sh4 (fonctions de zone) :")
    q = zone152.qemu_test(work, reloc, sym, say)
    if not ok or q is False:
        raise SystemExit("tables ou essai qemu-sh4 en échec")
    say("symboles : " + ", ".join(f"{k} {v:08X}" for k, v in sorted(sym.items(), key=lambda x: x[1])
                                  if k.startswith("ext154a_")))

    # 6. quête : placements GC, Gibbon et Gibbles gardés avec leurs paramètres
    enemies = dict(zone152.ENEMIES)
    for k in KEEP:
        enemies[k] = (k[0], True)
    zone152.ENEMIES = enemies
    zone152.QUEST = zone152.zone144.Quest(
        name="zone152", title="Gibbons of zone 0x12",
        short="Episode II on the DC:\nGibbons and Gibbles\nin the Mountain.",
        long=("Take the warp near the\ntelepipe gate to the\njungle of zone 0x12:\nUl and Zol Gibbons, a\n"
              "Gibbles (phase 154 demo)."))
    S = {}
    for gname in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl"):
        for e in gsl.read((gc / gname).read_bytes()):
            S[e.name] = e.payload()
    o, e, evt = S[zone152.SET + "o.dat"], S[zone152.SET + "e.dat"], S[zone152.SET + ".evt"]
    objs, enes, _cnt, ecnt, exits = zone152.convert_sets(o, e)
    kept = 0
    for i in range(len(enes)):
        x = e[i * 0x48:(i + 1) * 0x48]
        key = (struct.unpack_from("<H", x)[0], struct.unpack_from("<h", x, 0x40)[0])
        if key in KEEP:                                       # paramètres GC 1..5 rendus (lus par les classes)
            b = bytearray(enes[i])
            b[0x2C:0x40] = x[0x2C:0x40]
            enes[i] = bytes(b)
            kept += 1
    for (t, p6, new), k in sorted(ecnt.items()):
        say(f"  ennemi {t:#x} {zone152.NAMES[t]} (param6 {p6}) ×{k:2} -> {new:#x}"
            + (f" {KEEP[(t, p6)]} (phase 154, paramètres GC gardés)" if (t, p6) in KEEP else f" {zone152.NAMES[new]}"))
    add, repl, info = zone152.quest_files(iso, rom, mapdir, objs, enes, evt, exits)
    for k, t, room, y0, y1 in info["snapped"]:
        say(f"  ennemi n° {k} ({t:#x}, salle {room}) : en l'air sur le GC, posé au sol (y {y0} -> {y1})")
    repl["DP_ADDRESS.JPN"] = (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes()
    for f in zone152.MAP_FILES:
        add[f"/PSO/SCENE/{f}"] = (mapdir / f).read_bytes()
    add[zone152.SE_OUT] = se_path.read_bytes()
    add[zone152.ADX_OUT] = (gc / zone152.ADX_GC).read_bytes()
    add[zone152.BML_PATH] = dolm.read_bytes()
    for dc_path, p in bmls:
        add[dc_path] = p.read_bytes()
    say(f"quête zone152 : {kept} ennemis 0xD7/0xD8 gardés ; sortie {info['trigger']}")

    # 7. GDI
    say("")
    say("image GDI :")
    res = gdi_build.build(cdi_iso.CdiIso(src), str(gdi), repl, add, say=say)
    ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("contrôles sur le GDI écrit :")
    ok &= zone152.check_image(res["gdi"], src, repl, add, reloc, rom, mapdir, say)
    say("budget (modèle de docs/11-etude-ram.md) :")
    budget(work, mapdir, iso, [dolm] + [p for _, p in bmls], mlt_end, say)
    sums = (gdi / "SHA1SUMS").read_text() if (gdi / "SHA1SUMS").exists() else ""
    say("SHA1SUMS :\n" + sums.strip())
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
