#!/usr/bin/env python3
"""Online progression kept offline, as an SH-4 patch (phase 156, docs/dc/258-patch-progression.md).

Same code as the extension of phase 155 (ext/progress155/progress155.cpp, docs/dc/257), compiled by mwshc and
linked at CODE_AT in the free zone of the executable (8C296BA0..8C299674, docs/dc/244), after the boot stub of
the extensions (8C296D00, tools/dc/ext_stub.s) and after newserv's trampolines (8C296BA0..8C296BCB). One word
of the game changes: entry 0x75 of the subcommand table (8C2F91F0, 8C1A75E4 sub6x75_handler -> our handler).

Two forms, one binary:
  newserv  patches/newserv/ProgressionOnlineToOffline.s: a client patch for newserv (tools/dc/newserv_patch.py:
           our loader + the code), sent by B2 at login; version 2OEF (US v2, the Enhancement Pack's executable);
  build    DP_ADDRESS.JPN with the code and the word, no extension, written into a GDI (tools/dc/gdi_build.py).

Commands:
  python3 -I tools/dc/progress156.py newserv [--out patches/newserv/ProgressionOnlineToOffline.s] [--work DIR]
  python3 -I tools/dc/progress156.py build --cdi IN_EP.cdi --gdi DIR [--work DIR]
  python3 -I tools/dc/progress156.py selftest --work DIR [--patch FILE.s] [--gdi DIR/disc.gdi]
      the 15 cases of phase 155 (ext/progress155/selftest.cpp) under qemu-sh4 on the code as installed:
      by the newserv loader into the original executable, and/or as read from the GDI; the game's functions
      are trampolines to the test's, its globals live at their game addresses, and the 6x75 handler is
      called through the address found in the table word.
Outputs stay out of the repository (except the .s, our text).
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
EXT = EP2 / "ext" / "progress155"
DEC = ROOT / "build" / "disc" / "dp_address.dec"
DEC_SHA1 = "cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19"
NEWSERV_S = EP2 / "patches" / "newserv" / "ProgressionOnlineToOffline.s"

LOAD = 0x8C010000
CODE_AT = 0x8C296E00                   # free zone, 32-byte aligned
ZONE = (0x8C296BA0, 0x8C299674)        # free zone (docs/dc/244, decomp/docs/arch/40 §1.3)
NEWSERV_USED = (0x8C296BA0, 0x8C296BCC)  # newserv trampolines (ExpShare; dumps: nonzero up to 8C296BCB)
STUB_AT = 0x8C296D00                   # boot stub of tools/dc/extension.py
GUARD = (0x8C2F91EC, 0x00070075)       # key of entry 0x75 of the subcommand table
HOOK_AT, HOOK_OLD = 0x8C2F91F0, 0x8C1A75E4
ENTRY = "_ext155_sub6x75"
IMAGE_END = 0x8C530000                 # qemu image: executable + bss up to the globals used (8C527F40)
GLOBALS = ["_challenge_mode_ctrl", "_difficulty", "_char_file_part2", "_dispatching_local_subcommand"]
FUNCS = ["_sub6x75_handler", "_get_current_sequence", "_is_battle_mode"]
VERSIONS = ["2OEF"]
META = {"visibility": "all", "name": "Online progress",
        "description": "Keeps bosses and\\nareas cleared\\nonline for\\noffline play", "show_return_value": None}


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


def link(work, say=print, base=CODE_AT):
    """progress155.cpp compiled by mwshc (same flags as phase 155), linked at base (CODE_AT).
    Returns (payload, {symbol: address}, {game symbol: address})."""
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    work = pathlib.Path(work) / f"link-{base:08X}"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    os.environ.setdefault("EXT_TMP", str(work))
    src = EXT / "progress155.cpp"
    defs = ext.at_syms(src.read_text())
    mwc.compile_source(src, [], str(work))
    t, glob, undef = ext.object_to_asm((work / "out.o").read_bytes(), "p")
    (work / "p.s").write_text(t)
    missing = sorted(set(undef) - set(glob) - set(defs))
    if missing:
        raise SystemExit(f"symboles sans adresse : {missing}")
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "p.o"), str(work / "p.s")])
    used = {n: defs[n] for n in sorted(set(undef) - set(glob))}
    ld = ["OUTPUT_FORMAT(elf32-shl)", "OUTPUT_ARCH(sh)", "SECTIONS {", f"  . = {base:#x};",
          "  .code : { *(.text.*) *(.rodata.*) *(.data.*) . = ALIGN(4); }", "  __code_end = .;",
          "  .nobss (NOLOAD) : { *(.bss.*) }", "  __bss_end = .;", "}"]
    ld += [f"{n} = {v:#x};" for n, v in used.items()]
    (work / "p.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(work / "p.ld"), "-o", str(work / "p.elf"), str(work / "p.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".code", str(work / "p.elf"), str(work / "code.bin")])
    nm = {}
    for line in ext.run(["sh-elf-nm", str(work / "p.elf")]).splitlines():
        v, _t, n = line.split(None, 2)
        nm[n] = int(v, 16)
    payload = (work / "code.bin").read_bytes()
    if nm["__code_end"] - base != len(payload) or nm["__bss_end"] != nm["__code_end"]:
        raise SystemExit("lien : taille inattendue ou bss non vide")
    if base == CODE_AT:
        say(f"- code : {src.relative_to(EP2)} (mwshc, sans changement), lié en {CODE_AT:08X}..{CODE_AT + len(payload):08X} "
            f"({len(payload)} octets) ; {len(used)} symboles du jeu (@sym)")
        # same code as the extension of phase 155 (linked at 8CF80000): only the words that hold an address of
        # the code itself may differ, by the distance between the two bases
        old, onm, _u = link(work, say, 0x8CF80000)
        diff = [o for o in range(0, len(payload), 4) if payload[o:o + 4] != old[o:o + 4]]
        good = len(old) == len(payload) and all(
            struct.unpack_from("<I", payload, o)[0] == struct.unpack_from("<I", old, o)[0] - 0x8CF80000 + CODE_AT
            for o in diff) and all(onm[n] - 0x8CF80000 + CODE_AT == v for n, v in nm.items() if n.startswith("_ext155"))
        say(f"- même code que l'extension de la phase 155 (liée en 8CF80000) : {len(payload)} octets, {len(diff)} mots "
            f"différents, tous des adresses internes décalées de {CODE_AT - 0x8CF80000:+#x} : {'OK' if good else 'ÉCHEC'}")
        if not good:
            raise SystemExit("relocalisation : écart inattendu")
    return payload, {n: v for n, v in nm.items() if n.startswith("_ext155")}, used


def zone_checks(dec, payload, work, say=print):
    """The zone is free in the original executable and in the virgin RAM dump; no overlap with newserv or the
    extension stub; facts of the hook."""
    ok = True
    end = CODE_AT + len(payload)
    ext = _load("extension")
    stub, _elf = ext.build_stub(pathlib.Path(work), STUB_AT, ext.BUFFER + ext.EXT_OFF)
    stub_end = STUB_AT + len(stub)
    z = dec[CODE_AT - LOAD:end - LOAD]
    good = not any(z) and ZONE[0] <= CODE_AT and end <= ZONE[1]
    ok &= good
    say(f"- zone {CODE_AT:08X}..{end:08X} : zéros dans dp_address.dec, dans la zone libre {ZONE[0]:08X}..{ZONE[1]:08X} : "
        f"{'OK' if good else 'ÉCHEC'}")
    ram = ROOT / "tools" / "external" / "pso-solo-enhancement" / "dumps" / "pso-ram.bin"
    if ram.exists():
        r = ram.read_bytes()
        good = not any(r[CODE_AT - 0x8C000000:end - 0x8C000000])
        ok &= good
        say(f"- même zone dans pso-ram.bin (vidage vierge, jeu lancé) : {'zéros' if good else 'NON NULLE'}")
    ptr = [LOAD + o for o in range(0, len(dec) - 3, 2) if CODE_AT <= struct.unpack_from("<I", dec, o)[0] < end]
    ok &= not ptr
    say(f"- mots de l'exécutable (alignés sur 2) qui pointent dans la zone : {len(ptr)}")
    good = end <= ZONE[1] and CODE_AT >= stub_end and CODE_AT >= NEWSERV_USED[1]
    ok &= good
    say(f"- hors du talon d'extension {STUB_AT:08X}..{stub_end:08X} ({len(stub)} octets, mesuré) et des trampolines "
        f"newserv {NEWSERV_USED[0]:08X}..{NEWSERV_USED[1]:08X} : {'OK' if good else 'ÉCHEC'}")
    for a, want, what in [(GUARD[0], GUARD[1], "clé de l'entrée 0x75"), (HOOK_AT, HOOK_OLD, "gestionnaire 6x75")]:
        got = u32(dec, a)
        ok &= got == want
        say(f"- {a:08X} = {got:08X} ({what}) : {'OK' if got == want else f'ATTENDU {want:08X}'}")
    det = u32(dec, 0x8C2F3738)
    good = det == 0x61657244
    ok &= good
    say(f"- 8C2F3738 = {det:08X} ('Drea' : ce que newserv lit pour reconnaître 2OEF) : {'OK' if good else 'ÉCHEC'}")
    return ok


def read_dec():
    dec = DEC.read_bytes()
    if hashlib.sha1(dec).hexdigest() != DEC_SHA1:
        raise SystemExit(f"{DEC} : sha1 inattendu (attendu {DEC_SHA1})")
    return dec


# ---- newserv ------------------------------------------------------------------------------------------
def newserv(a):
    work = pathlib.Path(a.work or (EP2.parent / "scratch" / "p156" / "work")).resolve()
    ns = _load("newserv_patch")
    dec = read_dec()
    print("1. code et zone :")
    payload, nm, _used = link(work)
    if not zone_checks(dec, payload, work / "stub"):
        raise SystemExit("contrôles en échec")
    entry = nm[ENTRY]
    blob = ns.make_blob(work / "ns", GUARD, (HOOK_AT, HOOK_OLD, entry), CODE_AT, payload)
    out = pathlib.Path(a.out or NEWSERV_S).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "Phase 156 (pso-v2-ep2, docs/dc/258-patch-progression.md). Written by tools/dc/progress156.py: do not edit.\n"
        "Online progression kept offline: when THIS client sets a progression quest flag online (bosses, areas,\n"
        "Dark Falz; 18 flags), the flag is also written in the saved character (char_file_part2 + 0x44), with its\n"
        "offline equivalent (0x17->0x18, 0x20->0x21, 0x2A->0x30). Same code as ext/progress155 (docs/dc/257).\n"
        "\n"
        "Content: our loader (tools/dc/newserv_patch.py, LOADER), its data block, then the code.\n"
        f"  guard     {GUARD[0]:08X} must be {GUARD[1]:08X} (entry 0x75 of the subcommand table), else returns 2\n"
        f"  hook      {HOOK_AT:08X}: {HOOK_OLD:08X} (sub6x75_handler) -> {entry:08X} (ext155_sub6x75), written last;\n"
        "            any other value (extension, other patch) returns 3 and nothing is written\n"
        f"  code      {CODE_AT:08X}..{CODE_AT + len(payload):08X} ({len(payload)} bytes), free zone of the executable;\n"
        "            every word must be zero or already ours, else returns 4; data cache written back (ocbwb)\n"
        "  returns 1 when applied or already applied (idempotent: newserv sends it at each connection)\n"
        "Version: 2OEF only (US v2 and its Enhancement Pack; other versions: addresses not known)."
    )
    ns.write_s(out, blob, META, VERSIONS, header)
    print(f"2. fichier : {out} ({out.stat().st_size} octets de texte, code B2 {len(blob)} octets)")
    print("3. relecture :")
    ok = review_s(out, payload, entry, work)
    if not ok:
        raise SystemExit("relecture en échec")
    return 0


def review_s(path, payload, entry, work, say=print):
    ns = _load("newserv_patch")
    blob, meta, vers = ns.read_s(path)
    info = ns.parse_blob(blob, pathlib.Path(work) / "ns-read")
    checks = [
        ("méta et version", meta == META and vers == [VERSIONS]),
        ("charge = code de la phase 155 lié en 8C296E00 (octet pour octet)", info["payload"] == payload),
        (f"destination {info['dest']:08X}", info["dest"] == CODE_AT),
        (f"garde {info['guard'][0]:08X} = {info['guard'][1]:08X}", info["guard"] == GUARD),
        (f"mot de table {info['hook'][0]:08X} : {info['hook'][1]:08X} -> {info['hook'][2]:08X} (_ext155_sub6x75)",
         info["hook"] == (HOOK_AT, HOOK_OLD, entry)),
        (f"chargeur = LOADER de newserv_patch.py ({len(info['loader'])} octets)", True),
    ]
    for what, good in checks:
        say(f"- {what} : {'OK' if good else 'ÉCHEC'}")
    return all(g for _w, g in checks)


# ---- executable patch, GDI -----------------------------------------------------------------------------
def patched_exe(dec, payload, entry):
    new = bytearray(dec)
    new[CODE_AT - LOAD:CODE_AT - LOAD + len(payload)] = payload
    struct.pack_into("<I", new, HOOK_AT - LOAD, entry)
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


def build(a):
    work = pathlib.Path(a.work or (pathlib.Path(a.gdi).resolve().parent / "work")).resolve()
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    dec = read_dec()
    say("1. code et zone :")
    payload, nm, _used = link(work, say)
    if not zone_checks(dec, payload, work / "stub", say):
        raise SystemExit("contrôles en échec")
    entry = nm[ENTRY]
    say("2. essai du code :")
    st = selftest_image(work / "st-exe", patched_exe(dec, payload, entry), nm)
    if not report(say, "code lié, dans l'exécutable patché", st):
        raise SystemExit("essai en échec")
    new = patched_exe(dec, payload, entry)
    ext = _load("extension")
    jpn = ext.xor(new)
    say(f"3. DP_ADDRESS.JPN : {len(jpn)} octets (taille d'origine), code en {CODE_AT:08X}, mot {HOOK_AT:08X} = {entry:08X}")
    gb = _load("gdi_build")
    gdi = pathlib.Path(a.gdi).resolve()
    res = gb.build(os.path.expanduser(a.cdi), str(gdi), {"DP_ADDRESS.JPN": jpn}, say=say)
    ok = gb.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    say("4. relecture de l'exécutable dans le GDI :")
    back = gb.GdiIso(res["gdi"]).read_file("DP_ADDRESS.JPN")
    got = ext.xor(back)
    runs = diff_runs(dec, got)
    want = diff_runs(dec, patched_exe(dec, payload, entry))
    gd = (gb.GD_PVD_ADDR, gb.GD_PVD_ADDR + 4)
    gd_runs = diff_runs(dec[gd[0] - LOAD:gd[1] - LOAD], struct.pack("<I", gb.PVD_GD), gd[0])
    expect = sorted(want + gd_runs)
    nbytes = sum(e - s for s, e in runs)
    good = ok and runs == expect and len(back) == len(dec)
    shown = []
    for s, e in runs:                       # display: runs closer than 8 bytes merged (the check uses every byte)
        if shown and s - shown[-1][1] < 8:
            shown[-1] = [shown[-1][0], e, shown[-1][2] + e - s]
        else:
            shown.append([s, e, e - s])
    for s, e, n in shown:
        what = ("code" if CODE_AT <= s < CODE_AT + len(payload) else "mot de table 0x75" if HOOK_AT <= s < HOOK_AT + 4
                else "mot GD-ROM gdg_fs_pvd (gdi_build)" if gd[0] <= s < gd[1] else "INATTENDU")
        say(f"   {s:08X}..{e:08X} : {n} octets changés ({what})")
    say(f"- exécutable décodé du GDI = dp_address.dec + {nbytes} octets en {len(runs)} plages ; attendu : "
        f"{'OK' if runs == expect else 'ÉCHEC'}")
    say(f"- code relu en {CODE_AT:08X} = code lié : {'OK' if got[CODE_AT - LOAD:CODE_AT - LOAD + len(payload)] == payload else 'ÉCHEC'} ; "
        f"mot {HOOK_AT:08X} = {u32(got, HOOK_AT):08X}")
    say("5. essai du code lu dans le GDI :")
    st = selftest_image(work / "st-gdi", got, nm)
    good &= report(say, "exécutable lu dans le GDI", st)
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


# ---- qemu-sh4: the 15 cases of phase 155 on the code as installed ---------------------------------------
TRAMP = (0xD001, 0x402B, 0x0009, 0x0009)   # mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long target


def selftest_image(work, exe_image, nm):
    """exe_image: the executable as loaded at 8C010000 (with the code and the table word). Returns the list of
    (case, ok) of ext/progress155/selftest.cpp, or a string on error, or None without qemu-sh4."""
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
    t, glob, undef = ext.object_to_asm((d / "out.o").read_bytes(), "t")
    # the test's globals move to their game addresses: rename the definitions, keep the references
    for g in GLOBALS:
        if f"{g}:" not in t:
            return f"{g} : définition absente de selftest.cpp"
        t = t.replace(f"\t.global {g}\n{g}:", f"\t.global {g}_test\n{g}_test:")
    (d / "t.s").write_text(t)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "t.o"), str(d / "t.s")])
    (d / "start.s").write_text(p155.SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    hook = u32(exe_image, HOOK_AT)
    game = dict(_global_addrs())
    syms = {"_ext155_sub6x75": hook, "_ext155_is_progress_flag": nm["_ext155_is_progress_flag"],
            "_ext155_set_saved": nm["_ext155_set_saved"]}
    syms.update({g: game[g] for g in GLOBALS})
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
    for f in FUNCS:                          # the game's functions -> the test's (trampolines in the image)
        a = game[f]
        struct.pack_into("<4HI", img, a - LOAD, *TRAMP, tnm[f])
    elf = d / "t.exe"
    elf.write_bytes(ns.elf_two(low, 0x10001000, bytes(img), LOAD))
    elf.chmod(0o755)
    r = subprocess.run([qemu, str(elf)], capture_output=True, timeout=120)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    return [(w >> 1, bool(w & 1)) for w in words]


def _global_addrs():
    ext = _load("extension")
    text = (EXT / "progress155.cpp").read_text()
    return ext.at_syms(text).items()


def report(say, what, st):
    p155 = _load("progress155")
    if st is None:
        say(f"- {what} : qemu-sh4 absent, essai non fait")
        return False
    if not isinstance(st, list):
        say(f"- {what} : ÉCHEC ({st})")
        return False
    bad = [c for c, ok in st if not ok]
    say(f"- {what} : {len(st) - len(bad)}/{len(st)} cas de ext/progress155/selftest.cpp OK"
        + (f", en échec : {bad}" if bad else "") + " (fonctions du jeu = trampolines, globales à leurs adresses, "
        "6x75 par l'adresse du mot de table)")
    return not bad and len(st) == p155.NCASES


def selftest(a):
    work = pathlib.Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    dec = read_dec()
    payload, nm, _used = link(work)
    ok = True
    ns = _load("newserv_patch")
    print("chargeur newserv (image factice) :")
    st = ns.selftest(work / "loader", hook=(HOOK_AT, HOOK_OLD, nm[ENTRY]), dest=CODE_AT, payload=payload)
    if st is None:
        print("- qemu-sh4 absent")
        return 1
    for n, good, det in st:
        ok &= good
        print(f"- {n} : {'OK' if good else 'ÉCHEC'} ({det})")
    path = pathlib.Path(a.patch or NEWSERV_S)
    print(f"patch newserv {path} :")
    if not review_s(path, payload, nm[ENTRY], work):
        ok = False
    blob = ns.read_s(path)[0]
    img = bytearray(IMAGE_END - LOAD)
    img[:len(dec)] = dec
    r0, after = ns.run_loader(work / "ns-run", blob, bytes(img), LOAD)
    runs = diff_runs(img, after)
    good = r0 == 1 and all(CODE_AT <= s and e <= CODE_AT + len(payload) or HOOK_AT <= s and e <= HOOK_AT + 4
                           for s, e in runs)
    ok &= good
    print(f"- chargeur du .s sur l'exécutable d'origine (+ bss) : r0 = {r0}, {len(runs)} plages changées, "
          f"toutes dans le code ou le mot de table : {'OK' if good else 'ÉCHEC'}")
    r0b, again = ns.run_loader(work / "ns-run2", blob, after, LOAD)
    good = r0b == 1 and again == after
    ok &= good
    print(f"- appliqué une deuxième fois : r0 = {r0b}, image identique : {'OK' if good else 'ÉCHEC'}")
    ok &= report(print, "code installé par le patch newserv", selftest_image(work / "st-ns", after[:len(dec)], nm))
    if a.gdi:
        gb = _load("gdi_build")
        ext = _load("extension")
        got = ext.xor(gb.GdiIso(a.gdi).read_file("DP_ADDRESS.JPN"))
        same = got[CODE_AT - LOAD:CODE_AT - LOAD + len(payload)] == after[CODE_AT - LOAD:CODE_AT - LOAD + len(payload)] \
            and u32(got, HOOK_AT) == u32(after, HOOK_AT)
        ok &= same
        print(f"- GDI {a.gdi} : code et mot de table identiques à ceux du patch newserv : {'OK' if same else 'ÉCHEC'}")
        ok &= report(print, "exécutable lu dans le GDI", selftest_image(work / "st-gdi", got, nm))
    print("RÉSULTAT :", "OK" if ok else "ÉCHEC")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["newserv", "build", "selftest"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", help="build : dossier de sortie ; selftest : disc.gdi à relire")
    ap.add_argument("--out", help="newserv : fichier .s")
    ap.add_argument("--patch", help="selftest : fichier .s (défaut : patches/newserv/...)")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.cmd == "newserv":
        return newserv(a)
    if a.cmd == "build":
        if not (a.cdi and a.gdi):
            ap.error("build --cdi IN.cdi --gdi DIR")
        return build(a)
    if not a.work:
        ap.error("selftest --work DIR")
    return selftest(a)


if __name__ == "__main__":
    sys.exit(main())
