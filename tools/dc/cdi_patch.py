#!/usr/bin/env python3
"""Rewrite the game executable inside the Enhancement Pack CDI (phase 140, docs/dc/244-image-1.md).

The CDI of the Enhancement Pack (IVES_PSOV2_US_R2_EP.cdi) stores its data track in raw
Mode 2 sectors of 2336 bytes (docs/15-disc-image.md):
    +0     subheader, 8 bytes (00 00 08 00 00 00 08 00 : form 1, data)
    +8     user data, 2048 bytes
    +2056  EDC, 4 bytes (CD-ROM CRC over subheader + data)
    +2060  ECC, 276 bytes (P 172 + Q 104, Reed-Solomon, header zeroed for Mode 2)
The game executable DP_ADDRESS.JPN (4 231 264 bytes, loaded at 0x8C010000) is contiguous in
the CDI. On this disc it is the uncompressed executable XORed word by word with 0x0010241C.

This tool:
  1. finds the file in the CDI (first sector searched, every sector checked);
  2. decodes it (XOR) and checks it against build/disc/dp_address.dec when present;
  3. applies the new executable (--exe) and/or patches (--patch), same size only;
  4. re-encodes it, writes the changed sectors into a copy of the CDI, recomputes their
     EDC and ECC;
  5. checks the result (decoded again from the output CDI).
--check recomputes EDC/ECC of every sector of the file in the input CDI and compares
them with the stored ones (validates the EDC/ECC code); --identity writes an output with no
change (must be byte-identical to the input).

Patch file: one line per change, '#' comments allowed:
    8C296D00 e62f224f...        (address, then hex bytes)
Addresses must lie in the executable (0x8C010000 .. 0x8C010000 + file size).

The output image contains the game: keep it out of the repository (pso/scratch/ or elsewhere).

Usage:
  python3 -I tools/dc/cdi_patch.py --cdi IN.cdi --check
  python3 -I tools/dc/cdi_patch.py --cdi IN.cdi --out OUT.cdi [--exe NEW.dec] [--patch P.txt]
                               [--file build/disc/files/DP_ADDRESS.JPN] [--key 0010241C]
"""
import argparse
import hashlib
import mmap
import os
import shutil
import struct
import sys

EP2 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # pso-v2-ep2
ROOT = os.path.realpath(os.path.join(EP2, 'decomp'))  # pso-v2-decomp (lien decomp/)
SECTOR = 2336
DATA = 2048
SUB = 8
LOAD = 0x8C010000

# ---- EDC / ECC (CD-ROM, ECMA-130 annex A and B) --------------------------------------------
EDC_TABLE = []
for i in range(256):
    e = i
    for _ in range(8):
        e = (e >> 1) ^ (0xD8018001 if e & 1 else 0)
    EDC_TABLE.append(e)

ECC_F = [0] * 256
ECC_B = [0] * 256
for i in range(256):
    j = (i << 1) ^ (0x11D if i & 0x80 else 0)
    ECC_F[i] = j & 0xFF
    ECC_B[i ^ j & 0xFF] = i


def edc(buf):
    e = 0
    for b in buf:
        e = (e >> 8) ^ EDC_TABLE[(e ^ b) & 0xFF]
    return e


def ecc_block(src, major_count, minor_count, major_mult, minor_inc):
    """src: 2340 bytes (header + subheader + data + edc + P parity for Q)."""
    size = major_count * minor_count
    out = bytearray(major_count * 2)
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        a = b = 0
        for _ in range(minor_count):
            t = src[index]
            index += minor_inc
            if index >= size:
                index -= size
            a ^= t
            b ^= t
            a = ECC_F[a]
        a = ECC_B[ECC_F[a] ^ b]
        out[major] = a
        out[major + major_count] = a ^ b
    return out


def ecc(sub_data_edc):
    """sub_data_edc: subheader + data + EDC (2060 bytes). Returns the 276 ECC bytes."""
    buf = bytearray(4) + bytearray(sub_data_edc)        # Mode 2 : header zeroed
    p = ecc_block(buf, 86, 24, 2, 86)
    buf += p
    q = ecc_block(buf, 52, 43, 86, 88)
    return bytes(p + q)


def seal(sub_data):
    """sub_data: subheader + 2048 data. Returns the full 2336-byte sector."""
    e = struct.pack('<I', edc(sub_data))
    return bytes(sub_data) + e + ecc(bytes(sub_data) + e)


# ---- file location and XOR -----------------------------------------------------------------
def locate(m, f):
    p = m.find(f[:DATA])
    if p < SUB:
        raise SystemExit('fichier introuvable dans le CDI')
    base = p - SUB
    n = (len(f) + DATA - 1) // DATA
    for i in range(n):
        o = base + i * SECTOR + SUB
        chunk = f[i * DATA:(i + 1) * DATA]
        if m[o:o + len(chunk)] != chunk:
            raise SystemExit(f'secteur {i} du fichier différent dans le CDI')
    return base, n


def xor(buf, key):
    if len(buf) % 4:
        raise SystemExit('taille non multiple de 4')
    import array
    a = array.array('I', bytes(buf))
    if sys.byteorder != 'little':
        a.byteswap()
    a = array.array('I', (w ^ key for w in a))
    return a.tobytes()


def read_patch(path, exe):
    exe = bytearray(exe)
    n = 0
    for ln, line in enumerate(open(path), 1):
        line = line.split('#')[0].strip()
        if not line:
            continue
        addr, hx = line.split(None, 1)
        a = int(addr, 16)
        data = bytes.fromhex(hx.replace(' ', ''))
        o = a - LOAD
        if o < 0 or o + len(data) > len(exe):
            raise SystemExit(f'{path}:{ln}: adresse {addr} hors de l exécutable')
        exe[o:o + len(data)] = data
        n += len(data)
    return bytes(exe), n


def sha1(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cdi', required=True)
    ap.add_argument('--out')
    ap.add_argument('--exe')
    ap.add_argument('--patch', action='append', default=[])
    ap.add_argument('--file', default=os.path.join(ROOT, 'build/disc/files/DP_ADDRESS.JPN'))
    ap.add_argument('--key', default='0010241C')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--identity', action='store_true')
    a = ap.parse_args()
    key = int(a.key, 16)
    orig_file = open(a.file, 'rb').read()
    with open(a.cdi, 'rb') as fh:
        m = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        base, n = locate(m, orig_file)
        print(f'DP_ADDRESS.JPN : {len(orig_file)} octets, {n} secteurs, CDI +0x{base:X}')
        bad = 0
        if a.check:
            for i in range(n):
                s = m[base + i * SECTOR: base + (i + 1) * SECTOR]
                if seal(s[:SUB + DATA]) != s:
                    bad += 1
            print(f'EDC/ECC recalculés : {n - bad}/{n} identiques')
            if bad:
                return 1
        dec = xor(orig_file, key)
        ref = os.path.join(ROOT, 'build/disc/dp_address.dec')
        if os.path.exists(ref):
            same = open(ref, 'rb').read() == dec
            print(f'décodage XOR {key:08X} : {"identique à" if same else "DIFFÉRENT de"} build/disc/dp_address.dec')
            if not same:
                return 1
        if not a.out:
            return 0
        new = dec
        if a.exe:
            new = open(a.exe, 'rb').read()
            if len(new) != len(dec):
                raise SystemExit(f'--exe : {len(new)} octets, attendu {len(dec)} (même taille seulement)')
        for p in a.patch:
            new, k = read_patch(p, new)
            print(f'{p} : {k} octets écrits')
        if not (a.exe or a.patch or a.identity):
            raise SystemExit('--out demande --exe, --patch ou --identity')
        changed = sum(1 for x, y in zip(new, dec) if x != y)
        print(f'octets changés dans l exécutable : {changed}')
        enc = xor(new, key)
        sectors = [i for i in range(n) if enc[i * DATA:(i + 1) * DATA] != orig_file[i * DATA:(i + 1) * DATA]]
        if a.identity:
            sectors = list(range(n))
        sec_data = {}
        for i in sectors:
            o = base + i * SECTOR
            s = bytearray(m[o:o + SUB + DATA])
            chunk = enc[i * DATA:(i + 1) * DATA]
            s[SUB:SUB + len(chunk)] = chunk
            sec_data[i] = seal(s)
        m.close()
    tmp = a.out + '.tmp'
    shutil.copyfile(a.cdi, tmp)
    with open(tmp, 'r+b') as fo:
        for i, s in sec_data.items():
            fo.seek(base + i * SECTOR)
            fo.write(s)
    os.replace(tmp, a.out)
    # relecture
    with open(a.out, 'rb') as fh:
        m2 = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        back = b''.join(m2[base + i * SECTOR + SUB: base + i * SECTOR + SUB + DATA] for i in range(n))[:len(enc)]
        okseal = all(seal(m2[base + i * SECTOR: base + i * SECTOR + SUB + DATA]) ==
                     m2[base + i * SECTOR: base + (i + 1) * SECTOR] for i in sectors)
        m2.close()
    print(f'secteurs réécrits : {len(sectors)} ; relecture : {"OK" if xor(back, key) == new and okseal else "ÉCHEC"}')
    print(f'{a.out} : sha1 {sha1(a.out)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
