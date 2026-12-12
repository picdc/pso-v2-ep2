"""AFS (archive indexée CRI) : lecture et écriture.

Disposition observée (DC et GC) :
  +0  'AFS\\0'
  +4  nombre d'entrées (u32 LE, les deux consoles)
  +8  n x (position u32 LE, taille u32 LE)
  puis (position, taille) de la table des noms, ou (0, 0)
Données alignées sur 0x800, zéros entre les fichiers, fichier complété à 0x800.
DC : index dans une zone de 0x80000 octets, pas de table de noms.
GC : ItemModel/ItemTexture/ItemKT ont une zone de 0x1000 et une table de noms (entrées de 0x30)
en fin d'archive. Les autres AFS GC suivent la convention DC.
"""
import struct
from .binio import align

SECTOR = 0x800
DC_HEADER = 0x80000


class AfsArchive:
    def __init__(self, files=None, header_size=DC_HEADER, names=None):
        self.files = list(files or [])
        self.header_size = header_size
        self.names = names            # bytes de la table des noms (n x 0x30), ou None

    def __len__(self):
        return len(self.files)


def read(data):
    data = bytes(data)
    if data[:4] != b'AFS\0':
        raise ValueError('pas une archive AFS')
    n = struct.unpack_from('<I', data, 4)[0]
    idx = [struct.unpack_from('<II', data, 8 + 8 * k) for k in range(n)]
    files = [data[o:o + s] for o, s in idx]
    noff, nsize = struct.unpack_from('<II', data, 8 + 8 * n)
    names = data[noff:noff + nsize] if noff and nsize else None
    first = min((o for o, s in idx if o), default=align(16 + 8 * n, SECTOR))
    return AfsArchive(files, first, names)


def write(arc):
    n = len(arc.files)
    hsz = arc.header_size
    if hsz is None or hsz == 'auto':
        hsz = align(8 + 8 * n + 8, SECTOR)
    if hsz < 8 + 8 * n + 8:
        raise ValueError('zone d\'index trop petite')
    out = bytearray(hsz)
    out[0:4] = b'AFS\0'
    struct.pack_into('<I', out, 4, n)
    for k, blob in enumerate(arc.files):
        off = len(out)
        struct.pack_into('<II', out, 8 + 8 * k, off, len(blob))
        out += blob
        out += bytes(align(len(out), SECTOR) - len(out))
    if arc.names is not None:
        off = len(out)
        struct.pack_into('<II', out, 8 + 8 * n, off, len(arc.names))
        out += arc.names
        out += bytes(align(len(out), SECTOR) - len(out))
    return bytes(out)


def name_list(arc):
    """Noms de la table des noms (GC), ou None."""
    if arc.names is None:
        return None
    return [arc.names[k:k + 0x20].split(b'\0')[0].decode('latin-1')
            for k in range(0, len(arc.names), 0x30)]


def to_dc(arc, convert_entry=None):
    """Archive DC : index de 0x80000, sans table de noms ; entrées converties si demandé."""
    files = arc.files if convert_entry is None else [convert_entry(k, b) for k, b in enumerate(arc.files)]
    return AfsArchive(files, DC_HEADER, None)
