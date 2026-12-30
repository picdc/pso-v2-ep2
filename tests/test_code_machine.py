"""Banc d'essai du lot B : vraies fonctions du jeu exécutées sous qemu-sh4, et patchs compilés une seule fois.

Machine charge l'exécutable (d'origine ou patché) en 8C010000, son .bss à zéro, et déroule un petit script :
appels (r4..r7, r0 relevé), écritures, copies, relevés de mémoire. Une fonction du jeu peut être remplacée par un
talon qui note ses arguments. Processeur seul : ni caches, ni matériel Dreamcast.
Les tests de ce fichier vérifient le banc lui-même ; les autres fichiers test_code_*.py l'importent."""
import bisect
import contextlib
import functools
import io
import os
import pathlib
import random
import shutil
import struct
import subprocess
import tempfile
import unittest

import prives
from common import BASE, DECOMP, EXE, REPO, TOOLS, exe, functions, tool

BSS_END = 0x8C5DE000                 # fin du .bss : 8C5DDC20 (symbols/memory-map.csv, _BSG_END)
LOW, USER, LOG, SCRIPT = 0x10001000, 0x10100000, 0x10400000, 0x10800000
STACK = (LOG - 0x80000, LOG)          # pile du banc, à une place fixe (pas celle de qemu)
LOGP = LOG                           # mot : pointeur de fin du journal ; enregistrements de 32 octets ensuite
TRAMP = (0xD001, 0x402B, 0x0009, 0x0009)     # mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long cible

# Compilateur, éditeur de liens et émulateur : sans eux, les tests concernés sautent.
MWSHC = DECOMP / "tools/external/dc-gcc-cw/x/CodeWarrior/SDK2.00/Tools/Command_Line_Tools"
RELINK = DECOMP / "build/relink/dp_address.relink.bin"
PREUVES = DECOMP / "tests/mwshc"      # sources recompilées du jeu, non distribuées : toute extension recompile system_init
_miss = [t for t in ("qemu-sh4", "sh-elf-as", "sh-elf-ld", "sh-elf-objcopy", "sh-elf-nm") if not shutil.which(t)]
needs_qemu = unittest.skipIf(_miss or not EXE.exists(), f"absent : {_miss or EXE}")
needs_build = unittest.skipIf(_miss or not all(p.exists() for p in (EXE, MWSHC, RELINK, PREUVES)),
                              f"absent : {_miss or [str(p) for p in (EXE, MWSHC, RELINK, PREUVES) if not p.exists()]}")

INTERP = """
    .text
    .global _start
_start:
    mov   #0,r0
    lds   r0,fpscr
    mov.l L_sp,r15
    mov.l L_script,r8
loop:
    mov.l @r8+,r0
    tst   r0,r0
    bt    op_end
    cmp/eq #1,r0
    bt    op_call
    cmp/eq #2,r0
    bt    op_w32
    cmp/eq #3,r0
    bt    op_w8
    cmp/eq #4,r0
    bt    op_dump
    cmp/eq #5,r0
    bt    op_fill
    bra   op_copy
    nop
op_end:
    mov   #1,r3
    mov   #0,r4
    trapa #0x11
op_call:
    mov   #0,r0
    lds   r0,fpscr
    mov.l @r8+,r0
    mov.l @r8+,r4
    mov.l @r8+,r5
    mov.l @r8+,r6
    jsr   @r0
    mov.l @r8+,r7
    mov.l L_word,r5
    mov.l r0,@r5
    bra   out
    mov   #4,r6
op_w32:
    mov.l @r8+,r1
    mov.l @r8+,r2
    bra   loop
    mov.l r2,@r1
op_w8:
    mov.l @r8+,r1
    mov.l @r8+,r2
    bra   loop
    mov.b r2,@r1
op_dump:
    mov.l @r8+,r5
    mov.l @r8+,r6
out:
    mov   #4,r3
    mov   #1,r4
    trapa #0x13
    bra   loop
    nop
op_fill:
    mov.l @r8+,r1
    mov.l @r8+,r2
    mov.l @r8+,r3
1:  mov.b r2,@r1
    dt    r3
    bf/s  1b
    add   #1,r1
    bra   loop
    nop
op_copy:
    mov.l @r8+,r1
    mov.l @r8+,r2
    mov.l @r8+,r3
1:  mov.b @r2+,r0
    mov.b r0,@r1
    dt    r3
    bf/s  1b
    add   #1,r1
    bra   loop
    nop
! Talon commun : r0 = {numéro, valeur rendue, suivre r5 ?}. Note r4..r7 et, sur demande, 8 octets en r5.
stub_common:
    mov.l L_logp,r1
    mov.l @r1,r2
    mov.l @r0,r3
    mov.l r3,@r2
    mov.l r4,@(4,r2)
    mov.l r5,@(8,r2)
    mov.l r6,@(12,r2)
    mov.l r7,@(16,r2)
    mov.l @(8,r0),r3
    tst   r3,r3
    bt    2f
    mov.l @r5,r3
    mov.l r3,@(20,r2)
    mov.l @(4,r5),r3
    mov.l r3,@(24,r2)
2:  add   #32,r2
    mov.l r2,@r1
    rts
    mov.l @(4,r0),r0
    .balign 4
L_script: .long SCRIPT
L_sp:     .long LOGP - 16
L_word:   .long word
L_logp:   .long LOGP
word:     .long 0
"""


class Script:
    """Suite d'opérations ; chaque relevé est rendu dans l'ordre par Machine.run."""

    def __init__(self):
        self.w, self.sizes = [], []

    def call(self, fn, r4=0, r5=0, r6=0, r7=0, keep=True):
        self.w += [1, fn, r4, r5, r6, r7]
        self.sizes.append((4, keep))
        return self

    def w32(self, a, v):
        self.w += [2, a, v]
        return self

    def w8(self, a, v):
        self.w += [3, a, v]
        return self

    def dump(self, a, n):
        self.w += [4, a, n]
        self.sizes.append((n, True))
        return self

    def fill(self, a, v, n):
        self.w += [5, a, v, n]
        return self

    def copy(self, d, s, n):
        self.w += [6, d, s, n]
        return self

    def data(self, a, b):
        for i, x in enumerate(b):
            self.w8(a + i, x)
        return self

    def clear_log(self):
        return self.w32(LOGP, LOG + 32)


class Machine:
    """image : exécutable chargé en BASE ; stubs : {adresse: (valeur rendue, suivre r5)} ; extra : segments."""

    def __init__(self, image, stubs=None, extra=None):
        self.stubs = list((stubs or {}).items())
        asm = INTERP
        for k, (_a, (ret, deref)) in enumerate(self.stubs):
            asm += (f"\n    .balign 4\n    .global stub{k}\nstub{k}: mov.l 1f,r0\n    mov.l 3f,r1\n    jmp @r1\n    nop\n"
                    f"    .balign 4\n1: .long 2f\n3: .long stub_common\n2: .long {k},{ret & 0xFFFFFFFF:#x},{int(deref)}\n")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "a.s").write_text(asm)
            _run(["sh-elf-as", "--isa=sh4", "-little", "--defsym", f"SCRIPT={SCRIPT:#x}", "--defsym",
                  f"LOGP={LOGP:#x}", "-o", d / "a.o", d / "a.s"])
            _run(["sh-elf-ld", "-EL", f"-Ttext={LOW:#x}", "-e", f"{LOW:#x}", "-o", d / "a.elf", d / "a.o"])
            _run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "a.elf", d / "a.bin"])
            self.code = (d / "a.bin").read_bytes()
            nm = {x.split()[2]: int(x.split()[0], 16) for x in _run(["sh-elf-nm", d / "a.elf"]).splitlines()}
        self.stub_at = [nm[f"stub{k}"] for k in range(len(self.stubs))]
        img = bytearray(image)
        starts = sorted(functions())
        for k, (a, _v) in enumerate(self.stubs):
            if a in functions():                     # la place du saut ne déborde pas sur la fonction suivante
                assert starts[bisect.bisect_right(starts, a)] - a >= 12, f"{a:08X} trop courte pour un talon"
            struct.pack_into("<4HI", img, a - BASE, *TRAMP, self.stub_at[k])
        self.image, self.extra = bytes(img), dict(extra or {})

    def stub(self, a):
        """Adresse du talon qui remplace a (à ranger dans une fausse vtable, par exemple)."""
        return self.stub_at[[x for x, _v in self.stubs].index(a)]

    def run(self, script, timeout=120):
        seg = [(LOW, self.code, len(self.code)), (USER, b"", LOG - USER),
               (LOG, struct.pack("<I", LOG + 32), SCRIPT - LOG),
               (SCRIPT, struct.pack(f"<{len(script.w) + 1}I", *[x & 0xFFFFFFFF for x in script.w], 0), 0),
               (BASE, self.image, BSS_END - BASE)]
        seg += [(a, b, len(b)) for a, b in self.extra.items()]
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.exe"
            p.write_bytes(elf(LOW, seg))
            p.chmod(0o755)
            r = subprocess.run([shutil.which("qemu-sh4"), str(p)], capture_output=True, timeout=timeout,
                               cwd=d)                # un vidage de plantage reste dans le dossier temporaire
        if r.returncode or len(r.stdout) != sum(n for n, _k in script.sizes):
            raise RuntimeError(f"qemu-sh4 : code {r.returncode}, {len(r.stdout)} octets, {r.stderr[-300:]!r}")
        out, o = [], 0
        for n, keep in script.sizes:
            if keep:
                out.append(struct.unpack_from("<I", r.stdout, o)[0] if n == 4 else r.stdout[o:o + n])
            o += n
        return out


def log_entries(raw):
    """Journal relevé depuis LOG : [(numéro du talon, r4, r5, r6, r7, mot en r5, mot en r5+4)]. Une adresse de pile
    vaut -1 : elle dépend de la profondeur d'appel, qu'un patch change sans conséquence."""
    end = struct.unpack_from("<I", raw, 0)[0] - LOG
    if end > len(raw):
        raise RuntimeError("journal plus long que le relevé")
    return [tuple(-1 if 0 < i < 5 and STACK[0] <= x < STACK[1] else x
                  for i, x in enumerate(struct.unpack_from("<7I", raw, o))) for o in range(32, end, 32)]


def elf(entry, segments):
    """ELF SH petit-boutiste minimal : segments (adresse, octets, taille en mémoire)."""
    n = len(segments)
    eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, entry, 52, 0, 0, 52, 32, n,
                     40, 0, 0)
    ph, body, off = b"", b"", 0x1000
    for a, b, mem in segments:
        off += (a - off) % 0x1000
        body = body.ljust(off - 0x1000, b"\0") + b
        ph += struct.pack("<8I", 1, off, a, a, len(b), max(mem, len(b)), 7, 0x1000)
        off += len(b)
    return (eh + ph).ljust(0x1000, b"\0") + body


def _run(cmd):
    r = subprocess.run([str(x) for x in cmd], capture_output=True, text=True)
    if r.returncode:
        if absent := prives.raison_sortie(r.stderr):
            raise unittest.SkipTest(absent)
        raise RuntimeError(f"{cmd[0]} : {r.stderr[-400:]}")
    return r.stdout


# ---- patchs, compilés une fois par processus dans un dossier temporaire ----------------------------------
_TMP = tempfile.TemporaryDirectory(prefix="p158b-")
WORK_B = pathlib.Path(_TMP.name)
os.environ.setdefault("EXT_TMP", str(WORK_B))
quiet = functools.partial(contextlib.redirect_stdout, io.StringIO())


@functools.lru_cache(None)
def mod(name):
    return tool(name)


@functools.lru_cache(None)
def link156():
    """(charge, symboles) du code de la phase 155 lié en 8C296E00."""
    with quiet():
        payload, nm, _used = mod("progress156").link(WORK_B / "l156")
    return payload, nm


@functools.lru_cache(None)
def link157():
    with quiet():
        return mod("connect157").link(WORK_B / "l157")


@functools.lru_cache(None)
def extension(name):
    """Extension ext/NAME construite par tools/dc/extension.py, sans image disque : dict des fichiers produits."""
    out = WORK_B / name
    r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(REPO / "ext" / name / "ext.json"),
                        "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    sym = {}
    for line in (out / "ext.map").read_text().splitlines():
        if not line.endswith("(jeu)"):
            sym[line.split()[1]] = int(line.split()[0], 16)
    pk = (out / "package.bin").read_bytes()
    _m, _v, base, size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    hooks = list(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    return dict(exe=(out / "exe.bin").read_bytes(), jpn=(out / "DP_ADDRESS.JPN").read_bytes(), package=pk, base=base,
                payload=pk[32 + 8 * n:], bss=bss, hooks=hooks, sym=sym, report=r.stdout)


def ext_image(name):
    """Mémoire après le talon : (exécutable avec ses branchements, {base: charge + bss})."""
    e = extension(name)
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}


@functools.lru_cache(None)
def image156():
    payload, nm = link156()
    return mod("progress156").patched_exe(exe(), payload, nm["_ext155_sub6x75"])


def image157(screens=("frais", "avis", "fai", "regles"), conn=1, with156=False):
    payload, nm = link157()
    p156 = (mod("progress156"), link156()[0], link156()[1]["_ext155_sub6x75"]) if with156 else None
    return mod("connect157").patched_exe(exe(), payload, nm, list(screens), conn, p156)


@functools.lru_cache(None)
def image_newserv():
    """Exécutable tel que le laisse le chargeur du .s versionné, exécuté sous qemu-sh4."""
    ns = mod("newserv_patch")
    blob = ns.read_s(mod("progress156").NEWSERV_S)[0]
    r0, after = ns.run_loader(WORK_B / "ns", blob, exe(), BASE)
    assert r0 == 1, f"chargeur newserv : r0 = {r0}"
    return after


def diff(a, b):
    """Adresses des octets qui diffèrent."""
    assert len(a) == len(b)
    out = []
    for o in range(0, len(a), 4096):
        if a[o:o + 4096] != b[o:o + 4096]:
            out += [BASE + i for i in range(o, min(o + 4096, len(a))) if a[i] != b[i]]
    return out


@needs_qemu
class Banc(unittest.TestCase):
    """Le banc exécute bien le code du jeu : sinon aucun des essais différentiels ne vaut."""

    def test_fonctions_pures(self):
        # 8C12BC64 memset, 8C18ECD0 __l_divs / 8C18EE08 __l_mods : arithmétique connue
        rng = random.Random(158)
        s, want = Script(), []
        for _ in range(50):
            n, v = rng.randrange(1, 200), rng.randrange(256)
            s.fill(USER, 0x5A, 256).call(0x8C12BC64, USER, v, n, keep=False).dump(USER, 256)
            want.append(bytes([v]) * n + b"\x5a" * (256 - n))
        self.assertEqual(Machine(exe()).run(s), want)

    def test_talon_note_les_arguments(self):
        s = Script().w32(USER, 0x11223344).w32(USER + 4, 0x55667788)
        s.call(0x8C177B58, 7, USER, 9, 10).dump(LOG, 96)
        r0, raw = Machine(exe(), {0x8C177B58: (0xCAFE, True)}).run(s)
        self.assertEqual(r0, 0xCAFE)
        self.assertEqual(log_entries(raw), [(0, 7, USER, 9, 10, 0x11223344, 0x55667788)])

    def test_mutation_de_code_vue(self):
        # quest_flag_set (8C177B58) neutralisée (rts ; nop) : le drapeau n'est plus posé
        bad = bytearray(exe())
        struct.pack_into("<2H", bad, 0x8C177B58 - BASE, 0x000B, 0x0009)
        s = Script().call(0x8C177B58, 0x17, keep=False).call(0x8C177D48, 0x17)
        self.assertEqual(Machine(exe()).run(s), [1])
        self.assertEqual(Machine(bytes(bad)).run(s), [0])
