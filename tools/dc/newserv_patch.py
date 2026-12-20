#!/usr/bin/env python3
"""Client patch for newserv (Dreamcast, SH-4) from a code block and one table word (phase 156, docs/dc/258).

newserv sends a client function with command B2; the game (8C02FCF4 cmd_B2_handler) relocates the words
marked by "reloc" labels, writes the data cache back (syCacheOCBP) on the buffer and calls the entry word.
Facts used from newserv (no line of it is copied here): the file is a ".s" in system/client-functions/,
with ".meta" lines (visibility, name, description), a ".versions" line, an "entry_ptr" label on a word
pointing to the entry, "reloc" labels on words to relocate, ".data" (32-bit word, little-endian on SH-4)
and ".binary" (hex bytes in order) directives.

Our file uses only those: entry_ptr/reloc0 on a ".data start" word, then the whole code as ".binary" lines.
The code is OUR loader (LOADER below, assembled by sh-elf-as, position independent), followed by its data
block and the payload. The loader, called by the game:
  1. checks a guard word (value expected in the unmodified game), else returns 2;
  2. checks the hook word: original value or already ours, else returns 3 (another patch or an extension
     owns it: nothing is written);
  3. checks the destination zone: every word zero or already equal to the payload, else returns 4;
  4. copies the payload (words), writes back the data cache lines of the zone (ocbwb, 32 bytes each; the
     zone was never executed, so the instruction cache holds nothing of it), then writes the hook word last;
     returns 1.
Applied twice (newserv sends its patches at each connection), the second run writes the same bytes: same
result, returns 1.

Usage (normally through a project tool, e.g. tools/dc/progress156.py):
  python3 -I tools/dc/newserv_patch.py --read FILE.s        (decodes a file written by this module)
  python3 -I tools/dc/newserv_patch.py --selftest WORK_DIR  (loader under qemu-sh4: 6 cases)
"""
import argparse
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile

DATA_WORDS = 8          # guard addr, guard value, hook addr, hook old, hook new, dest, length, reserved

LOADER = """\t.text
\t.global _start
! offset 4 of the B2 code (word 0: entry_ptr -> here). Position independent.
_start:
\tmova\tL_data,r0
\tmov\tr0,r7
\tmov.l\t@r7+,r1        ! guard address
\tmov.l\t@r7+,r3        ! guard value
\tmov.l\t@r1,r2
\tcmp/eq\tr2,r3
\tbf\tL_ret2
\tmov.l\t@r7+,r1        ! hook address
\tmov.l\t@r7+,r3        ! hook: original value
\tmov.l\t@r7+,r5        ! hook: our value
\tmov.l\t@r1,r2
\tcmp/eq\tr2,r3
\tbt\tL_hook_ok
\tcmp/eq\tr2,r5
\tbf\tL_ret3
L_hook_ok:
\tmov.l\t@r7+,r4        ! destination (32-byte aligned)
\tmov.l\t@r7+,r6        ! length in bytes (multiple of 4)
\tadd\t#4,r7          ! reserved word; r7 = payload
\tmov\t#0,r0
L_chk:
\tcmp/hs\tr6,r0
\tbt\tL_copy
\tmov.l\t@(r0,r4),r2
\ttst\tr2,r2
\tbt\tL_chk_next
\tmov.l\t@(r0,r7),r3
\tcmp/eq\tr2,r3
\tbf\tL_ret4
L_chk_next:
\tbra\tL_chk
\tadd\t#4,r0
L_copy:
\tmov\t#0,r0
L_cp:
\tcmp/hs\tr6,r0
\tbt\tL_flush
\tmov.l\t@(r0,r7),r2
\tmov.l\tr2,@(r0,r4)
\tbra\tL_cp
\tadd\t#4,r0
L_flush:
\tadd\tr4,r6
L_fl:
\tocbwb\t@r4
\tadd\t#32,r4
\tcmp/hs\tr6,r4
\tbf\tL_fl
\tmov.l\tr5,@r1         ! hook word last
\trts
\tmov\t#1,r0
L_ret2:
\trts
\tmov\t#2,r0
L_ret3:
\trts
\tmov\t#3,r0
L_ret4:
\trts
\tmov\t#4,r0
\t.balign 4
L_data:
"""

RESULTS = {1: "appliqué (ou déjà appliqué)", 2: "jeu non reconnu (mot de garde)",
           3: "mot de branchement pris par autre chose (extension, autre patch)", 4: "zone de destination occupée"}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{' '.join(map(str, cmd))[:200]} :\n{r.stdout}{r.stderr}")
    return r.stdout


def loader_code(work, source=LOADER):
    """Bytes of the loader, assembled at offset 4 of the B2 code (its data block follows)."""
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    (work / "loader.s").write_text(source)
    run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "loader.o"), str(work / "loader.s")])
    run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(work / "loader.o"), str(work / "loader.bin")])
    code = (work / "loader.bin").read_bytes()
    if (4 + len(code)) % 4:
        raise SystemExit("chargeur : taille non alignée")
    return code


def make_blob(work, guard, hook, dest, payload):
    """B2 code: word 0 = 4 (entry offset, relocated by the game), loader, data block, payload.
    guard = (addr, value); hook = (addr, old, new)."""
    if dest % 32 or len(payload) % 4:
        raise SystemExit("destination non alignée sur 32 ou charge non multiple de 4")
    data = struct.pack(f"<{DATA_WORDS}I", guard[0], guard[1], hook[0], hook[1], hook[2], dest, len(payload), 0)
    return struct.pack("<I", 4) + loader_code(work) + data + payload


def parse_blob(blob, work):
    """Inverse of make_blob (the loader must be ours, byte for byte)."""
    code = loader_code(work)
    if struct.unpack_from("<I", blob, 0)[0] != 4 or blob[4:4 + len(code)] != code:
        raise SystemExit("code B2 : chargeur différent du nôtre")
    o = 4 + len(code)
    w = struct.unpack_from(f"<{DATA_WORDS}I", blob, o)
    payload = blob[o + 4 * DATA_WORDS:]
    if len(payload) != w[6]:
        raise SystemExit(f"code B2 : charge {len(payload)} octets, longueur annoncée {w[6]}")
    return dict(guard=(w[0], w[1]), hook=(w[2], w[3], w[4]), dest=w[5], payload=payload, loader=code,
                data_off=o)


# ---- several hooks (phase 168, docs/dc/279) ------------------------------------------------------------
# Same checks and same results as LOADER, for a list of hook words: every hook is checked before anything is
# written. Data block: guard address, guard value, destination, length, number of hooks, then address / original
# value / our value for each hook, then the payload.
LOADER_MULTI = """\t.text
\t.global _start
_start:
\tmova\tL_data,r0
\tmov\tr0,r7
\tmov.l\t@r7+,r1        ! guard address
\tmov.l\t@r7+,r3        ! guard value
\tmov.l\t@r1,r2
\tcmp/eq\tr2,r3
\tbf\tL_ret2
\tmov.l\tr8,@-r15
\tmov.l\tr9,@-r15
\tmov.l\t@r7+,r4        ! destination (32-byte aligned)
\tmov.l\t@r7+,r6        ! length in bytes (multiple of 4)
\tmov.l\t@r7+,r8        ! number of hooks
\tmov\tr7,r9            ! first hook
\tmov\tr8,r5
L_hook:
\tmov.l\t@r7+,r1
\tmov.l\t@r1,r2
\tmov.l\t@r7+,r3
\tcmp/eq\tr2,r3
\tbt/s\tL_hook_ok
\tmov.l\t@r7+,r3
\tcmp/eq\tr2,r3
\tbf\tL_ret3
L_hook_ok:
\tdt\tr5
\tbf\tL_hook
\tmov\t#0,r0             ! r7 = payload
L_chk:
\tcmp/hs\tr6,r0
\tbt\tL_copy
\tmov.l\t@(r0,r4),r2
\ttst\tr2,r2
\tbt\tL_chk_next
\tmov.l\t@(r0,r7),r3
\tcmp/eq\tr2,r3
\tbf\tL_ret4
L_chk_next:
\tbra\tL_chk
\tadd\t#4,r0
L_copy:
\tmov\t#0,r0
L_cp:
\tcmp/hs\tr6,r0
\tbt\tL_flush
\tmov.l\t@(r0,r7),r2
\tmov.l\tr2,@(r0,r4)
\tbra\tL_cp
\tadd\t#4,r0
L_flush:
\tadd\tr4,r6
L_fl:
\tocbwb\t@r4
\tadd\t#32,r4
\tcmp/hs\tr6,r4
\tbf\tL_fl
L_set:
\tmov.l\t@r9+,r1        ! hook words last
\tadd\t#4,r9
\tmov.l\t@r9+,r2
\tdt\tr8
\tbf/s\tL_set
\tmov.l\tr2,@r1
\tbra\tL_end
\tmov\t#1,r0
L_ret3:
\tbra\tL_end
\tmov\t#3,r0
L_ret4:
\tmov\t#4,r0
L_end:
\tmov.l\t@r15+,r9
\trts
\tmov.l\t@r15+,r8
L_ret2:
\trts
\tmov\t#2,r0
\t.balign 4
L_data:
"""


def make_blob_multi(work, guard, hooks, dest, payload):
    """B2 code with several hooks [(addr, old, new)]."""
    if dest % 32 or len(payload) % 4 or not hooks:
        raise SystemExit("destination non alignée sur 32, charge non multiple de 4 ou aucun branchement")
    data = struct.pack("<5I", guard[0], guard[1], dest, len(payload), len(hooks))
    data += b"".join(struct.pack("<3I", *h) for h in hooks)
    return struct.pack("<I", 4) + loader_code(work, LOADER_MULTI) + data + payload


def parse_blob_multi(blob, work):
    code = loader_code(work, LOADER_MULTI)
    if struct.unpack_from("<I", blob, 0)[0] != 4 or blob[4:4 + len(code)] != code:
        raise SystemExit("code B2 : chargeur différent du nôtre")
    o = 4 + len(code)
    g, v, dest, size, n = struct.unpack_from("<5I", blob, o)
    hooks = [struct.unpack_from("<3I", blob, o + 20 + 12 * i) for i in range(n)]
    payload = blob[o + 20 + 12 * n:]
    if len(payload) != size:
        raise SystemExit(f"code B2 : charge {len(payload)} octets, longueur annoncée {size}")
    return dict(guard=(g, v), hooks=hooks, dest=dest, payload=payload)


def write_s(path, blob, meta, versions, header_comment):
    """The .s text for newserv. meta: {key: value} (visibility, name, description; value None: bare key, e.g.
    show_return_value); versions: ["2OEF"]."""
    lines = ["# " + c if c else "#" for c in header_comment.splitlines()]
    lines.append("")
    for k, v in meta.items():
        lines.append(f".meta {k}" if v is None else f'.meta {k}="{v}"')
    lines += ["", ".versions " + " ".join(versions), "", "entry_ptr:", "reloc0:", "  .data     start", "start:"]
    body = blob[4:]
    for i in range(0, len(body), 16):
        lines.append("  .binary   " + body[i:i + 16].hex().upper())
    lines.append("")
    pathlib.Path(path).write_text("\n".join(lines))


def read_s(path):
    """B2 code bytes of a .s written by write_s (word 0 = offset of 'start', i.e. 4)."""
    text = pathlib.Path(path).read_text()
    m = re.search(r"^entry_ptr:\s*\nreloc0:\s*\n\s*\.data\s+start\s*\nstart:\s*\n((?:\s*\.binary\s+[0-9A-F]+\s*\n?)+)",
                  text, re.M)
    if not m:
        raise SystemExit(f"{path} : forme attendue entry_ptr/reloc0/.data start/start/.binary")
    body = bytes.fromhex("".join(re.findall(r"\.binary\s+([0-9A-F]+)", m.group(1))))
    meta = {k: (v if q else None) for k, q, v in re.findall(r'^\.meta\s+(\w+)(="([^"]*)")?\s*$', text, re.M)}
    vers = re.findall(r"^\.versions\s+(.+)$", text, re.M)
    return struct.pack("<I", 4) + body, meta, [v.split() for v in vers]


# ---- qemu-sh4 (user mode): the loader in a fake memory image mapped at 8C010000 -----------------------
HARNESS = """\t.text
\t.global _start
_start:\tmov.l\tL_blob,r0
\tadd\t#4,r0
\tjsr\t@r0
\tnop
\tmov.l\tL_out,r1
\tmov.l\tr0,@r1
\tmov\t#4,r3
\tmov\t#1,r4
\tmov.l\tL_out,r5
\tmov\t#4,r6
\ttrapa\t#0x13
\tmov\t#4,r3
\tmov\t#1,r4
\tmov.l\tL_img,r5
\tmov.l\tL_len,r6
\ttrapa\t#0x13
\tmov\t#1,r3
\tmov\t#0,r4
\ttrapa\t#0x11
\t.balign 4
L_blob:\t.long\tblob
L_out:\t.long\tout
L_img:\t.long\tIMAGE_AT
L_len:\t.long\tIMAGE_LEN
out:\t.long\t0
\t.balign 32
blob:
"""


def elf_two(low, low_at, high, high_at):
    """Minimal ELF (SH, little endian) with two PT_LOAD segments; entry = low_at."""
    eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, low_at, 52, 0, 0, 52, 32,
                     2, 40, 0, 0)
    o1 = 0x1000
    o2 = o1 + ((len(low) + 0xFFF) & ~0xFFF)
    ph = struct.pack("<8I", 1, o1, low_at, low_at, len(low), len(low), 7, 0x1000)
    ph += struct.pack("<8I", 1, o2, high_at, high_at, len(high), len(high), 7, 0x1000)
    return (eh + ph).ljust(o1, b"\0") + low.ljust(o2 - o1, b"\0") + high


def run_loader(work, blob, image, image_at):
    """Runs the loader of blob (B2 code; word 0 relocated as the game does) against image (bytes mapped at
    image_at). Returns (r0, image after)."""
    qemu = shutil.which("qemu-sh4")
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    (work / "h.s").write_text(HARNESS.replace("IMAGE_AT", f"{image_at:#x}").replace("IMAGE_LEN", f"{len(image):#x}"))
    run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "h.o"), str(work / "h.s")])
    run(["sh-elf-ld", "-EL", "-Ttext=0x10001000", "-e", "0x10001000", "-o", str(work / "h.elf"), str(work / "h.o")])
    run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(work / "h.elf"), str(work / "h.bin")])
    h = (work / "h.bin").read_bytes()
    b = bytearray(blob)
    struct.pack_into("<I", b, 0, 0x10001000 + len(h) + struct.unpack_from("<I", b, 0)[0])
    exe = work / "l.exe"
    exe.write_bytes(elf_two(h + bytes(b), 0x10001000, bytes(image), image_at))
    exe.chmod(0o755)
    r = subprocess.run([qemu, str(exe)], capture_output=True, timeout=60)
    if r.returncode or len(r.stdout) != 4 + len(image):
        raise SystemExit(f"qemu-sh4 : code {r.returncode}, {r.stderr.decode('latin-1')[-300:]}")
    return struct.unpack_from("<I", r.stdout, 0)[0], r.stdout[4:]


def selftest(work, guard=(0x8C2F91EC, 0x00070075), hook=(0x8C2F91F0, 0x8C1A75E4, 0x8C296E00 + 0x194),
             dest=0x8C296E00, payload=None, base_image=None, image_at=0x8C2F0000):
    """Loader cases under qemu-sh4: [(name, ok, detail)] ; None without qemu-sh4.
    base_image: bytes mapped at image_at (default: a zero image with the guard and hook words)."""
    if not shutil.which("qemu-sh4"):
        return None
    work = pathlib.Path(work)
    payload = payload or bytes((i * 37 + 11) & 0xFF for i in range(0x220))
    if base_image is None:
        image_at = 0x8C296000
        img = bytearray(0x8C2FA000 - image_at)
        struct.pack_into("<I", img, guard[0] - image_at, guard[1])
        struct.pack_into("<I", img, hook[0] - image_at, hook[1])
    else:
        img = bytearray(base_image)

    def word(im, a):
        return struct.unpack_from("<I", im, a - image_at)[0]

    def zone(im):
        return bytes(im[dest - image_at: dest - image_at + len(payload)])

    blob = make_blob(work / "blob", guard, hook, dest, payload)
    res = []
    # 1. unmodified game
    r0, after = run_loader(work / "c1", blob, img, image_at)
    changed = [i for i in range(len(img)) if img[i] != after[i]]
    allowed = set(range(dest - image_at, dest - image_at + len(payload))) | set(range(hook[0] - image_at, hook[0] - image_at + 4))
    ok = r0 == 1 and zone(after) == payload and word(after, hook[0]) == hook[2] and set(changed) <= allowed
    res.append(("jeu d'origine : charge écrite, mot de branchement changé, rien d'autre", ok,
                f"r0={r0}, {len(changed)} octets changés"))
    # 2. applied twice (second connection)
    r0b, after2 = run_loader(work / "c2", blob, after, image_at)
    res.append(("appliqué deux fois : même image", r0b == 1 and after2 == after, f"r0={r0b}"))
    # 3. wrong game (guard word)
    bad = bytearray(img)
    struct.pack_into("<I", bad, guard[0] - image_at, guard[1] ^ 0x100)
    r0c, after3 = run_loader(work / "c3", blob, bad, image_at)
    res.append(("autre jeu (mot de garde) : rien d'écrit", r0c == 2 and after3 == bytes(bad), f"r0={r0c}"))
    # 4. hook owned by something else (extension of phase 155: 8CF80160)
    bad = bytearray(img)
    struct.pack_into("<I", bad, hook[0] - image_at, 0x8CF80160)
    r0d, after4 = run_loader(work / "c4", blob, bad, image_at)
    res.append(("mot de branchement pris (extension) : rien d'écrit", r0d == 3 and after4 == bytes(bad), f"r0={r0d}"))
    # 5. destination occupied by other bytes
    bad = bytearray(img)
    bad[dest - image_at + 0x100] = 0x5A
    r0e, after5 = run_loader(work / "c5", blob, bad, image_at)
    res.append(("zone occupée : rien d'écrit", r0e == 4 and after5 == bytes(bad), f"r0={r0e}"))
    # 6. hook already ours, zone already ours (static patch of the executable, phase 156): no change
    r0f, after6 = run_loader(work / "c6", blob, after, image_at)
    res.append(("exécutable déjà patché : rien ne change", r0f == 1 and after6 == after, f"r0={r0f}"))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--read", metavar="FILE.s")
    ap.add_argument("--selftest", metavar="WORK_DIR")
    a = ap.parse_args()
    if a.read:
        blob, meta, vers = read_s(a.read)
        with tempfile.TemporaryDirectory() as work:
            info = parse_blob(blob, work)
        print(f"méta : {meta}")
        print(f"versions : {vers}")
        print(f"code B2 : {len(blob)} octets (chargeur {len(info['loader'])}, données {4 * DATA_WORDS}, "
              f"charge {len(info['payload'])})")
        print(f"garde : {info['guard'][0]:08X} = {info['guard'][1]:08X}")
        print(f"branchement : {info['hook'][0]:08X} : {info['hook'][1]:08X} -> {info['hook'][2]:08X}")
        print(f"charge : {info['dest']:08X}..{info['dest'] + len(info['payload']):08X}")
        return 0
    if a.selftest:
        st = selftest(a.selftest)
        if st is None:
            print("qemu-sh4 absent")
            return 1
        for n, ok, d in st:
            print(f"- {n} : {'OK' if ok else 'ÉCHEC'} ({d})")
        return 0 if all(ok for _n, ok, _d in st) else 1
    ap.error("--read FILE.s ou --selftest WORK_DIR")


if __name__ == "__main__":
    sys.exit(main())
