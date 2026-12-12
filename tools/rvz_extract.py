#!/usr/bin/env python3
"""Décode une image RVZ GameCube (Dolphin) en image GCM brute.

Format : docs/WiaAndRvz.md de Dolphin (en-têtes, données brutes, groupes zstd,
paquets RVZ). Les zones de bourrage (« junk ») sont écrites en zéros : elles ne
portent aucun fichier. L'image n'est donc pas identique octet pour octet au
disque, mais chaque fichier du système de fichiers l'est.

Usage : rvz_extract.py ENTREE.rvz SORTIE.iso
"""
import struct
import sys
from compression import zstd


def u32(b, o):
    return struct.unpack_from(">I", b, o)[0]


def u64(b, o):
    return struct.unpack_from(">Q", b, o)[0]


def main(src, dst):
    f = open(src, "rb")
    head = f.read(0x48)
    if head[:4] != b"RVZ\x01":
        sys.exit("pas un fichier RVZ")
    disc_size = u32(head, 0xC)
    iso_size = u64(head, 0x24)
    disc = f.read(disc_size)
    disc_type, compression, _lvl, chunk = struct.unpack_from(">IIiI", disc, 0)
    if disc_type != 1:
        sys.exit("seul le type GameCube (1) est traité")
    if compression != 5:
        sys.exit(f"compression {compression} non traitée (zstd = 5 seulement)")
    dhead = disc[0x10:0x90]
    n_part = u32(disc, 0x90)
    if n_part:
        sys.exit("partitions Wii non traitées")
    n_raw, raw_off = u32(disc, 0xB4), u64(disc, 0xB8)
    raw_size = u32(disc, 0xC0)
    n_groups, group_off = u32(disc, 0xC4), u64(disc, 0xC8)
    group_size = u32(disc, 0xD0)

    f.seek(raw_off)
    raws = zstd.decompress(f.read(raw_size))
    f.seek(group_off)
    groups = zstd.decompress(f.read(group_size))
    assert len(groups) >= n_groups * 12, "table des groupes trop courte"

    out = open(dst, "wb")
    out.truncate(iso_size)
    out.seek(0)
    out.write(dhead)
    junk = 0
    for r in range(n_raw):
        off, size, gi, ng = struct.unpack_from(">QQII", raws, r * 0x18)
        skip = off % 0x8000
        off -= skip
        size += skip
        for k in range(ng):
            g_off, g_size, packed = struct.unpack_from(">III", groups, (gi + k) * 12)
            pos = off + k * chunk
            want = min(chunk, off + size - pos)
            if g_size == 0:
                continue  # zéros
            f.seek(g_off << 2)
            data = f.read(g_size & 0x7FFFFFFF)
            if g_size & 0x80000000:
                data = zstd.decompress(data)
            if packed:
                buf = bytearray()
                p = 0
                while len(buf) < want and p < len(data):
                    n = u32(data, p)
                    p += 4
                    if n & 0x80000000:
                        n &= 0x7FFFFFFF
                        p += 68  # graine du générateur, ignorée
                        buf += bytes(n)
                        junk += n
                    else:
                        buf += data[p:p + n]
                        p += n
                data = bytes(buf)
            data = data[:want]
            # Les 0x80 premiers octets viennent de dhead.
            if pos < 0x80:
                cut = 0x80 - pos
                data = data[cut:]
                pos = 0x80
            out.seek(pos)
            out.write(data)
    out.close()
    print(f"{dst} : {iso_size} octets ; bourrage mis à zéro : {junk} octets")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
