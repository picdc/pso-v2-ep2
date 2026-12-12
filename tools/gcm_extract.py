#!/usr/bin/env python3
"""Extrait le système de fichiers d'une image GCM (GameCube).

Écrit sys/boot.bin, sys/bi2.bin, sys/apploader.img, sys/main.dol, sys/fst.bin
et files/... ; écrit aussi files.tsv (chemin, décalage, taille, sha1).

Usage : gcm_extract.py IMAGE.iso SORTIE/
"""
import hashlib
import os
import struct
import sys


def be32(b, o):
    return struct.unpack_from(">I", b, o)[0]


def dol_size(img, off):
    h = img[off:off + 0x100]
    end = 0x100
    for i in range(18):
        o, s = be32(h, i * 4), be32(h, 0x90 + i * 4)
        if s:
            end = max(end, o + s)
    return end


def main(src, dst):
    img = memoryview(open(src, "rb").read())
    dol_off, fst_off, fst_len = be32(img, 0x420), be32(img, 0x424), be32(img, 0x428)
    apl_size = 0x20 + be32(img, 0x2454) + be32(img, 0x2458)
    sysd = os.path.join(dst, "sys")
    os.makedirs(sysd, exist_ok=True)
    for name, o, n in (("boot.bin", 0, 0x440), ("bi2.bin", 0x440, 0x2000),
                       ("apploader.img", 0x2440, apl_size),
                       ("main.dol", dol_off, dol_size(img, dol_off)),
                       ("fst.bin", fst_off, fst_len)):
        open(os.path.join(sysd, name), "wb").write(img[o:o + n])
    fst = img[fst_off:fst_off + fst_len]
    n = be32(fst, 8)
    strtab = fst_off + n * 12
    rows = []

    def name_at(i):
        o = strtab + (be32(fst, i * 12) & 0xFFFFFF)
        e = o
        while img[e]:
            e += 1
        return bytes(img[o:e]).decode("shift_jis")

    def walk(first, last, path):
        i = first
        while i < last:
            w0, a, b = be32(fst, i * 12), be32(fst, i * 12 + 4), be32(fst, i * 12 + 8)
            nm = name_at(i)
            if w0 >> 24:
                walk(i + 1, b, os.path.join(path, nm))
                i = b
            else:
                p = os.path.join(path, nm)
                full = os.path.join(dst, "files", p)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                data = img[a:a + b]
                open(full, "wb").write(data)
                rows.append((p, a, b, hashlib.sha1(data).hexdigest()))
                i += 1

    walk(1, n, "")
    with open(os.path.join(dst, "files.tsv"), "w") as t:
        t.write("path\toffset\tsize\tsha1\n")
        for r in sorted(rows):
            t.write("%s\t0x%08X\t%d\t%s\n" % r)
    print(f"{len(rows)} fichiers, {sum(r[2] for r in rows)} octets")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
