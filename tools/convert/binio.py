"""Petits outils binaires communs (boutisme, alignement)."""
import struct


def align(n, a):
    return (n + a - 1) & ~(a - 1)


def pad_to(buf, a, fill=0):
    """Complète un bytearray jusqu'à un multiple de a."""
    buf.extend(bytes([fill]) * (align(len(buf), a) - len(buf)))
    return buf


class Endian:
    """Lecture et écriture de champs dans un boutisme donné ('<' ou '>')."""

    def __init__(self, be):
        self.be = be
        self.e = '>' if be else '<'

    def u8(self, d, o):
        return d[o]

    def u16(self, d, o):
        return struct.unpack_from(self.e + 'H', d, o)[0]

    def s16(self, d, o):
        return struct.unpack_from(self.e + 'h', d, o)[0]

    def u32(self, d, o):
        return struct.unpack_from(self.e + 'I', d, o)[0]

    def s32(self, d, o):
        return struct.unpack_from(self.e + 'i', d, o)[0]

    def f32(self, d, o):
        return struct.unpack_from(self.e + 'f', d, o)[0]

    def unpack(self, fmt, d, o):
        return struct.unpack_from(self.e + fmt, d, o)

    def pack(self, fmt, *v):
        return struct.pack(self.e + fmt, *v)

    def pack_into(self, fmt, d, o, *v):
        struct.pack_into(self.e + fmt, d, o, *v)


BE = Endian(True)
LE = Endian(False)


def swap32_inplace(buf, start, end):
    """Inverse l'ordre des octets de chaque mot de 32 bits de [start, end)."""
    n = (end - start) // 4
    if n <= 0:
        return
    w = struct.unpack_from('>%dI' % n, buf, start)
    struct.pack_into('<%dI' % n, buf, start, *w)


def swap16_inplace(buf, start, end):
    n = (end - start) // 2
    if n <= 0:
        return
    w = struct.unpack_from('>%dH' % n, buf, start)
    struct.pack_into('<%dH' % n, buf, start, *w)


def cstr(d, o, maxlen=None):
    end = d.index(0, o) if maxlen is None else o + maxlen
    s = d[o:end]
    z = s.find(0)
    return bytes(s if z < 0 else s[:z])
