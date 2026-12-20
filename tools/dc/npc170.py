#!/usr/bin/env python3
"""Companion NPC patches (phase 170, docs/dc/290-pnj.md).

New behaviours of the NPCs of the player's party, compiled from ext/npc170/npc170.cpp and linked at CODE_AT in the
free zone of the executable, after the code of phase 157; three data words change:
  equipiers  consumables refilled on Pioneer 2, the NPC revives the player (Moon Atomizer), mates and fluids used
             while poisoned, paralysed or confused
Patches of the PSO solo enhancement project (user's newserv fork), applied here to the executable itself, at the
same addresses (newserv may send its own version again):
  experience  ExpShare: EXP for the local player when an NPC kills alone
  armes       NoWeaponDrop: no weapon dropped on death
  ranimer     NpcRevive: Moon Atomizer and Reverser can target a dead NPC, with the sparkles
  infini      NpcInfiniteItems: NPC stacks never shrink (not in the default: the refill makes it useless)

Commands:
  python3 -I tools/dc/npc170.py newserv [--out patches/newserv/NpcCompanions.s] [--atomiseurs N]
  python3 -I tools/dc/npc170.py build --cdi IN_EP.cdi --gdi DIR [--patchs LIST|tout] [--atomiseurs N]
                                [--with-156] [--with-157] [--connexion 1|2] [--work DIR]
Checks of the behaviours: tests/test_code_pnj.py. GDIs stay out of the repository.
"""
import argparse
import os
import pathlib
import shutil
import struct
import sys
import importlib.util

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


c157 = _load("connect157")
LOAD, ZONE, u32, read_dec, diff_runs = c157.LOAD, c157.ZONE, c157.u32, c157.read_dec, c157.diff_runs

SRC = EP2 / "ext" / "npc170" / "npc170.cpp"
# The "free zone" is an empty Japanese input dictionary (8C296274): index at 8C296674, then eight pages of learnt words.
# read_temp (8C1F6974) parses every page as a chain of records, the first halfword being the length of the first one:
# code over the start of a page is taken for words. The code goes inside the pages and leaves their first word at 0.
PAGES, PAGE = 0x8C297674, 0x400
CODE_AT = 0x8C297680                     # page 0, 32-byte aligned, after phase 157 (ends at 8C297190)
TAKEN = [(0x8C296BA0, 0x8C296CB0, "trampolines newserv"), (0x8C296D00, 0x8C296DDC, "talon d'extension"),
         (0x8C296E00, 0x8C297030, "code de la phase 156"), (0x8C297040, 0x8C297190, "code de la phase 157")]
ATOM_SYM = "_npc170_atomizers"
HOOKS = [(0x8C275084, 0x8C10C8C0, "_npc170_run_task", "vtable de TNpcPlayer, run_task"),
         (0x8C10CA0C, 0x8C10CA18, "_npc170_decide_mode", "TNpcPlayer_run_task -> TNpcPlayer_decide_mode"),
         (0x8C2F9178, 0x8C110984, "_npc170_sub6x69", "table des sous-commandes, entrée 0x69")]
GUARD = (0x8C2F9174, 0x00070069)         # key of entry 0x69 of the subcommand table
NEWSERV_S = EP2 / "patches" / "newserv" / "NpcCompanions.s"
META = {"visibility": "all", "name": "NPC companions",
        "description": "NPCs refill on\\nPioneer 2, revive\\nyou, and heal\\nwhen poisoned", "show_return_value": None}

# Trampolines: our text, from the facts of docs/85 of decomp and of the user's fork.
EXP_ASM = """
\ttst r14,r14
\tbt 1f
0:\tlds.l @r15+,pr            ! the 12 displaced bytes: end of enemy_award_experience
\tmov.l @r15+,r11
\tmov.l @r15+,r12
\tmov.l @r15+,r13
\trts
\tmov.l @r15+,r14
1:\tmov.l L_slot,r0          ! no human attacker: the local player, if there is one
\tmov.l @r0,r0
\tshll2 r0
\tmov.l L_players,r1
\tmov.l @(r0,r1),r14
\ttst r14,r14
\tbt 0b
\tmov.l L_resume,r0
\tjmp @r0
\tnop
\t.balign 4
L_slot:\t.long 0x8C428D48
L_players:\t.long 0x8C42D92C
L_resume:\t.long 0x8C0128A2
"""
SPARK_ASM = """
\tmov.l r14,@-r15
\tsts.l pr,@-r15
\tmov.l L_lie,r0
\tjsr @r0                  ! player_death_create_local_task(player), as before
\tmov r4,r14
\tmov.w L_type,r0
\tmov.w @(r0,r14),r0
\tcmp/eq #3,r0
\tbf 1f
\tmov.l L_spark,r0
\tjsr @r0                  ! Player_create_revivable_effect(player)
\tmov r14,r4
1:\tlds.l @r15+,pr
\trts
\tmov.l @r15+,r14
L_type:\t.word 0x308
\t.balign 4
L_lie:\t.long 0x8C1EF724
L_spark:\t.long 0x8C03B930
"""
INFINITE_ASM = """
\tmov.l L_owner,r0
\tmov.l @(r0,r4),r0          ! item owner
\ttst r0,r0
\tbt 1f
\tmov.l L_slot,r1
\tmov.l @r1,r1
\tshll2 r1
\tmov.l L_players,r2
\tadd r2,r1
\tmov.l @r1,r1
\tcmp/eq r1,r0
\tbt 1f
\trts                        ! not the local player's: done, count unchanged
\tmov #1,r0
1:\tmov.l r14,@-r15          ! the displaced instructions of TItemObj::remove_count
\tmov.l r13,@-r15
\tmov r5,r14
\tsts.l pr,@-r15
\tmov r4,r13
\tmov.l @(0x18,r4),r0
\tmov.l L_resume,r1
\tjmp @r1
\tnop
\t.balign 4
L_owner:\t.long 0x13C
L_slot:\t.long 0x8C428D48
L_players:\t.long 0x8C42D92C
L_resume:\t.long 0x8C0E76E0
"""
JUMP = "01D02B4009000900"                  # mov.l @(4,pc),r0 ; jmp @r0 ; nop ; nop ; .long target
# patch -> [(address, original bytes, new bytes or assembler text)]
OLD = {
    "experience": [(0x8C296BA0, None, EXP_ASM),
                   (0x8C012980, "264FF66BF66CF66D0B00F66E", JUMP + "A06B298C")],
    "armes": [(0x8C02BBA0, None, "0B0001E0")],
    "ranimer": [(0x8C296C80, None, SPARK_ASM),
                (0x8C0D9EE8, "00800700", "00000700"), (0x8C03B94E, "0388", "7F88"),
                (0x8C1EF654, "24F71E8C", "806C298C"), (0x8C1EF5C4, "24F71E8C", "806C298C")],
    "infini": [(0x8C296C00, None, INFINITE_ASM),
               (0x8C0E76D4, "E62FD62F536E224F436D4650", JUMP + "006C298C")],
}
PATCHES = ["equipiers", *OLD]
DEFAULT = ["equipiers", "experience", "armes", "ranimer"]


def assemble(text, at, work):
    ext = _load("extension")
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    (work / "t.s").write_text("\t.text\n" + text)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "t.o"), str(work / "t.s")])
    ext.run(["sh-elf-ld", "-EL", f"-Ttext={at:#x}", "-e", f"{at:#x}", "-o", str(work / "t.elf"), str(work / "t.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(work / "t.elf"), str(work / "t.bin")])
    b = (work / "t.bin").read_bytes()
    return b + bytes(-len(b) % 4)


def sections(ext, obj):
    """[(name, size)] of the loaded sections of the object, in order."""
    out = []
    for line in ext.run(["sh-elf-objdump", "-h", str(obj)]).splitlines():
        f = line.split()
        if len(f) >= 7 and f[0].isdigit() and int(f[2], 16) and f[1].startswith((".text", ".rodata", ".data")):
            out.append((f[1], int(f[2], 16)))
    return out


def page_starts_empty(a, new):
    """No byte of the block over the first word of a page of the dictionary, unless it is 0."""
    return not any(new[p - a + i] for p in range(PAGES, ZONE[1], PAGE) for i in range(4) if 0 <= p - a + i < len(new))


def link_unit(src, code_at, work, prefix):
    """A C++ unit compiled by mwshc, linked at code_at around the starts of the pages. (payload, {symbol}, {game symbol})."""
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    work = pathlib.Path(work)
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    os.environ.setdefault("EXT_TMP", str(work))
    defs = ext.at_syms(src.read_text())
    mwc.compile_source(src, [], str(work))
    t, glob, undef = ext.object_to_asm((work / "out.o").read_bytes(), "c")
    (work / "c.s").write_text(t)
    missing = sorted(set(undef) - set(glob) - set(defs))
    if missing:
        raise SystemExit(f"symboles sans adresse : {missing}")
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "c.o"), str(work / "c.s")])
    used = {n: defs[n] for n in sorted(set(undef) - set(glob))}
    ld = ["OUTPUT_FORMAT(elf32-shl)", "OUTPUT_ARCH(sh)", "SECTIONS {", f"  . = {code_at:#x};", "  .code : {"]
    at = code_at
    for name, size in sections(ext, work / "c.o"):
        at = (at + 3) & ~3
        end = PAGES + ((at - PAGES) // PAGE + 1) * PAGE          # start of the next page
        if at + size > end:
            at = end + 4
            ld.append(f"    . = {at:#x} - {code_at:#x};")
        ld.append(f"    . = ALIGN(4); *({name})")
        at += size
    ld += ["    . = ALIGN(4);", "  } =0", "  __code_end = .;",
          "  .nobss (NOLOAD) : { *(.bss.*) }", "  __bss_end = .;", "}"]
    ld += [f"{n} = {v:#x};" for n, v in used.items()]
    (work / "c.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(work / "c.ld"), "-o", str(work / "c.elf"), str(work / "c.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".code", str(work / "c.elf"), str(work / "code.bin")])
    nm = {}
    for line in ext.run(["sh-elf-nm", str(work / "c.elf")]).splitlines():
        v, _t, n = line.split(None, 2)
        nm[n] = int(v, 16)
    payload = bytearray((work / "code.bin").read_bytes())
    if nm["__code_end"] - code_at != len(payload) or nm["__bss_end"] != nm["__code_end"]:
        raise SystemExit("lien : taille inattendue ou bss non vide")
    return bytes(payload), {n: v for n, v in nm.items() if n.startswith(prefix)}, used


def link(work, say=print, atomizers=3):
    """npc170.cpp linked at CODE_AT. Returns (payload, {symbol: address})."""
    if not 0 <= atomizers <= 10:
        raise SystemExit("--atomiseurs : 0 à 10")
    payload, own, used = link_unit(SRC, CODE_AT, pathlib.Path(work) / "link170", "_npc170")
    payload = bytearray(payload)
    if u32(payload, own[ATOM_SYM], CODE_AT) != 3:
        raise SystemExit("mot des atomiseurs : valeur liée inattendue")
    struct.pack_into("<I", payload, own[ATOM_SYM] - CODE_AT, atomizers)
    say(f"- code : {SRC.relative_to(EP2)} (mwshc), lié en {CODE_AT:08X}..{CODE_AT + len(payload):08X} "
        f"({len(payload)} octets) ; {len(used)} symboles du jeu ; {atomizers} atomiseurs par PNJ")
    return bytes(payload), own


def blocks(patches, work, atomizers=3, say=print):
    """[(address, original bytes, new bytes, label)] of the chosen patches."""
    out = []
    dec = read_dec()
    for k in patches:
        if k == "equipiers":
            payload, nm = link(work, say, atomizers)
            out.append((CODE_AT, bytes(len(payload)), payload, "code des équipiers"))
            out += [(a, struct.pack("<I", o), struct.pack("<I", nm[f]), w) for a, o, f, w in HOOKS]
            continue
        for a, old, new in OLD[k]:
            new = assemble(new, a, pathlib.Path(work) / "asm" / f"{a:08X}") if "\n" in new else bytes.fromhex(new)
            if old is None and ZONE[0] <= a < ZONE[1]:
                old = bytes(len(new))
            old = bytes.fromhex(old) if isinstance(old, str) else old or dec[a - LOAD:a - LOAD + len(new)]
            out.append((a, old, new, k))
    return out


def checks(dec, bl, say=print):
    """Original bytes as expected, free zone really free (executable and virgin dump), no overlap."""
    ok = True
    ram = c157.DUMPS / "pso-ram.bin"
    ram = ram.read_bytes() if ram.exists() else None
    for a, old, new, what in bl:
        good = len(old) == len(new) and dec[a - LOAD:a - LOAD + len(old)] == old
        if ram:
            good &= ram[a - 0x8C000000:a - 0x8C000000 + len(old)] == old
        if ZONE[0] <= a < ZONE[1]:
            end = a + len(new)
            good &= not any(old) and end <= ZONE[1] and page_starts_empty(a, new)
            if a == CODE_AT:
                good &= all(end <= s or a >= e for s, e, _w in TAKEN)
            good &= not any(a <= v < end for v in struct.unpack(f"<{len(dec) // 4}I", dec[:len(dec) & ~3]))
        ok &= good
        say(f"- {a:08X}..{a + len(new):08X} ({what}) : {'OK' if good else 'ÉCHEC'}")
    spans = sorted((a, a + len(n)) for a, _o, n, _w in bl)
    ok &= all(x[1] <= y[0] for x, y in zip(spans, spans[1:]))
    return ok


def patched_exe(image, bl):
    new = bytearray(image)
    for a, _old, b, _w in bl:
        new[a - LOAD:a - LOAD + len(b)] = b
    return bytes(new)


# ---- newserv -------------------------------------------------------------------------------------------
def newserv(a):
    work = pathlib.Path(a.work or EP2.parent / "scratch" / "p170" / "work").resolve()
    ns = _load("newserv_patch")
    bl = blocks(["equipiers"], work, a.atomiseurs)
    if not checks(read_dec(), bl):
        raise SystemExit("contrôles en échec")
    payload = bl[0][2]
    hooks = [(x, u32(o, x, x), u32(n, x, x)) for x, o, n, _w in bl[1:]]
    blob = ns.make_blob_multi(work / "ns", GUARD, hooks, CODE_AT, payload)
    out = pathlib.Path(a.out or NEWSERV_S).resolve()
    ns.write_s(out, blob, META, ["2OEF"],
               "Phase 170 (pso-v2-ep2, docs/dc/290-pnj.md). Written by tools/dc/npc170.py: do not edit.\n"
               "NPC companions ($npc, quests) led by this client: consumables refilled on Pioneer 2, the NPC revives\n"
               f"the player with a Moon Atomizer ({a.atomiseurs} per NPC), mates and fluids used while poisoned, paralysed\n"
               "or confused. Source: ext/npc170/npc170.cpp.\n\n"
               "Content: our loader (tools/dc/newserv_patch.py, LOADER_MULTI), its data block, then the code.\n"
               f"  guard     {GUARD[0]:08X} must be {GUARD[1]:08X}, else returns 2\n"
               + "".join(f"  hook      {h[0]:08X}: {h[1]:08X} -> {h[2]:08X}\n" for h in hooks)
               + f"  code      {CODE_AT:08X}..{CODE_AT + len(payload):08X} ({len(payload)} bytes), free zone\n"
               "  returns 1 when applied or already applied, 3 if a hook is taken, 4 if the zone is taken\n"
               "Version: 2OEF only.")
    info = ns.parse_blob_multi(ns.read_s(out)[0], work / "ns-read")
    good = info == dict(guard=GUARD, hooks=hooks, dest=CODE_AT, payload=payload)
    print(f"- {out} : code B2 {len(blob)} octets, relecture {'OK' if good else 'ÉCHEC'}")
    return 0 if good else 1


# ---- GDI -----------------------------------------------------------------------------------------------
def base_image(a, work, say):
    """The executable with the options of phases 156 and 157."""
    dec = read_dec()
    if not (a.with_156 or a.with_157):
        return dec
    p156 = None
    if a.with_156:
        mod, pl, nm = c157.p156_parts(work, say)
        p156 = (mod, pl, nm[mod.ENTRY])
    if a.with_157:
        pl, nm = c157.link(work, say)
        return c157.patched_exe(dec, pl, nm, list(c157.HOOKS), int(a.connexion), p156)
    return p156[0].patched_exe(dec, p156[1], p156[2])


def parse_patches(s):
    out = DEFAULT if not s else PATCHES if s == "tout" else [x.strip() for x in s.split(",") if x.strip()]
    bad = [x for x in out if x not in PATCHES]
    if bad:
        raise SystemExit(f"--patchs : {bad} ; choix : {', '.join(PATCHES)} ou tout")
    return list(out)


def build(a):
    gdi = pathlib.Path(a.gdi).resolve()
    work = pathlib.Path(a.work or gdi.parent / "work").resolve()
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    patches = parse_patches(a.patchs)
    say(f"patchs : {', '.join(patches)} ; 156 {'oui' if a.with_156 else 'non'}, 157 {'oui' if a.with_157 else 'non'}")
    dec = read_dec()
    bl = blocks(patches, work, a.atomiseurs, say)
    if not checks(dec, bl, say):
        raise SystemExit("contrôles en échec")
    new = patched_exe(base_image(a, work, say), bl)
    ext, gb = _load("extension"), _load("gdi_build")
    res = gb.build(os.path.expanduser(a.cdi), str(gdi), {"DP_ADDRESS.JPN": ext.xor(new)}, say=say)
    ok = gb.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    got = ext.xor(gb.GdiIso(res["gdi"]).read_file("DP_ADDRESS.JPN"))
    want = bytearray(new)
    struct.pack_into("<I", want, gb.GD_PVD_ADDR - LOAD, gb.PVD_GD)
    ok &= got == bytes(want)
    say(f"- exécutable relu dans le GDI : {sum(e - s for s, e in diff_runs(dec, got))} octets changés, "
        f"{'OK' if got == bytes(want) else 'ÉCHEC'}")
    with open(gdi / "SHA1SUMS", "w") as f:
        for p in sorted(gdi.iterdir()):
            if p.name != "SHA1SUMS" and p.is_file():
                f.write(f"{c157.sha1(p)}  {p.name}\n")
    say(f"- {gdi / 'disc.gdi'} ; track03.bin sha1 {c157.sha1(gdi / 'track03.bin')}")
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["newserv", "build"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", help="dossier de sortie")
    ap.add_argument("--patchs", help=f"{', '.join(PATCHES)} ou tout (défaut : {', '.join(DEFAULT)})")
    ap.add_argument("--atomiseurs", type=int, default=3, help="atomiseurs lunaires par PNJ (0 à 10, défaut 3)")
    ap.add_argument("--with-156", action="store_true", help="progression en ligne gardée hors ligne")
    ap.add_argument("--with-157", action="store_true", help="connexion rapide")
    ap.add_argument("--connexion", choices=["1", "2"], default="1")
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.cmd == "newserv":
        return newserv(a)
    if not (a.cdi and a.gdi):
        ap.error("build --cdi IN.cdi --gdi DIR")
    return build(a)


if __name__ == "__main__":
    sys.exit(main())
