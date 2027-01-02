#!/usr/bin/env python3
"""Build a code extension of the game and a CDI that loads it (phase 142, docs/dc/247-extension-1.md).

Strategy B of ../pso-v2-ep2/docs/04-edition-des-liens.md: the main executable stays the relink A
(build/relink/dp_address.relink.bin, sha1 cf11fa9e...); new code and data go to an extension
linked at a fixed address at the top of the RAM, in a zone taken from the malloc9 heap.

Pieces (all checked against the image before use):
  reserve   8C03071C system_init is recompiled from its proof (tests/mwshc/units/vt8C26C9D0.cpp)
            with a lower heap end (0x0D000000 -> the extension base): syMallocInit never hands out
            the zone [base, 8D000000). Written in place (same size, one pool word).
  sources   C/C++ files of the extension, compiled by mwshc as the proofs (tools/mw_compare.py),
            converted to GNU assembler (".reloc" + addend in the word, as tools/relink.py) and
            linked by sh-elf-ld at the base. Game symbols: "// @sym ADDR NAME" lines of the
            sources, then symbols/functions.csv and symbols/globals.csv (C names, "_" + name).
  proof functions
            a function of a proof, recompiled after textual edits (find/replace in a copy of the
            proof): the unmodified copy must equal the image; the addresses of its symbols are
            read in the image (word - addend), as tools/dc/make_patch.py does. Linked in the
            extension under a label of its own.
  hooks     written at boot by the stub, only if the extension package is valid:
              detour  12 bytes at a function start: mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop ; .long T
              word    one 32-bit word (vtable slot, pool literal, table entry) = T, or a raw
                      "value" (a float literal, a game address) instead of a "target"
                      (phase 148: "offset", hex, is added to the address of the target: a word
                      that pointed into a table moved by tools/dc/relocate.py)
  include   (phase 143) a manifest may list other manifests in "include": their sources, proof
            functions and hooks are added (paths relative to each manifest; a source is compiled
            once). base, limit and stub_at come from the top manifest. Each included manifest
            stays usable alone.
  exe_data  (phase 243) data written into the executable on the disc, at build time (no RAM, no hook):
              {"at": ADDR, "file": BIN, "orig_sha1": SHA1 of the bytes replaced, "what": TEXT}; the file
              path is relative to its manifest. Refused if the bytes in place differ from orig_sha1 or
              if a hook word falls inside.
  stub      tools/dc/ext_stub.s, linked in the free zone (8C296D00), entered through the word
            8C01002C (entry of the game read by KATSUO.SEA, 8C34D788 _INIT): checks the package,
            copies it to the base, zeroes the bss, writes the hooks, cleans the caches, jumps
            to _INIT.
  package   appended to DP_ADDRESS.JPN at offset 0x409800 (sector 2067): the loader reads the
            whole file to 8C800000 but decodes and copies only 0x0010241C words (docs/247 §1).

Output (--out DIR): exe.bin (decoded main executable), main.patch (its changes, format of
tools/dc/cdi_patch.py), ext.bin and ext.map, package.bin, DP_ADDRESS.JPN (encoded), report.txt; with
--cdi IN --cdi-out OUT: a CDI written by tools/dc/cdi_iso.py (the file grows into the free tail of
the track; 1ST_READ.BIN moves to its end), read back and checked; with --cdi IN --gdi DIR (phase 149,
docs/254): a GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py), read back and checked the same way (the
GD-ROM word gdg_fs_pvd 8C403CE8 is the only other change of the executable).

The outputs contain the game: keep them out of the repository (pso/scratch/...).

Usage:
  python3 tools/dc/extension.py ext/demo142/ext.json --out DIR [--cdi IN.cdi --cdi-out OUT.cdi] [--gdi GDI_DIR]
  python3 tools/dc/extension.py ext/ui143/ext.json --out DIR      (phase 143, docs/248)
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent          # pso-v2-ep2/tools/dc
EP2 = HERE.parents[1]                                     # pso-v2-ep2
ROOT = (EP2 / "decomp").resolve()                         # pso-v2-decomp (lien decomp/)
LOAD = 0x8C010000
KEY = 0x0010241C
DECODED = KEY * 4                     # bytes decoded by IWASHI.SEA (8C00427A): 0x409070
EXT_OFF = 0x409800                    # package offset in DP_ADDRESS.JPN (first sector after the exe)
BUFFER = 0x8C800000                   # read buffer of 1ST_READ.BIN (8C012EDE)
ENTRY_WORD = 0x8C01002C               # entry pointer read by KATSUO.SEA (8C008452)
INIT = 0x8C34D788                     # _INIT
RAM_END = 0x8D000000
MAGIC = 0x584F5350                    # 'PSOX'
DETOUR0, DETOUR1 = struct.unpack("<II", bytes.fromhex("01d02b4009000900"))   # mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop
RELINK_SHA1 = "cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19"
SYSTEM_INIT = 0x8C03071C
SYSTEM_INIT_PROOF = "tests/mwshc/units/vt8C26C9D0.cpp"
HEAP_END_TEXT = "& 0xe0000000 | 0x0d000000)"


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


def fail(msg):
    raise SystemExit(f"extension.py : {msg}")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        fail(f"{' '.join(map(str, cmd))[:200]} :\n{r.stdout}{r.stderr}")
    return r.stdout


def hx(s):
    return int(str(s), 16)


# ---- ELF objects of mwshc --------------------------------------------------------------------
def elf_read(raw):
    if raw[:4] != b"\x7fELF":
        fail("objet ELF attendu")
    shoff, = struct.unpack_from("<I", raw, 0x20)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", raw, 0x2E)
    secs = []
    for i in range(shnum):
        nm, typ, flags, _a, off, size, link, info, align, ent = struct.unpack_from("<IIIIIIIIII", raw, shoff + i * shentsize)
        secs.append(dict(nm=nm, type=typ, flags=flags, size=size, link=link, info=info, align=max(align, 1),
                         data=raw[off:off + size] if typ != 8 else bytes(size)))
    stro = secs[shstrndx]
    for x in secs:
        x["name"] = stro["data"][x["nm"]:stro["data"].index(b"\0", x["nm"])].decode("latin-1")
    syms = []
    for x in secs:
        if x["type"] == 2:
            st = secs[x["link"]]["data"]
            for k in range(x["size"] // 16):
                n, val, _sz, info, _o, shndx = struct.unpack_from("<IIIBBH", x["data"], k * 16)
                syms.append(dict(name=st[n:st.index(b"\0", n)].decode("latin-1"), value=val, shndx=shndx,
                                 bind=info >> 4, type=info & 0xF))
    rels = {}
    for x in secs:
        if x["type"] in (4, 9):
            step = 12 if x["type"] == 4 else 8
            for k in range(x["size"] // step):
                o, inf = struct.unpack_from("<II", x["data"], k * step)
                add = struct.unpack_from("<i", x["data"], k * step + 8)[0] if x["type"] == 4 else 0
                rels.setdefault(x["info"], []).append((o, inf >> 8, inf & 0xFF, add))
    return secs, syms, rels


DATA_ALIGN = 4                        # phase 503 : alignement minimal des données de l'extension et des modules
DATA_LABELS = set()                   # étiquettes de données vues par object_to_asm (sections et symboles globaux)


def misaligned_data(nm, lo=0, hi=1 << 32):
    """Étiquettes de données liées à une adresse qui n'est pas un multiple de DATA_ALIGN, dans [lo, hi)."""
    return sorted((v, n) for n, v in nm.items() if n in DATA_LABELS and lo <= v < hi and v % DATA_ALIGN)


def refuse_misaligned(what, bad):
    if bad:
        fail(f"{what} : données mal alignées (multiple de {DATA_ALIGN} attendu) : "
             + ", ".join(f"{n} {v:08X}" for v, n in bad[:8]) + (f" … ({len(bad)})" if len(bad) > 8 else ""))


def asm_name(n):
    return n if re.fullmatch(r"[A-Za-z_.$][A-Za-z0-9_.$]*", n) else '"' + n + '"'


def object_to_asm(raw, tag):
    """GNU assembler for an mwshc object: one section per input section, R_SH_DIR32 as .reloc with
    the addend in the word (GNU ld applies R_SH_DIR32 in place). Returns (text, globals, undefined)."""
    secs, syms, rels = elf_read(raw)
    out, glob, undef = [], [], set()
    labels = {}                          # section -> {offset: [names]}
    for s in syms:
        if s["bind"] == 1 and 0 < s["shndx"] < len(secs):
            labels.setdefault(s["shndx"], {}).setdefault(s["value"], []).append(s["name"])
            glob.append(s["name"])
        elif s["bind"] == 1 and s["shndx"] == 0 and s["name"]:
            undef.add(s["name"])
    for i, x in enumerate(secs):
        if not (x["flags"] & 2) or x["type"] not in (1, 8):        # SHF_ALLOC, PROGBITS / NOBITS
            continue
        kind = "text" if x["flags"] & 4 else ("bss" if x["type"] == 8 else ("data" if x["flags"] & 1 else "rodata"))
        attr = {"text": '"ax",@progbits', "data": '"aw",@progbits', "rodata": '"a",@progbits', "bss": '"aw",@nobits'}[kind]
        out.append(f"\t.section .{kind}.{tag}.{i},{attr}")
        # Phase 503 (docs/dc/649) : mwshc aligne un tableau d'octets sur 1 ; lu par mots, il gèlerait la console.
        out.append(f"\t.balign {x['align'] if kind == 'text' else max(x['align'], DATA_ALIGN)}")
        out.append(f"\t.global _ext_s_{tag}_{i}")
        out.append(f"_ext_s_{tag}_{i}:")
        lab = labels.get(i, {})
        if kind != "text":
            DATA_LABELS.add(f"_ext_s_{tag}_{i}")
            DATA_LABELS.update(n for names in lab.values() for n in names)
        if kind == "bss":
            pos = 0
            for off in sorted(lab):
                if off > pos:
                    out.append(f"\t.zero {off - pos}")
                    pos = off
                for n in lab[off]:
                    out += [f"\t.global {asm_name(n)}", f"{asm_name(n)}:"]
            if x["size"] > pos:
                out.append(f"\t.zero {x['size'] - pos}")
            continue
        relo = {o: (k, t, a) for o, k, t, a in rels.get(i, [])}
        data, o = x["data"], 0
        while o < len(data):
            for n in lab.get(o, []):
                out += [f"\t.global {asm_name(n)}", f"{asm_name(n)}:"]
            if o in relo:
                k, t, a = relo[o]
                if t != 1:
                    fail(f"{tag} : relocation de type {t} non prise en charge (R_SH_DIR32 seul)")
                s = syms[k]
                if 0 < s["shndx"] < len(secs) and s["bind"] != 1:   # local symbol, section symbol
                    target, word = f"_ext_s_{tag}_{s['shndx']}", s["value"] + a
                elif 0 < s["shndx"] < len(secs):
                    target, word = asm_name(s["name"]), a
                else:
                    target, word = asm_name(s["name"]), a
                    undef.add(s["name"])
                if struct.unpack_from("<I", data, o)[0]:
                    fail(f"{tag} : mot relogé non nul en +0x{o:X} (addend en place inattendu)")
                out += [f"\t.reloc ., R_SH_DIR32, {target}", f"\t.long {word & 0xFFFFFFFF:#x}"]
                o += 4
                continue
            out.append(f"\t.byte {data[o]:#x}")
            o += 1
        for n in lab.get(len(data), []):
            out += [f"\t.global {asm_name(n)}", f"{asm_name(n)}:"]
    return "\n".join(out) + "\n", glob, undef


# ---- modules (phase 192, docs/dc/312) ---------------------------------------------------------
# A module is a group of sources linked apart, loaded by the resident code into a heap block (ext/zone192)
# and freed after use. Resident -> module: only functions, through a thunk that jumps through
# _ext_ovl_ptrs[k] (the "absent" function, which returns 0, while the module is not loaded). Module ->
# resident and game: direct. Module -> other module: refused. File: header, exports, relocations, payload.
MOD_MAGIC, MOD_A, MOD_B = 0x4D4F5350, 0x0C000000, 0x0E000000    # 'PSOM' ; two link addresses


# Phase 486 (docs/dc/632) : vide le cache d'instructions (CCR.ICI), à appeler par son adresse P2. Le manuel du SH-4 demande au moins
# huit instructions en P2 entre l'écriture de CCR et le saut vers une zone cachée ; syCacheICI_P2_ du SDK n'en a aucune.
ICI_P2 = """\t.section .text.icip2,"ax",@progbits
\t.balign 32
\t.global _ext_ici_p2
_ext_ici_p2:
\tmov.l 1f,r3
\tmov.w 2f,r2
\tmov.l @r3,r0
\tor r2,r0
\tmov.l r0,@r3
\tnop
\tnop
\tnop
\tnop
\tnop
\tnop
\tnop
\tnop
\trts
\tnop
2:\t.short 0x0800
\t.balign 4
1:\t.long 0xff00001c
"""


def module_thunks(work, mod_asm, wanted, mod_glob):
    """Resident side: one thunk per module function the resident code uses, and the pointer table."""
    called = sorted(n for n in wanted if n in mod_glob)
    bad = []
    for n in called:
        k = mod_glob[n]
        o = [f for f, _t, g, _u in mod_asm[k] if n in g][0]
        obj = work / ("m_" + o[:-2] + ".o")
        run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(obj), "-"], input=[t for f, t, _g, _u in mod_asm[k] if f == o][0])
        kind = [l.split()[1] for l in run(["sh-elf-nm", str(obj)]).splitlines() if l.split()[-1] == n]
        if kind != ["T"]:
            bad.append(f"{n} ({k})")
    if bad:
        fail("le code résident lit des données de module : " + ", ".join(bad))
    out = ["\t.section .text.ovl,\"ax\",@progbits", "\t.balign 4", "\t.global _ext_ovl_absent",
           "_ext_ovl_absent:", "\trts", "\tmov #0,r0"]
    for k, n in enumerate(called):
        out += ["\t.balign 4", f"\t.global {asm_name(n)}", f"{asm_name(n)}:", "\tmov.l 1f,r0", "\tmov.l @r0,r0",
                "\tjmp @r0", "\tnop", "\t.balign 4", f"1:\t.long _ext_ovl_ptrs+{4 * k}"]
    out += ["\t.section .data.ovl,\"aw\",@progbits", "\t.balign 4", "\t.global _ext_ovl_count",
            f"_ext_ovl_count:\t.long {len(called)}", "\t.global _ext_ovl_ptrs", "_ext_ovl_ptrs:"]
    out += ["\t.long _ext_ovl_absent"] * max(len(called), 1)
    return "\n".join(out) + "\n" + ICI_P2, called


def build_modules(work, out, mod_asm, called, syms, nm, base, ext_end, say):
    """Each module linked twice (MOD_A, MOD_B): words that differ by MOD_B - MOD_A are its relocations."""
    (out / "modules").mkdir(exist_ok=True)
    resident = {n: v for n, v in nm.items() if base <= v < ext_end}
    for name, srcs in sorted(mod_asm.items()):
        objs = []
        for f, t, _g, _u in srcs:
            o = work / ("m_" + f[:-2] + ".o")
            run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(o), "-"], input=t)
            objs.append(str(o))
        mine = set().union(*(g for _f, _t, g, _u in srcs))
        need = set().union(*(u for _f, _t, _g, u in srcs)) - mine
        bad = sorted(n for n in need if n not in resident and n not in syms)
        if bad:
            fail(f"module {name} : symboles introuvables (ou d'un autre module) : {bad[:8]}")
        imgs = []
        for at in (MOD_A, MOD_B):
            ld = ["OUTPUT_FORMAT(elf32-shl)", "OUTPUT_ARCH(sh)", "SECTIONS {", f"  . = {at:#x};",
                  "  .mod : { *(.text.*) *(.rodata.*) *(.data.*) . = ALIGN(32); }", "  __mod_load_end = .;",
                  "  .modbss (NOLOAD) : { *(.bss.*) . = ALIGN(32); }", "  __mod_end = .;", "}"]
            ld += [f"{asm_name(n)} = {resident.get(n, syms.get(n)):#x};" for n in sorted(need)]
            (work / f"m_{name}.ld").write_text("\n".join(ld) + "\n")
            elf = work / f"m_{name}_{at:x}.elf"
            run(["sh-elf-ld", "-EL", "-T", str(work / f"m_{name}.ld"), "-o", str(elf), *objs])
            run(["sh-elf-objcopy", "-O", "binary", "-j", ".mod", str(elf), str(elf) + ".bin"])
            mnm = {l.split()[2]: int(l.split()[0], 16) for l in run(["sh-elf-nm", str(elf)]).splitlines()}
            refuse_misaligned(f"module {name}", misaligned_data(mnm, at, at + 0x1000000))
            imgs.append(((pathlib.Path(str(elf) + ".bin")).read_bytes(), mnm))
        (a, na), (b, _nb) = imgs
        if len(a) != len(b) or len(a) != na["__mod_load_end"] - MOD_A:
            fail(f"module {name} : tailles différentes entre les deux liens")
        relocs = [o for o in range(0, len(a) - 3, 4)
                  if struct.unpack_from("<I", a, o)[0] != struct.unpack_from("<I", b, o)[0]]
        for o in relocs:
            if struct.unpack_from("<I", b, o)[0] - struct.unpack_from("<I", a, o)[0] != MOD_B - MOD_A:
                fail(f"module {name} : mot +0x{o:X} relogé de façon inattendue")
        for o in range(0, len(a) - 1, 2):
            if a[o:o + 2] != b[o:o + 2] and not any(r <= o < r + 4 for r in relocs):
                fail(f"module {name} : octets différents hors d'un mot aligné en +0x{o:X}")
        payload = bytearray(a)
        for o in relocs:
            struct.pack_into("<I", payload, o, struct.unpack_from("<I", a, o)[0] - MOD_A)
        bss = na["__mod_end"] - na["__mod_load_end"]
        exports = [(k, na[n] - MOD_A) for k, n in enumerate(called) if n in mine]
        tables = b"".join(struct.pack("<II", k, v) for k, v in exports) + b"".join(struct.pack("<I", o) for o in relocs)
        head = 32 + len(tables)
        head += (-head) % 32
        body = tables.ljust(head - 32, b"\0") + bytes(payload)
        csum = sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF
        hdr = struct.pack("<8I", MOD_MAGIC, 1, head, len(payload), bss, len(exports), len(relocs), csum)
        (out / "modules" / f"{name}.BIN").write_bytes(hdr + body)
        say(f"module {name} : {len(payload)} octets + bss {bss}, {len(exports)} fonctions appelées du code résident, "
            f"{len(relocs)} mots relogés, {len(srcs)} sources ; fichier modules/{name}.BIN ({len(hdr) + len(body)} octets)")


# ---- symbols of the game ---------------------------------------------------------------------
def game_symbols():
    """'_' + C name -> address, from functions.csv and globals.csv (names with one address only)."""
    seen = {}
    for f in ("functions.csv", "globals.csv"):
        for r in csv.DictReader(open(ROOT / "symbols" / f)):
            seen.setdefault("_" + r["name"], set()).add(int(r["address"], 16))
    return {n: next(iter(a)) for n, a in seen.items() if len(a) == 1}, {n for n, a in seen.items() if len(a) > 1}


def at_syms(text):
    return {"_" + m.group(2): int(m.group(1), 16) for m in re.finditer(r"//\s*@sym\s+([0-9A-Fa-f]{8})\s+(\S+)", text)}


def own_headers(src):
    """Text of the headers of the source's own include/ directory (phase 143): their @sym lines
    count as the source's. tests/mwshc/include is not read (C++ names of the proofs)."""
    inc = src.parent / "include"
    if not inc.is_dir():
        return ""
    return "".join(h.read_text() for h in sorted(inc.glob("*.h")))


def dead_writes(starts, detours, writes):
    """Phase 302 : écritures (adresse, taille) qui tombent dans une fonction détournée, donc jamais lues.
    starts : {début: taille} (functions.csv). Les 12 octets du détour lui-même ne comptent pas."""
    out = []
    for d in detours:
        for a, n in writes:
            if a < d + starts.get(d, 0) and d + 12 < a + n:
                out.append((a, d))
    return sorted(set(out))


def load_manifest(path, seen=None):
    """Manifest with its "include" list merged (phase 143). Sources become absolute paths."""
    path = pathlib.Path(path).resolve()
    seen = set() if seen is None else seen
    if path in seen:
        fail(f"{path} : inclusion circulaire")
    seen.add(path)
    man = json.loads(path.read_text())
    out = dict(man)
    out["sources"] = [str((path.parent / s).resolve()) for s in man.get("sources", [])]
    out["proof_functions"] = list(man.get("proof_functions", []))
    out["hooks"] = list(man.get("hooks", []))
    out["exe_data"] = [dict(x, file=str((path.parent / x["file"]).resolve())) for x in man.get("exe_data", [])]
    out["names"] = [man.get("name", path.parent.name)]
    out["modules"] = {k: [str((path.parent / x).resolve()) for x in v] for k, v in man.get("modules", {}).items()}
    for inc in man.get("include", []):
        sub = load_manifest(path.parent / inc, seen)
        for s in sub["sources"]:
            if s not in out["sources"]:
                out["sources"].append(s)
        out["proof_functions"] += [p for p in sub["proof_functions"] if p not in out["proof_functions"]]
        out["hooks"] += [h for h in sub["hooks"] if h not in out["hooks"]]
        out["exe_data"] += [x for x in sub["exe_data"] if x not in out["exe_data"]]
        out["names"] += sub["names"]
        for k, v in sub["modules"].items():
            out["modules"].setdefault(k, []).extend(x for x in v if x not in out["modules"][k])
    return out


# ---- proof functions (make_patch.py) -----------------------------------------------------------
def proof_function(mp, mwc, exe, work, spec, label):
    """Recompile spec['func'] of spec['proof'] after spec['edits']; returns (bytes, relocations
    resolved to addresses or kept as names, base size)."""
    src = ROOT / spec["proof"]
    text = src.read_text()
    new = text
    for e in spec.get("edits", []):
        n = new.count(e["find"])
        if n != 1:
            fail(f"{spec['proof']} : motif à remplacer trouvé {n} fois : {e['find']!r}")
        new = new.replace(e["find"], e["replace"])
    if new == text:
        fail(f"{spec['proof']} : aucune modification")
    d = work / label
    d.mkdir(parents=True, exist_ok=True)
    inc = d / "include"
    if not inc.exists():
        inc.symlink_to(mwc.include_dir(src).resolve())
    (d / "base.cpp").write_text(text)
    (d / "new.cpp").write_text(new)
    orig = hx(spec["orig"])
    name, (bdata, bmask, brel) = mp.compile_func(mwc, d / "base.cpp", spec["func"])
    o = orig - LOAD
    img = exe[o:o + len(bdata)]
    bad = [i for i in range(len(bdata)) if i not in bmask and bdata[i] != img[i]]
    if bad:
        fail(f"{spec['proof']} : {name} différent de l'image en +0x{bad[0]:X} : base non saine")
    syms = {}
    for off, sym, typ, add in brel:
        if typ != 1:
            fail(f"{name} : relocation de type {typ}")
        addr = (struct.unpack_from("<I", exe, o + off)[0] - add) & 0xFFFFFFFF
        if syms.setdefault(sym, addr) != addr:
            fail(f"{name} : {sym} a deux adresses dans l'image")
    _n, (ndata, _m, nrel) = mp.compile_func(mwc, d / "new.cpp", spec["func"])
    relocs = []
    for off, sym, typ, add in nrel:
        if typ != 1:
            fail(f"{name} (modifiée) : relocation de type {typ}")
        # fonction + décalage : table de sauts d'un « switch ». Elle doit viser la copie, sinon le premier saut ramène dans
        # le code d'origine et la modification ne sert à rien, sans aucun signe.
        # Phase 304 : table ajoutée par la modification (absente de la base) : son symbole est la fonction elle-même, que
        # syms ne connaît pas ; l'éditeur de liens la prendrait au jeu.
        own = add != 0 and (syms.get(sym) == orig or sym == _n)
        relocs.append((off, None if own else syms.get(sym), "_" + label if own else sym, add))
    return name, bytes(ndata), relocs, len(bdata)


def proof_to_asm(label, data, relocs):
    out = [f"\t.section .text.proof.{label},\"ax\",@progbits", "\t.balign 4", f"\t.global _{label}", f"_{label}:"]
    rel = {off: (addr, sym, add) for off, addr, sym, add in relocs}
    undef, o = set(), 0
    while o < len(data):
        if o in rel:
            addr, sym, add = rel[o]
            if addr is not None:
                out.append(f"\t.long {(addr + add) & 0xFFFFFFFF:#x}    ! {sym}")
            else:
                out += [f"\t.reloc ., R_SH_DIR32, {asm_name(sym)}", f"\t.long {add & 0xFFFFFFFF:#x}"]
                undef.add(sym)
            o += 4
            continue
        out.append(f"\t.byte {data[o]:#x}")
        o += 1
    return "\n".join(out) + "\n", undef


# ---- the reserve: system_init with a lower heap end ---------------------------------------------
def reserve_patch(mp, mwc, exe, work, base):
    heap_end_phys = base & 0x1FFFFFFF
    spec = dict(proof=SYSTEM_INIT_PROOF, func="system_init", orig=f"{SYSTEM_INIT:08X}",
                edits=[dict(find=HEAP_END_TEXT, replace=f"& 0xe0000000 | 0x{heap_end_phys:08x})")])
    name, data, relocs, bsize = proof_function(mp, mwc, exe, work, spec, "system_init_reserve")
    if len(data) != bsize:
        fail(f"system_init recompilée : {len(data)} octets contre {bsize}")
    code = bytearray(data)
    for off, addr, sym, add in relocs:
        if addr is None:
            fail(f"system_init : symbole {sym} absent de l'image")
        struct.pack_into("<I", code, off, (addr + add) & 0xFFFFFFFF)
    o = SYSTEM_INIT - LOAD
    diff = [i for i in range(len(code)) if code[i] != exe[o + i]]
    words = sorted({i & ~3 for i in diff})
    if len(words) != 1:
        fail(f"system_init recompilée : {len(words)} mots changés (1 attendu)")
    w = words[0]
    old, new = struct.unpack_from("<I", exe, o + w)[0], struct.unpack_from("<I", code, w)[0]
    if old != 0x0D000000 or new != heap_end_phys:
        fail(f"system_init : mot {SYSTEM_INIT + w:08X} {old:08X} -> {new:08X} inattendu")
    return SYSTEM_INIT, bytes(code), SYSTEM_INIT + w, old, new


# ---- stub ----------------------------------------------------------------------------------------
def build_stub(work, at, hdr, entry_word=ENTRY_WORD, init=INIT, p2=0xA0000000, ccr=0xFF00001C):
    d = work / "stub"
    d.mkdir(parents=True, exist_ok=True)
    defs = dict(HDR=hdr, MAGIC=MAGIC, ENTRYW=entry_word, INIT=init, P2=p2, CCR=ccr)
    args = [a for k, v in defs.items() for a in ("--defsym", f"{k}={v:#x}")]
    run(["sh-elf-as", "--isa=sh4", "-little", *args, "-o", str(d / "stub.o"), str(HERE / "ext_stub.s")])
    run(["sh-elf-ld", "-EL", "-Ttext", f"{at:#x}", "-e", "_ext_stub", "-o", str(d / "stub.elf"), str(d / "stub.o")])
    run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(d / "stub.elf"), str(d / "stub.bin")])
    return (d / "stub.bin").read_bytes(), d / "stub.elf"


def disasm(data, vma):
    tmp = pathlib.Path(os.environ.get("EXT_TMP", "/dev/shm")) / f"ext_dis_{os.getpid()}.bin"
    tmp.write_bytes(data)
    try:
        r = run(["sh-elf-objdump", "-D", "-b", "binary", "-m", "sh4", "-EL", f"--adjust-vma={vma:#x}", str(tmp)])
    finally:
        tmp.unlink()
    return [l for l in r.splitlines() if re.match(r"\s*[0-9a-f]{8}:", l)]


def xor(buf):
    import array
    a = array.array("I", bytes(buf))
    if sys.byteorder != "little":
        a.byteswap()
    return array.array("I", (w ^ KEY for w in a)).tobytes()


def sha1(b):
    return hashlib.sha1(b).hexdigest()


# ---- stub self-test under qemu-sh4 (user mode: the CPU only, no Dreamcast) ----------------------
HARNESS = """\t.text
\t.global _start
_start:\tmov.l\tL_stub,r0
\tjmp\t@r0
\tnop
\t.balign 4
L_stub:\t.long\t0x10001000
\t.global _done
_done:\tmov\t#4,r3
\tmov\t#1,r4
\tmov.l\tL_a,r5
\tmov.l\tL_n,r6
\ttrapa\t#0x13
\tmov\t#1,r3
\tmov\t#0,r4
\ttrapa\t#0x11
\t.balign 4
L_a:\t.long\t0x10200000
L_n:\t.long\t@DUMP@
"""


def stub_selftest(work, package, payload_len):
    """Runs tools/dc/ext_stub.s under qemu-sh4 on the package moved to low addresses (load address
    0x10400000, hooks to 0x10300000 + 4k), for a valid package, a bad sum and a bad magic.
    Returns a list of (case, ok, detail) or None if qemu-sh4 is missing."""
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    d = work / "qemu"
    d.mkdir(parents=True, exist_ok=True)
    _m, _v, _l, size, bss, _c, n, _z = struct.unpack_from("<8I", package, 0)
    dst_n = size + bss + 0x100
    hk_n = (n + 0x100) & ~0xFF                           # mots de branchement, plus au moins un témoin (phase 234 : plus de 256)
    dst_dump = max(0x800, (dst_n + 0x7FF) & ~0x7FF)     # phase 143 : charges de plus de 0x700 octets
    (d / "h.s").write_text(HARNESS.replace("@DUMP@", f"{0x200000 + dst_dump:#x}"))
    run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "h.o"), str(d / "h.s")])
    done = int(next(l.split()[0] for l in run(["sh-elf-nm", str(d / "h.o")]).splitlines() if l.endswith(" _done")), 16)
    defs = dict(HDR=0x10100000, MAGIC=MAGIC, ENTRYW=0x10200000, INIT=0x10000000 + done, P2=0, CCR=0x10200010)
    args = [x for k, v in defs.items() for x in ("--defsym", f"{k}={v:#x}")]
    run(["sh-elf-as", "--isa=sh4", "-little", *args, "-o", str(d / "stub.o"), str(HERE / "ext_stub.s")])
    hooks = [struct.unpack_from("<II", package, 32 + 8 * i) for i in range(n)]
    results = []
    for case in ("valide", "somme fausse", "magie fausse"):
        pk = bytearray(package)
        struct.pack_into("<I", pk, 8, 0x10400000)
        for i, (_a, v) in enumerate(hooks):
            struct.pack_into("<II", pk, 32 + 8 * i, 0x10300000 + 4 * i, v)
        body = pk[32:32 + 8 * n + size]
        cs = sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF
        struct.pack_into("<I", pk, 20, cs ^ (case == "somme fausse"))
        if case == "magie fausse":
            struct.pack_into("<I", pk, 0, 0)
        (d / "pk.bin").write_bytes(pk)
        (d / "pk.s").write_text(
            f'\t.section .pk,"aw"\n\t.incbin "{d / "pk.bin"}"\n'
            '\t.section .ew,"aw"\n\t.long 0xdeadbeef\n\t.zero 12\n\t.long 0x12340000\n\t.zero 12\n'
            f'\t.section .hk,"aw"\n\t.fill {hk_n},4,0x11111111\n\t.section .dst,"aw"\n\t.fill {dst_dump // 4},4,0x22222222\n')
        run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "pk.o"), str(d / "pk.s")])
        (d / "t.ld").write_text("ENTRY(_start)\nSECTIONS {\n .text 0x10000000 : { *h.o(.text) }\n"
                                " .stub 0x10001000 : { *stub.o(.text) }\n .pk 0x10100000 : { *(.pk) }\n"
                                " .ew 0x10200000 : { *(.ew) }\n .hk 0x10300000 : { *(.hk) }\n"
                                " .dst 0x10400000 : { *(.dst) }\n}\n")
        run(["sh-elf-ld", "-EL", "-T", str(d / "t.ld"), "-o", str(d / "t.elf"), str(d / "h.o"), str(d / "stub.o"), str(d / "pk.o")])
        run(["sh-elf-objcopy", "-O", "binary", str(d / "t.elf"), str(d / "t.bin")])
        b = (d / "t.bin").read_bytes()
        eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, 0x10000000, 52, 0, 0, 52, 32, 1, 40, 0, 0)
        ph = struct.pack("<8I", 1, 0x1000, 0x10000000, 0x10000000, len(b), len(b), 7, 0x1000)
        (d / "t.exe").write_bytes((eh + ph).ljust(0x1000, b"\0") + b)
        (d / "t.exe").chmod(0o755)
        r = subprocess.run([qemu, str(d / "t.exe")], capture_output=True, timeout=30)
        o = r.stdout
        if r.returncode or len(o) != 0x200000 + dst_dump:
            results.append((case, False, f"qemu : code {r.returncode}, {len(o)} octets"))
            continue
        ew, hk, dst = o[:32], o[0x100000:0x100000 + 4 * hk_n], o[0x200000:0x200000 + dst_n]
        entry, ccr = struct.unpack_from("<I", ew, 0)[0], struct.unpack_from("<I", ew, 16)[0]
        if case == "valide":
            ok = (entry == defs["INIT"] and ccr == 0x12340800
                  and [struct.unpack_from("<I", hk, 4 * i)[0] for i in range(n)] == [v for _a, v in hooks]
                  and hk[4 * n:] == b"\x11" * (4 * (hk_n - n))
                  and dst[:size] == bytes(pk[32 + 8 * n:32 + 8 * n + size])
                  and dst[size:size + bss] == bytes(bss) and dst[size + bss:] == b"\x22" * 0x100)
            detail = "copie, bss à zéro, branchements, mot d'entrée rendu, CCR.ICI posé"
        else:
            ok = entry == 0xDEADBEEF and ccr == 0x12340000 and hk == b"\x11" * (4 * hk_n) and dst == b"\x22" * dst_n
            detail = "rien d'écrit, saut à _INIT"
        results.append((case, ok, detail))
    return results


# ---- main ----------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("--out", required=True)
    ap.add_argument("--exe", default=str(ROOT / "build" / "relink" / "dp_address.relink.bin"))
    ap.add_argument("--cdi")
    ap.add_argument("--cdi-out")
    ap.add_argument("--gdi", metavar="DIR", help="phase 149: GD-ROM image DIR/disc.gdi from --cdi (tools/dc/gdi_build.py)")
    a = ap.parse_args()
    if a.gdi and not a.cdi:
        ap.error("--gdi demande --cdi (image source)")
    man_path = pathlib.Path(a.manifest).resolve()
    man = load_manifest(man_path)
    out = pathlib.Path(a.out).resolve()
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("EXT_TMP", str(work))
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    exe = pathlib.Path(a.exe).read_bytes()
    if sha1(exe) != RELINK_SHA1:
        fail(f"{a.exe} : sha1 {sha1(exe)} (attendu le relink A {RELINK_SHA1} : lancer tools/relink.sh)")
    say(f"base : {a.exe} (relink A, sha1 {RELINK_SHA1[:8]}…), {len(exe)} octets")
    if len(man["names"]) > 1:
        say("manifestes : " + ", ".join(man["names"]))
    base = hx(man["base"])
    limit = hx(man.get("limit", "8CFFFC00"))
    stub_at = hx(man.get("stub_at", "8C296D00"))
    if base % 32 or not 0x8C5DDC20 < base < limit <= RAM_END:
        fail(f"base {base:08X} / limite {limit:08X} invalides")
    mp = load_module("make_patch")
    mwc = mp.load_mwc()
    patches = []                                   # (address, bytes, what)

    # 1. reserve
    at, code, word_at, old, new = reserve_patch(mp, mwc, exe, work, base)
    patches.append((at, code, "system_init recompilée (réserve)"))
    say(f"réserve : 8C03071C system_init recompilée ({SYSTEM_INIT_PROOF}), mot {word_at:08X} "
        f"{old:08X} -> {new:08X} : tas malloc9 = _BSG_END..{base:08X}, réserve {base:08X}..{RAM_END:08X}")

    # 2. extension objects
    asm, ext_undef, ext_glob = [], set(), set()
    in_module = {x: k for k, v in man.get("modules", {}).items() for x in v}       # phase 192 : source -> module
    mod_asm = {k: [] for k in man.get("modules", {})}
    for x in in_module:
        if x not in man["sources"]:
            fail(f"module {in_module[x]} : {x} n'est pas une source du manifeste")
    gsyms, ambiguous = game_symbols()
    at_map = {}
    for i, s in enumerate(man.get("sources", [])):
        src = pathlib.Path(s)
        s = os.path.relpath(src, ROOT)
        text = src.read_text()
        if mwc.compiler_of(text).startswith("shc-"):
            fail(f"{s} : source SHC non prise en charge (mwshc seulement)")
        for n, v in at_syms(text + own_headers(src)).items():
            if at_map.setdefault(n, v) != v:
                fail(f"@sym {n} : deux adresses ({at_map[n]:08X}, {v:08X})")
        tmp = work / f"src{i}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        mwc.compile_source(src, [], str(tmp))
        t, glob, undef = object_to_asm((tmp / "out.o").read_bytes(), f"e{i}")
        if str(src) in in_module:
            mod_asm[in_module[str(src)]].append((f"src{i}.s", t, set(glob), undef))
            say(f"source : {s} -> {len(glob)} symboles globaux, {len(undef)} externes ; module {in_module[str(src)]}")
            continue
        asm.append((f"src{i}.s", t))
        ext_glob |= set(glob)
        ext_undef |= undef
        say(f"source : {s} -> {len(glob)} symboles globaux, {len(undef)} externes")
    for k, spec in enumerate(man.get("proof_functions", [])):
        label = spec["label"]
        name, data, relocs, bsize = proof_function(mp, mwc, exe, work, spec, label)
        t, undef = proof_to_asm(label, data, relocs)
        asm.append((f"proof{k}.s", t))
        ext_glob.add("_" + label)
        ext_undef |= undef
        say(f"fonction de preuve : {name} de {spec['proof']} ({bsize} -> {len(data)} octets), "
            f"{len(relocs)} relocations lues dans l'image, étiquette _{label}")
    mod_glob = {n: k for k, v in mod_asm.items() for _f, _t, g, _u in v for n in g}
    if mod_asm:
        t, called = module_thunks(work, mod_asm, ext_undef - ext_glob, mod_glob)
        asm.append(("modules.s", t))
        ext_glob |= set(called) | {"_ext_ovl_ptrs", "_ext_ovl_absent", "_ext_ovl_count", "_ext_ici_p2"}
    defs = {}
    for n in sorted(ext_undef - ext_glob):
        if n in at_map:
            defs[n] = at_map[n]
        elif n in gsyms:
            defs[n] = gsyms[n]
        else:
            fail(f"symbole {n} inconnu : ajouter '// @sym ADRESSE {n[1:]}' dans la source"
                 + (" (plusieurs adresses dans symbols/)" if n in ambiguous else ""))
    objs = []
    for fn, t in asm:
        (work / fn).write_text(t)
        o = work / (fn[:-2] + ".o")
        run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(o), str(work / fn)])
        objs.append(str(o))
    ld = ["OUTPUT_FORMAT(elf32-shl)", "OUTPUT_ARCH(sh)", "SECTIONS {", f"  . = {base:#x};",
          "  .ext : { *(.text.*) *(.rodata.*) *(.data.*) . = ALIGN(32); }",
          "  __ext_load_end = .;",
          "  .extbss (NOLOAD) : { *(.bss.*) . = ALIGN(32); }",
          "  __ext_end = .;", "}"]
    ld += [f"{asm_name(n)} = {v:#x};" for n, v in sorted(defs.items())]
    (work / "ext.ld").write_text("\n".join(ld) + "\n")
    run(["sh-elf-ld", "-EL", "-T", str(work / "ext.ld"), "-o", str(work / "ext.elf"), *objs])
    run(["sh-elf-objcopy", "-O", "binary", "-j", ".ext", str(work / "ext.elf"), str(out / "ext.bin")])
    nm = {}
    for line in run(["sh-elf-nm", str(work / "ext.elf")]).splitlines():
        v, _t, n = line.split(None, 2)
        nm[n] = int(v, 16)
    payload = (out / "ext.bin").read_bytes()
    load_end, ext_end = nm["__ext_load_end"], nm["__ext_end"]
    if load_end - base != len(payload):
        fail(f"taille de ext.bin {len(payload)} != {load_end - base}")
    if ext_end > limit:
        fail(f"extension {base:08X}..{ext_end:08X} : dépasse la limite {limit:08X}")
    refuse_misaligned("extension", misaligned_data(nm, base, ext_end))
    (out / "ext.map").write_text("".join(f"{v:08X} {n}\n" for n, v in sorted(nm.items(), key=lambda kv: kv[1])
                                         if base <= v <= ext_end) +
                                 "".join(f"{v:08X} {n} (jeu)\n" for n, v in sorted(defs.items())))
    say(f"lien : sh-elf-ld, extension {base:08X}..{load_end:08X} (chargée, {len(payload)} octets) + "
        f"bss ..{ext_end:08X} ; {len(defs)} symboles du jeu ; carte ext.map")
    if mod_asm:
        build_modules(work, out, mod_asm, called, {**gsyms, **at_map, **defs}, nm, base, ext_end, say)

    # 3. hooks
    starts = {int(r["address"], 16): int(r["size"]) for r in csv.DictReader(open(ROOT / "symbols" / "functions.csv"))}
    hooks, hook_desc = [], []

    def target(name, bss=False):
        for n in (name, "_" + name):
            if n in nm and base <= nm[n] < (ext_end if bss else load_end):
                return nm[n]
        fail(f"branchement : cible {name} absente de l'extension")

    for h in man.get("hooks", []):
        if h["kind"] == "word" and "value" in h:
            if "target" in h:
                fail(f"mot {h['at']} : 'target' et 'value' à la fois")
            addr, t = hx(h["at"]), hx(h["value"])
        else:
            # phase 148: "offset" (word into a moved table), a word may point into the bss
            addr, t = hx(h["at"]), target(h["target"], h["kind"] == "word") + hx(h.get("offset", "0"))
        if addr % 4 or not LOAD <= addr < LOAD + len(exe):
            fail(f"branchement {addr:08X} : adresse non alignée ou hors de l'exécutable")
        if h["kind"] == "detour":
            if addr not in starts or starts[addr] < 12:
                fail(f"détour {addr:08X} : pas un début de fonction de 12 octets ou plus (functions.csv)")
            words = [(addr, DETOUR0), (addr + 4, DETOUR1), (addr + 8, t)]
            hook_desc.append(f"détour {addr:08X} -> {t:08X} {h['target']}")
        elif h["kind"] == "word":
            cur = struct.unpack_from("<I", exe, addr - LOAD)[0]
            if "expect" in h and cur != hx(h["expect"]):
                fail(f"mot {addr:08X} : {cur:08X}, attendu {h['expect']}")
            words = [(addr, t)]
            hook_desc.append(f"mot {addr:08X} : {cur:08X} -> {t:08X} {h.get('target', '(valeur)')}"
                             + (f" ; {h['comment']}" if "comment" in h else ""))
        else:
            fail(f"branchement de type {h['kind']} inconnu")
        hooks += words
    hk = sorted(a for a, _ in hooks)
    if len(set(hk)) != len(hk) or any(word_at <= x < word_at + 4 for x in hk):
        fail("branchements qui se chevauchent")
    for d in hook_desc:
        say(f"branchement : {d}")
    for x in man.get("exe_data", []):                # phase 243 : données écrites dans l'exécutable du disque
        addr, b = hx(x["at"]), pathlib.Path(x["file"]).read_bytes()
        if not LOAD <= addr <= addr + len(b) <= LOAD + len(exe):
            fail(f"données {addr:08X} : hors de l'exécutable")
        old = exe[addr - LOAD:addr - LOAD + len(b)]
        if hashlib.sha1(old).hexdigest() != x["orig_sha1"]:
            fail(f"données {addr:08X} : octets en place inattendus (sha1 {hashlib.sha1(old).hexdigest()})")
        if any(addr <= h < addr + len(b) for h in hk) or any(addr < a + len(c) and a < addr + len(b) for a, c, _w in patches):
            fail(f"données {addr:08X}..{addr + len(b):08X} : chevauchent un branchement")
        patches.append((addr, b, x.get("what", "données")))
        say(f"données : {addr:08X}..{addr + len(b):08X} ({len(b)} octets, {sum(p != q for p, q in zip(old, b))} changés) "
            f"{x.get('what', '')}")
    dead = dead_writes(starts, [hx(h["at"]) for h in man.get("hooks", []) if h["kind"] == "detour"],
                       [(hx(h["at"]), 4) for h in man.get("hooks", []) if h["kind"] == "word"]
                       + [(hx(x["at"]), pathlib.Path(x["file"]).stat().st_size) for x in man.get("exe_data", [])])
    if dead:
        fail("écriture dans une fonction détournée, jamais lue (retoucher la copie recompilée) : "
             + ", ".join(f"{a:08X} dans {d:08X}" for a, d in dead))

    # 4. package
    pad = (-len(payload)) % 32
    payload += bytes(pad)
    bss = ext_end - load_end
    body = b"".join(struct.pack("<II", x, v) for x, v in hooks) + payload
    csum = sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF
    header = struct.pack("<8I", MAGIC, 1, base, len(payload), bss, csum, len(hooks), 0)
    package = header + body
    (out / "package.bin").write_bytes(package)
    say(f"paquet : {len(package)} octets (en-tête 32, {len(hooks)} mots de branchement, charge {len(payload)}, "
        f"bss {bss}, somme {csum:08X}), dans DP_ADDRESS.JPN en +0x{EXT_OFF:X}, tampon {BUFFER + EXT_OFF:08X}")

    # 5. stub and entry word
    stub, stub_elf = build_stub(work, stub_at, BUFFER + EXT_OFF)
    zone = exe[stub_at - LOAD: stub_at - LOAD + len(stub)]
    if any(zone):
        fail(f"zone {stub_at:08X}..{stub_at + len(stub):08X} non nulle")
    if struct.unpack_from("<I", exe, ENTRY_WORD - LOAD)[0] != INIT:
        fail(f"mot d'entrée {ENTRY_WORD:08X} inattendu")
    patches.append((stub_at, stub, "talon de chargement"))
    patches.append((ENTRY_WORD, struct.pack("<I", stub_at), "mot d'entrée lu par KATSUO.SEA"))
    say(f"talon : {stub_at:08X}..{stub_at + len(stub):08X} ({len(stub)} octets, zone libre) ; "
        f"mot {ENTRY_WORD:08X} : {INIT:08X} -> {stub_at:08X}")

    new_exe = bytearray(exe)
    lines = []
    for addr, b, what in patches:
        new_exe[addr - LOAD: addr - LOAD + len(b)] = b
        lines.append(f"# {what}\n{addr:08X} {b.hex()}\n")
    (out / "main.patch").write_text("# tools/dc/extension.py : changements de l'exécutable principal\n" + "".join(lines))
    (out / "exe.bin").write_bytes(new_exe)
    jpn = xor(new_exe) + bytes(EXT_OFF - len(new_exe)) + package
    (out / "DP_ADDRESS.JPN").write_bytes(jpn)
    say(f"DP_ADDRESS.JPN : {len(jpn)} octets ({(len(jpn) + 2047) // 2048} secteurs ; d'origine 4231264, 2067)")

    # 6. checks without emulator
    say("")
    say("contrôles :")
    check(say, exe, new_exe, jpn, patches, base, limit, ext_end, stub_at, stub, hooks, word_at)
    st = stub_selftest(work, package, len(payload))
    if st is None:
        say("- talon sous qemu-sh4 : non fait (qemu-sh4 absent)")
    else:
        for case, ok, detail in st:
            say(f"- talon sous qemu-sh4 (processeur seul, adresses basses), paquet {case} : {'OK' if ok else 'ÉCHEC'} ({detail})")
        if not all(ok for _c, ok, _d in st):
            fail("essai du talon en échec")
    if a.cdi and (a.cdi_out or not a.gdi):
        ci = load_module("cdi_iso")
        iso = ci.CdiIso(os.path.expanduser(a.cdi))
        summary, written, moved = ci.write(iso, a.cdi_out, {"DP_ADDRESS.JPN": jpn})
        for s in summary:
            say(f"CDI : {s}")
        ok = ci.verify(a.cdi_out, dict({"DP_ADDRESS.JPN": jpn}, **moved), written)
        back = ci.CdiIso(a.cdi_out).read_file("DP_ADDRESS.JPN")
        say(f"CDI relu : DP_ADDRESS.JPN {'identique' if back == jpn else 'DIFFÉRENT'}, 1ST_READ.BIN "
            f"{'identique' if ok else 'ÉCHEC'} ; sha1 {ci.sha1(a.cdi_out)}")
        check(say, exe, new_exe, back, patches, base, limit, ext_end, stub_at, stub, hooks, word_at, quiet=True)
        if back != jpn or not ok:
            fail("relecture du CDI en échec")
    if a.gdi:
        gb = load_module("gdi_build")
        res = gb.build(os.path.expanduser(a.cdi), a.gdi, {"DP_ADDRESS.JPN": jpn}, say=say)
        ok = gb.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
        back = gb.GdiIso(res["gdi"]).read_file("DP_ADDRESS.JPN")
        want = gb.gd_fix_file("/DP_ADDRESS.JPN", jpn)[0]
        gd_word = struct.pack("<I", gb.PVD_GD)
        gd_exe = bytearray(new_exe)
        gd_exe[gb.GD_PVD_ADDR - LOAD:gb.GD_PVD_ADDR - LOAD + 4] = gd_word
        say(f"GDI relu : DP_ADDRESS.JPN {'identique' if back == want else 'DIFFÉRENT'} (paquet compris ; mot GD-ROM "
            f"{gb.GD_PVD_ADDR:08X} = {gb.PVD_GD:08X}) ; {res['gdi']}")
        check(say, exe, gd_exe, back, patches + [(gb.GD_PVD_ADDR, gd_word, "gdg_fs_pvd GD-ROM")], base, limit, ext_end,
              stub_at, stub, hooks, word_at, quiet=True)
        if back != want or not ok:
            fail("relecture du GDI en échec")
    (out / "report.txt").write_text("\n".join(rep) + "\n")
    return 0


def check(say, exe, new_exe, jpn, patches, base, limit, ext_end, stub_at, stub, hooks, word_at, quiet=False):
    """Replays the loader on the file (decode as IWASHI.SEA, package as the stub) and checks."""
    p = say if not quiet else (lambda s="": None)
    dec = xor(jpn[:DECODED])
    ok = dec[:len(new_exe)] == bytes(new_exe)
    p(f"- décodage du chargeur (0x{DECODED:X} octets XOR) : exécutable {'identique' if ok else 'DIFFÉRENT'} au patché ; "
      f"8C419060..8C419070 = {dec[len(new_exe):].hex()} (comme le disque d'origine, .bss effacé par _INITSCT)")
    # differences with relink A: only the expected ranges
    allowed = [(a, a + len(b)) for a, b, _w in patches]
    diff = [LOAD + i for i in range(len(exe)) if exe[i] != new_exe[i]]
    stray = [x for x in diff if not any(lo <= x < hi for lo, hi in allowed)]
    p(f"- exécutable = relink A + {len(diff)} octets changés, tous dans : "
      + ", ".join(f"{lo:08X}..{hi:08X}" for lo, hi in allowed) + (f" ; HORS : {stray[:4]}" if stray else ""))
    if not ok or stray:
        fail("contrôle de l'exécutable en échec")
    # package as the stub reads it
    pk = jpn[EXT_OFF:]
    magic, ver, load, size, bss, csum, n, _z = struct.unpack_from("<8I", pk, 0)
    body = pk[32:32 + 8 * n + size]
    good = magic == MAGIC and ver == 1 and (sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF) == csum
    p(f"- paquet relu : {'valide' if good else 'INVALIDE'} ; charge {load:08X}..{load + size:08X}, bss ..{load + size + bss:08X}")
    if not good:
        fail("paquet invalide")
    if not (base == load and load + size + bss == ext_end <= limit):
        fail("étendue de l'extension incohérente")
    heap_end = 0x80000000 | struct.unpack_from("<I", new_exe, word_at - LOAD)[0]
    p(f"- mémoire : tas malloc9 de system_init recompilée = _BSG_END..{heap_end:08X} ; extension {load:08X}..{ext_end:08X} "
      f"{'hors du tas' if heap_end <= load else 'DANS LE TAS'} ; sous {limit:08X} (8CFFFC00 host_file_regs) ; "
      f"tampon du chargeur {BUFFER:08X}..{BUFFER + len(jpn):08X}")
    if heap_end > load:
        fail("extension dans le tas")
    if quiet:
        return
    # RAM after the stub, for the hooks
    ram = bytearray(new_exe)
    for x, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", ram, x - LOAD, v)
    p("- talon (désassemblage) :")
    for l in disasm(stub, stub_at)[:12]:
        p("    " + l.strip())
    p("    …")
    p(f"- mot d'entrée {ENTRY_WORD:08X} = {struct.unpack_from('<I', new_exe, ENTRY_WORD - LOAD)[0]:08X} (talon)")
    seen = set()
    for x, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        if v == DETOUR0:
            p(f"- détour en {x:08X} après le talon :")
            for l in disasm(bytes(ram[x - LOAD:x - LOAD + 12]), x):
                p("    " + l.strip())
            seen |= {x, x + 4, x + 8}
        elif x not in seen:
            p(f"- mot {x:08X} après le talon : {struct.unpack_from('<I', exe, x - LOAD)[0]:08X} -> {v:08X}")


if __name__ == "__main__":
    sys.exit(main())
