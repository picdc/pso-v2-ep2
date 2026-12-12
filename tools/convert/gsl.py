"""GSL (archive de zone) : lecture et écriture.

Index de 0x3000 octets (256 entrées de 0x30, la première entrée vide termine la liste) :
  +0x00 nom (0x20, terminé par 0)
  +0x20 position en secteurs de 0x800
  +0x24 taille en octets
  +0x28 taille décompressée (0 : non compressé ; sinon PRS)
  +0x2C inutilisé
Champs gros-boutistes sur GC, petit-boutistes sur DC. Données alignées sur 0x800, dans l'ordre de
l'index, zéros entre les fichiers ; archive complétée à 0x800.
"""
import struct
from .binio import align

SECTOR = 0x800
INDEX_SIZE = 0x3000
MAX_ENTRIES = INDEX_SIZE // 0x30


class GslEntry:
    def __init__(self, name, data, dsize=0, unused=0):
        self.name = name
        self.data = data
        self.dsize = dsize      # taille décompressée si data est un flux PRS, sinon 0
        self.unused = unused

    def payload(self):
        if self.dsize:
            from . import prs
            return prs.decompress(self.data, self.dsize)
        return self.data


def detect_be(data):
    """Boutisme de l'index : la position du premier fichier doit tomber dans l'archive."""
    lo, = struct.unpack_from('<I', data, 0x20)
    return not (0 < lo * SECTOR < len(data))


def read(data, be=None):
    if be is None:
        be = detect_be(data)
    e = '>' if be else '<'
    out = []
    p = 0
    while p + 0x30 <= len(data) and p < INDEX_SIZE:
        raw = data[p:p + 0x20]
        if raw[0] == 0:
            break
        name = raw.split(b'\0')[0].decode('latin-1')
        off, size, dsz, unk = struct.unpack_from(e + 'IIII', data, p + 0x20)
        out.append(GslEntry(name, bytes(data[off * SECTOR:off * SECTOR + size]), dsz, unk))
        p += 0x30
    return out


def write(entries, be=False):
    if len(entries) > MAX_ENTRIES - 1:
        # le jeu DC lit 6 secteurs (256 entrées) ; une entrée vide doit terminer l'index
        raise ValueError('trop d\'entrées GSL : %d (max %d)' % (len(entries), MAX_ENTRIES - 1))
    e = '>' if be else '<'
    out = bytearray(INDEX_SIZE)
    for k, ent in enumerate(entries):
        nm = ent.name.encode('latin-1')
        if len(nm) > 0x20:
            raise ValueError('nom trop long : %s' % ent.name)
        p = 0x30 * k
        out[p:p + len(nm)] = nm
        struct.pack_into(e + 'IIII', out, p + 0x20, len(out) // SECTOR, len(ent.data), ent.dsize, ent.unused)
        out += ent.data
        out += bytes(align(len(out), SECTOR) - len(out))
    return bytes(out)
