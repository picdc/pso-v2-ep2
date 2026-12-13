#!/usr/bin/env python3
"""Quick connection, as an SH-4 patch of the executable (phase 157, docs/dc/259-connexion-rapide.md).

After "online" (TAdNetModeSelect), the accept screens are validated at once and the connection (ISP 1 or 2 of
the Dreamcast's network settings) is chosen by default. Code: ext/connect157/connect157.cpp, compiled by mwshc,
linked at CODE_AT in the free zone of the executable, after the code of phase 156 (8C296E00..8C297024). One word
of each hooked screen changes: the pool word of its constructor that holds the address of its create function.

Screens (--ecrans, default frais,avis,fai,regles = tout):
  frais   TAdOnlineFeeNotice  "Connect to the network now?"  -> Yes        (if a connection is set at all)
  avis    TAdServerNotice     mode 1, PSO server notice      -> A button  (mode 0, title menu: untouched)
  fai     TAdIspSelect        "Select an ISP." + "Is this ISP OK?" -> ISP N, Yes (if ISP N is complete)
  regles  TAdServerRules      server rules + Yes/No          -> Yes        (option, not in the default)
Otherwise the normal screen is shown.

Commands:
  python3 -I tools/dc/connect157.py build --cdi IN_EP.cdi --gdi DIR [--connexion 1|2] [--ecrans LIST|tout]
                                    [--with-156] [--work DIR]
  python3 -I tools/dc/connect157.py selftest --work DIR [--gdi DIR/disc.gdi]
      qemu-sh4: the cases of ext/connect157/selftest.cpp on the patched executable (both connections, default
      screens and all screens, with and without phase 156), and on the executable read from a GDI.
Outputs stay out of the repository.
"""
import argparse
import hashlib
import importlib.util
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "connect157"
DEC = ROOT / "build" / "disc" / "dp_address.dec"
DEC_SHA1 = "cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19"
DUMPS = ROOT / "tools" / "external" / "pso-solo-enhancement" / "dumps"

LOAD = 0x8C010000
CODE_AT = 0x8C297040                   # free zone, 32-byte aligned, after phase 156
ZONE = (0x8C296BA0, 0x8C299674)        # free zone (docs/dc/244, decomp/docs/arch/40 §1.3)
TAKEN = [(0x8C296BA0, 0x8C296BCC, "trampolines newserv"), (0x8C296D00, 0x8C296DDC, "talon d'extension"),
         (0x8C296E00, 0x8C297024, "code de la phase 156")]
IMAGE_END = 0x8C530000                 # qemu image: executable + bss
CONN_SYM = "_conn157_connexion"

# screen: (pool word, original target, our function, instruction that loads the word, bit of the test mask)
HOOKS = {
    "frais": (0x8C1E5E58, 0x8C1E600C, "_conn157_fee_notice", 0x8C1E5E24, 1, "TAdOnlineFeeNotice ctor -> create_message"),
    "avis": (0x8C23D304, 0x8C23D49C, "_conn157_server_notice", 0x8C23D2CC, 2, "TAdServerNotice ctor -> create_message"),
    "fai": (0x8C23DDB4, 0x8C23E120, "_conn157_isp_select", 0x8C23DD4E, 4, "TAdIspSelect ctor -> create_isp_menu"),
    "regles": (0x8C260FA0, 0x8C26112C, "_conn157_server_rules", 0x8C260F6C, 8, "TAdServerRules ctor -> create_message"),
}
DEFAULT_SCREENS = ["frais", "avis", "fai", "regles"]   # 2026-12-13 : la connexion part dès le choix du multijoueur
STUBS = {"frais": "_fee_stub", "avis": "_notice_stub", "fai": "_isp_stub", "regles": "_rules_stub"}
# selftest.cpp case numbers by screen: hooked / not hooked; 30 = connection word given back
CASES = {"frais": ([1, 2, 3, 4], [20]), "avis": ([5, 6], [21]), "fai": ([7, 8, 9, 10, 11, 12, 13, 14, 15, 16], [22]),
         "regles": ([17], [23])}
TRAMP = (0xD001, 0x402B, 0x0009, 0x0009)   # mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long target


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def u32(b, a, base=LOAD):
    return struct.unpack_from("<I", b, a - base)[0]


def u16(b, a, base=LOAD):
    return struct.unpack_from("<H", b, a - base)[0]


def read_dec():
    dec = DEC.read_bytes()
    if hashlib.sha1(dec).hexdigest() != DEC_SHA1:
        raise SystemExit(f"{DEC} : sha1 inattendu (attendu {DEC_SHA1})")
    return dec


def parse_screens(s):
    if s in (None, ""):
        return list(DEFAULT_SCREENS)
    if s == "tout":
        return list(HOOKS)
    out = [x.strip() for x in s.split(",") if x.strip()]
    bad = [x for x in out if x not in HOOKS]
    if bad or not out:
        raise SystemExit(f"--ecrans : {bad or s} ; choix : {', '.join(HOOKS)} ou tout")
    return [k for k in HOOKS if k in out]


def link(work, say=print):
    """connect157.cpp compiled by mwshc, linked at CODE_AT. Returns (payload, {symbol: address})."""
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    work = pathlib.Path(work) / "link157"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    os.environ.setdefault("EXT_TMP", str(work))
    src = EXT / "connect157.cpp"
    defs = ext.at_syms(src.read_text())
    mwc.compile_source(src, [], str(work))
    t, glob, undef = ext.object_to_asm((work / "out.o").read_bytes(), "c")
    (work / "c.s").write_text(t)
    missing = sorted(set(undef) - set(glob) - set(defs))
    if missing:
        raise SystemExit(f"symboles sans adresse : {missing}")
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "c.o"), str(work / "c.s")])
    used = {n: defs[n] for n in sorted(set(undef) - set(glob))}
    ld = ["OUTPUT_FORMAT(elf32-shl)", "OUTPUT_ARCH(sh)", "SECTIONS {", f"  . = {CODE_AT:#x};",
          "  .code : { *(.text.*) *(.rodata.*) *(.data.*) . = ALIGN(4); }", "  __code_end = .;",
          "  .nobss (NOLOAD) : { *(.bss.*) }", "  __bss_end = .;", "}"]
    ld += [f"{n} = {v:#x};" for n, v in used.items()]
    (work / "c.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(work / "c.ld"), "-o", str(work / "c.elf"), str(work / "c.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".code", str(work / "c.elf"), str(work / "code.bin")])
    nm = {}
    for line in ext.run(["sh-elf-nm", str(work / "c.elf")]).splitlines():
        v, _t, n = line.split(None, 2)
        nm[n] = int(v, 16)
    payload = (work / "code.bin").read_bytes()
    if nm["__code_end"] - CODE_AT != len(payload) or nm["__bss_end"] != nm["__code_end"]:
        raise SystemExit("lien : taille inattendue ou bss non vide")
    own = {n: v for n, v in nm.items() if n.startswith("_conn157")}
    if u32(payload, own[CONN_SYM], CODE_AT) != 1:
        raise SystemExit("mot de connexion : valeur liée inattendue")
    say(f"- code : {src.relative_to(EP2)} (mwshc), lié en {CODE_AT:08X}..{CODE_AT + len(payload):08X} "
        f"({len(payload)} octets) ; {len(used)} symboles du jeu (@sym) ; mot de connexion en {own[CONN_SYM]:08X}")
    return payload, own


def pool_refs(dec, lit):
    """Instructions (mov.l @(disp,PC),Rn and mova) that read the pool word lit, from 1 KiB before it."""
    refs = []
    for pc in range(max(LOAD, lit - 1024), lit, 2):
        w = u16(dec, pc)
        if w >> 12 == 0xD and ((pc & ~3) + 4 + (w & 0xFF) * 4) == lit:
            refs.append(pc)
        if w >> 8 == 0xC7 and ((pc & ~3) + 4 + (w & 0xFF) * 4) == lit:
            refs.append(pc)
    return refs


def site_checks(dec, screens, say=print):
    """Each hook word holds the expected function, is read by one instruction only (mov.l then jsr @r0, `this`
    in r4 from the delay slot) and no word of the executable points at it."""
    ok = True
    for k in screens:
        lit, orig, _fn, ref, _bit, what = HOOKS[k]
        got = u32(dec, lit)
        refs = pool_refs(dec, lit)
        nxt = (u16(dec, ref + 2), u16(dec, ref + 4)) if refs == [ref] else None
        ptr = [LOAD + o for o in range(0, len(dec) - 3, 2) if lit <= struct.unpack_from("<I", dec, o)[0] < lit + 4]
        good = got == orig and refs == [ref] and u16(dec, ref) >> 8 == 0xD0 and nxt == (0x400B, 0x64F2) and not ptr
        ok &= good
        say(f"- {k} : mot {lit:08X} = {got:08X} ({what}) ; lu par {len(refs)} instruction ({ref:08X} mov.l, puis "
            f"jsr @r0 ; mov.l @r15,r4) ; pointeurs vers le mot : {len(ptr)} : {'OK' if good else 'ÉCHEC'}")
    return ok


def zone_checks(dec, payload, say=print):
    ok = True
    end = CODE_AT + len(payload)
    good = not any(dec[CODE_AT - LOAD:end - LOAD]) and ZONE[0] <= CODE_AT and end <= ZONE[1]
    ok &= good
    say(f"- zone {CODE_AT:08X}..{end:08X} : zéros dans dp_address.dec, dans la zone libre {ZONE[0]:08X}..{ZONE[1]:08X} : "
        f"{'OK' if good else 'ÉCHEC'}")
    for s, e, what in TAKEN:
        good = end <= s or CODE_AT >= e
        ok &= good
        say(f"- hors de {s:08X}..{e:08X} ({what}) : {'OK' if good else 'RECOUVREMENT'}")
    ram = DUMPS / "pso-ram.bin"
    if ram.exists():
        r = ram.read_bytes()
        good = not any(r[CODE_AT - 0x8C000000:end - 0x8C000000])
        ok &= good
        say(f"- même zone dans pso-ram.bin (vidage vierge, jeu lancé) : {'zéros' if good else 'NON NULLE'}")
        others = sorted(p for p in DUMPS.glob("pso-ram-*.bin"))
        nz = [p.name for p in others if any(p.read_bytes()[CODE_AT - 0x8C000000:end - 0x8C000000])]
        say(f"- même zone dans les {len(others)} autres vidages (en ligne, patchs newserv) : "
            f"{'zéros partout' if not nz else 'non nulle dans ' + ', '.join(nz)}")
        hooks = [k for k in HOOKS if any(u32(p.read_bytes(), HOOKS[k][0], 0x8C000000) != HOOKS[k][1]
                                         for p in [ram] + others)]
        say(f"- mots de branchement intacts dans les {len(others) + 1} vidages : "
            f"{'oui' if not hooks else 'NON : ' + ', '.join(hooks)}")
        ok &= not hooks
    ptr = [LOAD + o for o in range(0, len(dec) - 3, 2) if CODE_AT <= struct.unpack_from("<I", dec, o)[0] < end]
    ok &= not ptr
    say(f"- mots de l'exécutable (alignés sur 2) qui pointent dans la zone : {len(ptr)}")
    return ok


def patched_exe(dec, payload, nm, screens, conn, p156=None):
    new = bytearray(dec)
    code = bytearray(payload)
    struct.pack_into("<I", code, nm[CONN_SYM] - CODE_AT, conn)
    new[CODE_AT - LOAD:CODE_AT - LOAD + len(code)] = code
    for k in screens:
        struct.pack_into("<I", new, HOOKS[k][0] - LOAD, nm[HOOKS[k][2]])
    if p156:
        mod, pl, entry = p156
        new = bytearray(mod.patched_exe(bytes(new), pl, entry))
    return bytes(new)


def diff_runs(a, b, base=LOAD):
    runs = []
    for i in range(len(a)):
        if a[i] != b[i]:
            if runs and runs[-1][1] == base + i:
                runs[-1][1] += 1
            else:
                runs.append([base + i, base + i + 1])
    return runs


# ---- qemu-sh4 ------------------------------------------------------------------------------------------
def selftest_image(work, exe_image, nm, screens):
    """exe_image: executable as loaded at 8C010000. Returns [(case, ok)], a string on error, None without qemu."""
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    p155 = _load("progress155")
    ns = _load("newserv_patch")
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work)
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    os.environ.setdefault("EXT_TMP", str(d))
    mwc.compile_source(EXT / "selftest.cpp", [], str(d))
    t, _glob, _undef = ext.object_to_asm((d / "out.o").read_bytes(), "t")
    (d / "t.s").write_text(t)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "t.o"), str(d / "t.s")])
    (d / "start.s").write_text(p155.SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    mask = sum(HOOKS[k][4] for k in screens)
    syms = {"_conn157_word": nm[CONN_SYM], "_conn157_mask": mask}
    ld = ["ENTRY(_start)", "SECTIONS {", " .all 0x10001000 : { *start.o(.text) *(.text.*) *(.rodata.*) *(.data.*)"
          " *(.bss.*) . = ALIGN(4); }", "}"] + [f"{n} = {v:#x};" for n, v in syms.items()]
    (d / "t.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(d / "t.ld"), "-o", str(d / "t.elf"), str(d / "start.o"), str(d / "t.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".all", str(d / "t.elf"), str(d / "t.bin")])
    low = (d / "t.bin").read_bytes()
    tnm = {}
    for line in ext.run(["sh-elf-nm", str(d / "t.elf")]).splitlines():
        v, _t, n = line.split(None, 2)
        tnm[n] = int(v, 16)
    img = bytearray(IMAGE_END - LOAD)
    img[:len(exe_image)] = exe_image
    for k, stub in STUBS.items():           # the game's create functions -> the test's stubs
        struct.pack_into("<4HI", img, HOOKS[k][1] - LOAD, *TRAMP, tnm[stub])
    elf = d / "t.exe"
    elf.write_bytes(ns.elf_two(low, 0x10001000, bytes(img), LOAD))
    elf.chmod(0o755)
    r = subprocess.run([qemu, str(elf)], capture_output=True, timeout=120)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    return [(w >> 1, bool(w & 1)) for w in words]


def expected_cases(screens):
    return sorted([c for k in HOOKS for c in CASES[k][0 if k in screens else 1]] + [30])


def report(say, what, st, screens):
    if st is None:
        say(f"- {what} : qemu-sh4 absent, essai non fait")
        return False
    if not isinstance(st, list):
        say(f"- {what} : ÉCHEC ({st})")
        return False
    bad = [c for c, ok in st if not ok]
    got = sorted(c for c, _ok in st)
    want = expected_cases(screens)
    good = not bad and got == want
    say(f"- {what} : {len(st) - len(bad)}/{len(st)} cas OK" + (f", en échec : {bad}" if bad else "")
        + ("" if got == want else f", cas attendus {want}, obtenus {got}"))
    return good


def p156_parts(work, say):
    p156 = _load("progress156")
    payload, nm, _used = p156.link(work, say)
    return p156, payload, nm


# ---- build ---------------------------------------------------------------------------------------------
def build(a):
    work = pathlib.Path(a.work or (pathlib.Path(a.gdi).resolve().parent / "work")).resolve()
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    screens = parse_screens(a.ecrans)
    conn = int(a.connexion)
    dec = read_dec()
    say(f"réglages : connexion {conn} (FAI {conn}), écrans {','.join(screens)}, phase 156 "
        f"{'incluse' if a.with_156 else 'non'}")
    say("1. code, zone et branchements :")
    payload, nm = link(work, say)
    ok = zone_checks(dec, payload, say) & site_checks(dec, screens, say)
    p156 = None
    if a.with_156:
        say("   phase 156 (tools/dc/progress156.py, sans changement) :")
        mod, pl, nm156 = p156_parts(work, lambda s="": say("   " + s))
        ok &= mod.zone_checks(dec, pl, work / "stub156", lambda s="": say("   " + s))
        p156 = (mod, pl, nm156[mod.ENTRY])
        ok &= CODE_AT >= mod.CODE_AT + len(pl)
    if not ok:
        raise SystemExit("contrôles en échec")
    new = patched_exe(dec, payload, nm, screens, conn, p156)
    say("2. essai qemu-sh4 de l'exécutable patché :")
    good = report(say, "exécutable patché", selftest_image(work / "st-exe", new, nm, screens), screens)
    if p156:
        mod = p156[0]
        good &= mod.report(say, "phase 156 dans le même exécutable", mod.selftest_image(work / "st156-exe", new, p156_nm(p156, work)))
    if not good:
        raise SystemExit("essai en échec")
    ext = _load("extension")
    jpn = ext.xor(new)
    say(f"3. DP_ADDRESS.JPN : {len(jpn)} octets (taille d'origine)")
    gb = _load("gdi_build")
    gdi = pathlib.Path(a.gdi).resolve()
    res = gb.build(os.path.expanduser(a.cdi), str(gdi), {"DP_ADDRESS.JPN": jpn}, say=say)
    ok = gb.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("4. relecture de l'exécutable dans le GDI :")
    back = gb.GdiIso(res["gdi"]).read_file("DP_ADDRESS.JPN")
    got = ext.xor(back)
    runs = diff_runs(dec, got)
    want = diff_runs(dec, new)
    gd = (gb.GD_PVD_ADDR, gb.GD_PVD_ADDR + 4)
    gd_runs = diff_runs(dec[gd[0] - LOAD:gd[1] - LOAD], struct.pack("<I", gb.PVD_GD), gd[0])
    expect = sorted(want + gd_runs)
    good = ok and runs == expect and len(back) == len(dec)
    def label(s):
        what = "INATTENDU"
        if CODE_AT <= s < CODE_AT + len(payload):
            what = "code de la phase 157"
        elif p156 and p156[0].CODE_AT <= s < p156[0].CODE_AT + len(p156[1]):
            what = "code de la phase 156"
        elif p156 and p156[0].HOOK_AT <= s < p156[0].HOOK_AT + 4:
            what = "mot de table 0x75 (phase 156)"
        elif gd[0] <= s < gd[1]:
            what = "mot GD-ROM gdg_fs_pvd (gdi_build)"
        else:
            for k in screens:
                if HOOKS[k][0] <= s < HOOKS[k][0] + 4:
                    what = f"mot de branchement « {k} » : {HOOKS[k][1]:08X} -> {u32(got, HOOKS[k][0]):08X} ({HOOKS[k][2][1:]})"
        return what
    shown = []
    for s, e in runs:
        what = label(s)
        if shown and shown[-1][3] == what and s - shown[-1][1] < 8:     # display only: close runs merged
            shown[-1] = [shown[-1][0], e, shown[-1][2] + e - s, what]
        else:
            shown.append([s, e, e - s, what])
    for s, e, n, what in shown:
        say(f"   {s:08X}..{e:08X} : {n} octets changés ({what})")
    nbytes = sum(e - s for s, e in runs)
    say(f"- exécutable décodé du GDI = dp_address.dec + {nbytes} octets en {len(runs)} plages ; attendu : "
        f"{'OK' if runs == expect else 'ÉCHEC'}")
    say(f"- mot de connexion relu en {nm[CONN_SYM]:08X} = {u32(got, nm[CONN_SYM])} : "
        f"{'OK' if u32(got, nm[CONN_SYM]) == conn else 'ÉCHEC'}")
    good &= u32(got, nm[CONN_SYM]) == conn
    say("5. essai qemu-sh4 de l'exécutable lu dans le GDI :")
    good &= report(say, "exécutable lu dans le GDI", selftest_image(work / "st-gdi", got, nm, screens), screens)
    if p156:
        mod = p156[0]
        good &= mod.report(say, "phase 156, exécutable lu dans le GDI",
                           mod.selftest_image(work / "st156-gdi", got, p156_nm(p156, work)))
    with open(gdi / "SHA1SUMS", "w") as f:
        for p in sorted(gdi.iterdir()):
            if p.name != "SHA1SUMS" and p.is_file():
                f.write(f"{sha1(p)}  {p.name}\n")
    say(f"- {gdi / 'disc.gdi'} ; track03.bin sha1 {sha1(gdi / 'track03.bin')}")
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    say(f"rapport : {work / 'REPORT.txt'}")
    if not good:
        raise SystemExit("relecture en échec")
    return 0


def p156_nm(p156, work):
    """Symbols of the phase 156 code (for its selftest): linked again, quietly (same result)."""
    mod = p156[0]
    _pl, nm, _u = mod.link(work, lambda s="": None)
    return nm


# ---- selftest ------------------------------------------------------------------------------------------
def selftest(a):
    work = pathlib.Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    dec = read_dec()
    payload, nm = link(work)
    ok = zone_checks(dec, payload) & site_checks(dec, list(HOOKS))
    mod, pl, nm156 = p156_parts(work, lambda s="": None)
    p156 = (mod, pl, nm156[mod.ENTRY])
    print("essais qemu-sh4 (exécutable patché) :")
    for conn in (1, 2):
        for screens in (DEFAULT_SCREENS, list(HOOKS), ["fai"], ["frais", "avis"]):
            for with156 in (False, True):
                new = patched_exe(dec, payload, nm, screens, conn, p156 if with156 else None)
                tag = f"c{conn}-{'-'.join(screens)}{'-156' if with156 else ''}"
                ok &= report(print, f"connexion {conn}, écrans {','.join(screens)}{', avec 156' if with156 else ''}",
                             selftest_image(work / f"st-{tag}", new, nm, screens), screens)
                ok &= u32(new, nm[CONN_SYM]) == conn
    new = patched_exe(dec, payload, nm, DEFAULT_SCREENS, 1, p156)
    ok &= mod.report(print, "phase 156 dans l'exécutable 156 + 157", mod.selftest_image(work / "st156", new, nm156))
    # counter-test: the code in place but no hook word -> every screen normal (cases 20..23)
    new = patched_exe(dec, payload, nm, [], 1)
    ok &= report(print, "contre-épreuve : code présent, aucun mot changé", selftest_image(work / "st-none", new, nm, []), [])
    st = selftest_image(work / "st-neg", new, nm, list(HOOKS))      # same image, cases of the hooked screens
    fails = sorted(c for c, good in st if not good) if isinstance(st, list) else st
    good = fails == [2, 3, 4, 5, 7, 8, 13, 17]
    ok &= good
    print(f"- contre-épreuve : mêmes mots d'origine, cas des écrans branchés : en échec {fails} "
          f"(attendu : les 8 cas où l'écran doit être validé) : {'OK' if good else 'ÉCHEC'}")
    if a.gdi:
        gb = _load("gdi_build")
        ext = _load("extension")
        got = ext.xor(gb.GdiIso(a.gdi).read_file("DP_ADDRESS.JPN"))
        screens = [k for k in HOOKS if u32(got, HOOKS[k][0]) == nm[HOOKS[k][2]]]
        untouched = all(u32(got, HOOKS[k][0]) == HOOKS[k][1] for k in HOOKS if k not in screens)
        same = got[CODE_AT - LOAD:CODE_AT - LOAD + len(payload)][:nm[CONN_SYM] - CODE_AT] == payload[:nm[CONN_SYM] - CODE_AT]
        print(f"- GDI {a.gdi} : écrans {','.join(screens)}, connexion {u32(got, nm[CONN_SYM])}, autres mots d'origine : "
              f"{'oui' if untouched else 'NON'}, code = code lié : {'OK' if same else 'ÉCHEC'}")
        ok &= untouched and same
        ok &= report(print, "exécutable lu dans le GDI", selftest_image(work / "st-gdi", got, nm, screens), screens)
        if u32(got, mod.HOOK_AT) == nm156[mod.ENTRY]:
            ok &= mod.report(print, "phase 156, exécutable lu dans le GDI", mod.selftest_image(work / "st156-gdi", got, nm156))
    print("RÉSULTAT :", "OK" if ok else "ÉCHEC")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "selftest"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", help="build : dossier de sortie ; selftest : disc.gdi à relire")
    ap.add_argument("--connexion", choices=["1", "2"], default="1", help="FAI choisi d'office (défaut 1)")
    ap.add_argument("--ecrans", help="frais,avis,fai,regles ou tout (défaut tout : frais,avis,fai,regles)")
    ap.add_argument("--with-156", action="store_true", help="ajoute le patch de la phase 156 (progression)")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.cmd == "build":
        if not (a.cdi and a.gdi):
            ap.error("build --cdi IN.cdi --gdi DIR")
        return build(a)
    if not a.work:
        ap.error("selftest --work DIR")
    return selftest(a)


if __name__ == "__main__":
    sys.exit(main())
