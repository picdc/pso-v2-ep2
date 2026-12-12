"""Fichiers REL (données à relocation) : pied de 0x20 et table des pointeurs.

Pied (en fin de fichier) : position de la table, nombre de pointeurs, 1, 0, racine, 0, 0, 0.
Table : un u16 par pointeur, écart en mots de 4 octets depuis le pointeur précédent (le premier
depuis 0). Boutisme natif (BE sur GC). Disposition observée (ItemPMT DC et GC) : données, table
alignée sur 0x20, pied aligné sur 0x20.
"""
import struct
from .binio import align


def read_footer(data, be):
    e = '>' if be else '<'
    f = struct.unpack_from(e + '8I', data, len(data) - 0x20)
    return {'table': f[0], 'count': f[1], 'w2': f[2], 'w3': f[3], 'root': f[4], 'tail': f[5:8]}


def read_relocs(data, be):
    e = '>' if be else '<'
    f = read_footer(data, be)
    pos = []
    p = 0
    for k in range(f['count']):
        p += 4 * struct.unpack_from(e + 'H', data, f['table'] + 2 * k)[0]
        pos.append(p)
    return f['root'], pos


def build(body, pointer_positions, root, be, table_align=0x20, footer_align=0x20):
    """body : données (racine comprise). Rend le fichier REL complet."""
    e = '>' if be else '<'
    out = bytearray(body)
    out += bytes(align(len(out), table_align) - len(out))
    table = len(out)
    pos = sorted(pointer_positions)
    last = 0
    for p in pos:
        d = (p - last) // 4
        if p % 4 or d > 0xFFFF:
            raise ValueError('pointeur 0x%x impossible à décrire' % p)
        out += struct.pack(e + 'H', d)
        last = p
    out += bytes(align(len(out), footer_align) - len(out))
    out += struct.pack(e + '8I', table, len(pos), 1, 0, root, 0, 0, 0)
    return bytes(out)
