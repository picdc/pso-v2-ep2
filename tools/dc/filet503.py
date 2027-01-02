#!/usr/bin/env python3
"""Phase 503 (docs/dc/649-garde-fous-alignement.md) : option de construction --filet-alignement, et essai du filet.

  --filet-alignement   ajoute ext/filet503 : un accès de 16 ou 32 bits mal aligné est refait octet par octet au lieu de figer
                       la console. Compteur ext503_compteur ; bord de l'image magenta au premier rattrapage. Prototype.
  (absente)            défaut : rien de la phase 503 de ce côté dans l'image.

tools/dc/image260.py (donc tools/dc/zone249.py, l'image commune) appelle configure() : l'option est retirée de la ligne de
commande avant les argparse ; le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/filet-alignement.json.

  python3 -I tools/dc/filet503.py --selftest DOSSIER     essai sous qemu-system-sh4 (machine r2d : un SH-4 complet, qui lève
                                                        l'erreur d'adresse), avec le vrai traitant d'exception du SDK

L'essai charge l'exécutable du jeu à son adresse, copie l'entrée d'exception du SDK (syIntExpISRTop, 8C3797AC) en VBR + 0x100
comme le jeu le fait, et provoque des accès mal alignés. Le retour passe par syIntMasterISR_2 (8C3799D8), non modifié.
Il tourne deux fois : programme avec SR.RB = 0, puis SR.RB = 1. Rien de la Dreamcast n'est imité (ni vidéo, ni son).
"""
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION = "--filet-alignement"
EXT = EP2 / "ext" / "filet503" / "ext.json"
QEMU = "qemu-system-sh4"
RAM, VBR, ESSAI, BUF = 0x8C000000, 0x8C00F400, 0x8C900000, 0x8C910000
ISR_TOP, ISR_2, CODE, LAST, INT, NEST = 0x8C3797AC, 0x8C3799D8, 0x8C379B7C, 0x8C379B74, 0x8C379B78, 0x8C379B80
SCIF = 0xFFE8000C


def _load(name):
    import importlib.util
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def take(argv):
    """Retire --filet-alignement de argv ; rend True si elle y était."""
    if any(a.startswith(OPTION + "=") for a in argv):
        raise SystemExit(f"{OPTION} ne prend pas de valeur")
    n = argv.count(OPTION)
    if n > 1:
        raise SystemExit(f"{OPTION} donnée {n} fois")
    argv[:] = [a for a in argv if a != OPTION]
    return n == 1


def configure(work, zone154, argv=None):
    """Lit l'option ; si elle est là, ajoute ext/filet503 à la chaîne. Rend le choix."""
    on = take(sys.argv if argv is None else argv)
    if on:
        zone154.INCLUDES.append(EXT)
    if work:
        (pathlib.Path(work) / "filet-alignement.json").write_text(json.dumps({"filet_alignement": on}) + "\n", encoding="utf-8")
    print("phase 503 : filet d'alignement " + ("présent (prototype : compteur ext503_compteur, bord magenta)" if on else "absent (défaut)"))
    return on


# ---- essai -------------------------------------------------------------------------------------
def octet(i):
    """Contenu du tampon de l'essai : positif jusqu'à 63, négatif ensuite (extension de signe des mots de 16 bits)."""
    return (0x10 + i) if i < 64 else (0x80 + i) & 0xFF


def v32(o):
    return sum(octet(o + k) << (8 * k) for k in range(4))


def v16(o):
    v = octet(o) | (octet(o + 1) << 8)
    return (v - 0x10000 if v & 0x8000 else v) & 0xFFFFFFFF


# (nom, préparation {registre: valeur}, instructions, contrôles [(registre ou « m:décalage » ou « v:symbole », valeur)], rattrapages)
CAS = [
    ("mov.l @r1,r2", {"r1": BUF + 1, "r8": 0x88}, ["mov.l @r1,r2"], [("r2", v32(1)), ("r1", BUF + 1), ("r8", 0x88)], 1),
    ("mov.w @r1,r2", {"r1": BUF + 3}, ["mov.w @r1,r2"], [("r2", v16(3))], 1),
    ("mov.w @r1,r2 négatif", {"r1": BUF + 65}, ["mov.w @r1,r2"], [("r2", v16(65))], 1),
    ("mov.l @r9+,r10", {"r9": BUF + 2}, ["mov.l @r9+,r10"], [("r10", v32(2)), ("r9", BUF + 6)], 1),
    ("mov.w @r9+,r10", {"r9": BUF + 5}, ["mov.w @r9+,r10"], [("r10", v16(5)), ("r9", BUF + 7)], 1),
    ("mov.l r2,@r1", {"r1": BUF + 0x101, "r2": 0xA1B2C3D4}, ["mov.l r2,@r1"], [("m:100", 0xB2C3D400), ("m:104", 0xA1)], 1),
    ("mov.w r2,@r1", {"r1": BUF + 0x109, "r2": 0xA1B2C3D4}, ["mov.w r2,@r1"], [("m:108", 0x00C3D400)], 1),
    ("mov.l r2,@-r1", {"r1": BUF + 0x11B, "r2": 0x11223344}, ["mov.l r2,@-r1"],
     [("m:114", 0x44000000), ("m:118", 0x00112233), ("r1", BUF + 0x117)], 1),
    ("mov.l @(8,r1),r2", {"r1": BUF + 1}, ["mov.l @(8,r1),r2"], [("r2", v32(9))], 1),
    ("mov.l r2,@(4,r1)", {"r1": BUF + 0x121, "r2": 0x55667788}, ["mov.l r2,@(4,r1)"], [("m:124", 0x66778800), ("m:128", 0x55)], 1),
    ("mov.w @(2,r1),r0", {"r1": BUF + 1}, ["mov.w @(2,r1),r0"], [("r0", v16(3))], 1),
    ("mov.w r0,@(2,r1)", {"r1": BUF + 0x131, "r0": 0x1234BEEF}, ["mov.w r0,@(2,r1)"], [("m:130", 0xEF000000), ("m:134", 0xBE)], 1),
    ("mov.l @(r0,r1),r2", {"r0": 5, "r1": BUF}, ["mov.l @(r0,r1),r2"], [("r2", v32(5))], 1),
    ("mov.l r2,@(r0,r1)", {"r0": 3, "r1": BUF + 0x140, "r2": 0xCAFEBABE}, ["mov.l r2,@(r0,r1)"],
     [("m:140", 0xBE000000), ("m:144", 0x00CAFEBA)], 1),
    ("mov.l @(4,gbr),r0", {"r1": BUF + 1}, ["ldc r1,gbr", "mov.l @(4,gbr),r0"], [("r0", v32(5))], 1),
    ("mov.w @(2,gbr),r0", {"r1": BUF + 1}, ["ldc r1,gbr", "mov.w @(2,gbr),r0"], [("r0", v16(3))], 1),
    ("r12, r14 (pile)", {"r12": BUF + 7, "r14": 0x1234}, ["mov.l @r12,r14"], [("r14", v32(7)), ("r12", BUF + 7)], 1),
    ("fmov.s @r1,fr3", {"r1": BUF + 1}, ["fmov.s @r1,fr3", "flds fr3,fpul", "sts fpul,r2"], [("r2", v32(1))], 1),
    ("fmov.s @r1+,fr4", {"r1": BUF + 2}, ["fmov.s @r1+,fr4", "flds fr4,fpul", "sts fpul,r2"], [("r2", v32(2)), ("r1", BUF + 6)], 1),
    ("fmov.s @(r0,r1),fr2", {"r0": 6, "r1": BUF + 1}, ["fmov.s @(r0,r1),fr2", "flds fr2,fpul", "sts fpul,r2"], [("r2", v32(7))], 1),
    ("fmov.s fr5,@r1", {"r1": BUF + 0x151, "r2": 0x3F80ABCD}, ["lds r2,fpul", "fsts fpul,fr5", "fmov.s fr5,@r1"],
     [("m:150", 0x80ABCD00), ("m:154", 0x3F)], 1),
    ("fmov.s fr5,@-r1", {"r1": BUF + 0x16B, "r2": 0x40490FDB}, ["lds r2,fpul", "fsts fpul,fr5", "fmov.s fr5,@-r1"],
     [("m:164", 0xDB000000), ("m:168", 0x0040490F), ("r1", BUF + 0x167)], 1),
    ("fmov.s, banc 1 (frchg)", {"r1": BUF + 9}, ["frchg", "fmov.s @r1,fr7", "flds fr7,fpul", "sts fpul,r2", "frchg"], [("r2", v32(9))], 1),
    ("créneau de bra", {"r1": BUF + 1, "r2": 0}, ["bra 7f", "mov.l @r1,r2", "mov #0,r2", "7:"], [("r2", v32(1))], 1),
    ("créneau de jsr et de rts", {"r1": BUF + 2, "r3": "sous", "r10": 0, "r11": 0}, ["jsr @r3", "mov.l @r1,r2"],
     [("r2", v32(2)), ("r10", v32(2)), ("r11", 0x77)], 2),
    ("créneau de bsr", {"r1": BUF + 2, "r10": 0, "r11": 0}, ["bsr sous", "mov.l @r1,r2"], [("r2", v32(2)), ("r11", 0x77)], 2),
    ("créneau de bt/s pris", {"r1": BUF + 1, "r2": 0}, ["sett", "bt/s 7f", "mov.l @r1,r2", "mov #0,r2", "7:"], [("r2", v32(1))], 1),
    ("créneau de bt/s non pris", {"r1": BUF + 1, "r2": 0, "r9": 1}, ["clrt", "bt/s 7f", "mov.l @r1,r2", "mov #2,r9", "7:"],
     [("r2", v32(1)), ("r9", 2)], 1),
    ("créneau de bf/s pris", {"r1": BUF + 1, "r2": 0}, ["clrt", "bf/s 7f", "mov.l @r1,r2", "mov #0,r2", "7:"], [("r2", v32(1))], 1),
    ("créneau de jmp", {"r1": BUF + 3, "r3": "saut", "r2": 0}, ["jmp @r3", "mov.l @r1,r2", "mov #0,r2", "saut:"], [("r2", v32(3))], 1),
    ("créneau de braf", {"r1": BUF + 3, "r3": 2, "r2": 0}, ["braf r3", "mov.l @r1,r2", "mov #0,r2", "nop"], [("r2", v32(3))], 1),
    # 64 bits (FPSCR.SZ) : laissé au traitant d'avant, qui, dans l'essai, compte et saute l'instruction
    ("refus : fmov de 64 bits", {"r1": BUF + 1, "r2": 0x00140001, "r9": 0x00040001},
     ["lds r2,fpscr", ".word 0xf218", "lds r9,fpscr"], [("v:refus_essai", 1), ("v:_ext503_refus", 1)], 0),
]


def essai_asm(sr):
    """Programme d'essai : un caractère par cas (o ou X), puis le compteur en hexadécimal, puis un point."""
    out = [".text", ".global _start", "_start:",
           "mov.l l_sr,r0", "ldc r0,sr", "mov.l l_vbr,r0", "ldc r0,vbr", "mov.l l_pile,r15", "mov.l l_scif,r13",
           "mov.l l_fpscr,r0", "lds r0,fpscr",
           "mov.l l_int,r0", "mov.l l_pile_int,r1", "mov.l r1,@r0",           # syIntIntStack
           "mov.l l_nest,r0", "mov #0,r1", "mov.l r1,@r0",                   # syIntNest
           "mov.l l_table,r0", "mov.l l_refus,r1", "mov.l r1,@r0", "mov.l r1,@(4,r0)",
           "mov.l l_bord,r0", "mov #0,r1", "mov.l r1,@r0",
           "mov.l l_poser,r0", "mov.l l_vbr,r4", "jsr @r0", "nop",
           "bra cas0", "nop", ".balign 4",
           f"l_sr: .long {sr:#x}", f"l_vbr: .long {VBR:#x}", f"l_pile: .long {RAM + 0xF000:#x}", f"l_scif: .long {SCIF:#x}",
           "l_fpscr: .long 0x00040001", f"l_int: .long {INT:#x}", f"l_pile_int: .long {ESSAI + 0x80000:#x}",
           f"l_nest: .long {NEST:#x}", f"l_table: .long {VBR + 0x1DC:#x}", "l_refus: .long refus", "l_bord: .long _ext503_bord",
           "l_poser: .long _ext503_poser",
           # traitant d'avant, pour l'essai : compte, puis saute l'instruction (SPC rangé en haut de la pile d'interruption)
           "refus:", "mov.l 1f,r0", "mov.l @r0,r1", "add #1,r1", "mov.l r1,@r0", "mov.l 2f,r0", "mov.l @r0,r0", "add #-8,r0",
           "mov.l @r0,r1", "add #2,r1", "rts", "mov.l r1,@r0", ".balign 4", "1: .long refus_essai", f"2: .long {INT:#x}",
           "sous:", "mov #0x77,r11", "rts", "mov.l @r1,r10", ".balign 4"]
    for k, (_nom, prep, ins, ctl, _n) in enumerate(CAS):
        lits = []

        def lit(v):
            lits.append(v)
            return f"c{k}_{len(lits) - 1}"

        out.append(f"cas{k}:")
        out += [f"mov.l {lit(v)},{r}" for r, v in prep.items()]
        out += ins
        for quoi, v in ctl:
            if quoi[0] == "r":
                s = "r6" if quoi == "r7" else "r7"
                out += [f"mov.l {lit(v)},{s}", f"cmp/eq {s},{quoi}", f"bf faux{k}"]
            else:
                a = f"{BUF + int(quoi[2:], 16):#x}" if quoi[0] == "m" else quoi[2:]
                out += [f"mov.l {lit(a)},r6", "mov.l @r6,r6", f"mov.l {lit(v)},r7", "cmp/eq r7,r6", f"bf faux{k}"]
        out += ["mov #111,r7", f"bra cas{k + 1}", "mov.b r7,@r13", f"faux{k}:", "mov #88,r7", f"bra cas{k + 1}", "mov.b r7,@r13", ".balign 4"]
        out += [f"c{k}_{i}: .long {v if isinstance(v, str) else hex(v)}" for i, v in enumerate(lits)]
    # fin : compteur en 8 chiffres, puis « . »
    out += [f"cas{len(CAS)}:", "mov.l 1f,r1", "mov.l @r1,r1", "mov #8,r2",
            "3:", "rotl r1", "rotl r1", "rotl r1", "rotl r1", "mov r1,r0", "and #15,r0", "cmp/hi r4,r0", "mov #9,r4", "cmp/hi r4,r0",
            "bf 4f", "add #7,r0", "4:", "add #48,r0", "mov.b r0,@r13", "dt r2", "bf 3b",
            "mov #46,r0", "mov.b r0,@r13", "5:", "bra 5b", "nop", ".balign 4", "1: .long _ext503_compteur",
            ".section .bss.essai,\"aw\",@nobits", ".balign 4", "refus_essai: .long 0"]
    return "\n".join(out) + "\n"


def selftest(work, exe=None):
    """[(SR du programme, [(cas, ok)], compteur, compteur attendu)] ; None sans qemu-system-sh4 ; une chaîne en cas d'erreur."""
    qemu = shutil.which(QEMU)
    if not qemu:
        return None
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    jeu = pathlib.Path(exe or ext.ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    d = pathlib.Path(work) / "filet503"
    d.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("EXT_TMP", str(d))
    tmp = d / "src"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    mwc.compile_source(EXT.parent / "filet503.cpp", [], str(tmp))
    t, _g, undef = ext.object_to_asm((tmp / "out.o").read_bytes(), "f")
    (d / "filet.s").write_text(t)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "filet.o"), str(d / "filet.s")])
    sym = {"_syIntLastStack": LAST, "_syIntIntStack": INT, "_syIntNest": NEST, "_vsync_callback": ESSAI, "_syIntBrkRteRte": ESSAI}
    if undef - set(sym):
        return f"symboles inconnus de l'essai : {sorted(undef - set(sym))}"
    res = []
    for sr in (0x400000F0, 0x600000F0):
        (d / "essai.s").write_text(essai_asm(sr))
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "essai.o"), str(d / "essai.s")])
        ld = ["ENTRY(_start)", "SECTIONS {", f" .all {ESSAI:#x} : {{ *essai.o(.text) *(.text.*) *(.rodata.*) *(.data.*) *(.bss.*) }}", "}"]
        ld += [f"{n} = {v:#x};" for n, v in sym.items()]
        (d / "t.ld").write_text("\n".join(ld) + "\n")
        ext.run(["sh-elf-ld", "-EL", "-T", str(d / "t.ld"), "-o", str(d / "t.elf"), str(d / "essai.o"), str(d / "filet.o")])
        ext.run(["sh-elf-objcopy", "-O", "binary", str(d / "t.elf"), str(d / "t.bin")])
        code = (d / "t.bin").read_bytes()
        if len(code) > BUF - ESSAI:
            return "programme d'essai trop long"
        ram = bytearray(BUF + 0x1000 - RAM)
        ram[0x10000:0x10000 + len(jeu)] = jeu
        # entrée d'exception : le modèle du SDK, avec les deux mots que syIntInit y pose (relevés dans un vidage du jeu)
        top = bytearray(jeu[ISR_TOP - 0x8C010000:ISR_TOP - 0x8C010000 + 0x38])
        struct.pack_into("<I", top, 0x28, CODE)
        struct.pack_into("<I", top, 0x34, ISR_2)
        ram[VBR + 0x100 - RAM:VBR + 0x100 - RAM + len(top)] = top
        ram[ESSAI - RAM:ESSAI - RAM + len(code)] = code
        ram[BUF - RAM:BUF - RAM + 128] = bytes(octet(i) for i in range(128))
        (d / "ram.bin").write_bytes(ram)
        q = subprocess.Popen([qemu, "-M", "r2d", "-display", "none", "-monitor", "none", "-serial", "null", "-serial", "stdio",
                              "-device", f"loader,file={d / 'ram.bin'},addr={RAM & 0x1FFFFFFF:#x},force-raw=on",
                              "-device", f"loader,addr={ESSAI:#x},cpu-num=0"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        sortie, fin = b"", time.time() + 30
        os.set_blocking(q.stdout.fileno(), False)
        while time.time() < fin and not sortie.endswith(b".") and q.poll() is None:      # le programme boucle après le point
            sortie += q.stdout.read() or b""
            time.sleep(0.02)
        q.kill()
        q.wait()
        s = sortie.decode("latin-1")
        if not s.endswith(".") or len(s) != len(CAS) + 9:
            return f"SR {sr:08X} : sortie inattendue {s[:80]!r}"
        res.append((sr, [(CAS[k][0], s[k] == "o") for k in range(len(CAS))], int(s[len(CAS):-1], 16), sum(c[4] for c in CAS)))
    return res


def report_selftest(say, st):
    if st is None:
        say(f"essai du filet : non fait ({QEMU} absent)")
        return False
    if not isinstance(st, list):
        say(f"essai du filet : ÉCHEC ({st})")
        return False
    ok = True
    for sr, cas, n, attendu in st:
        bad = [c for c, good in cas if not good]
        say(f"essai du filet sous {QEMU}, SR du programme {sr:08X} : {len(cas) - len(bad)}/{len(cas)} cas OK, "
            f"{n} accès rattrapés (attendu {attendu})" + (f", en échec : {bad}" if bad else ""))
        ok = ok and not bad and n == attendu
    return ok


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--selftest":
        return 0 if report_selftest(print, selftest(os.path.abspath(sys.argv[2]))) else 1
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
