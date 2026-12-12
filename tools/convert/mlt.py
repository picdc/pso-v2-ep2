"""Banques de sons Manatee du Dreamcast (`SE_*.MLT`) : lecture, écriture, édition.

Structure mesurée sur les 18 MLT du disque DC (docs/10-sons.md), petit-boutiste :

    SMLT : 'SMLT', version (2), nombre d'unités, 0x14 octets 0xFF
    unité (0x20) : étiquette, numéro de banque, adresse AICA, taille AICA, position dans le fichier
                   (0xFFFFFFFF = pas de données), taille dans le fichier, 0, 0
    SFPW (zone de travail DSP), SFPB (programme DSP), SFOB (sorties), SOSB × 6 (banques d'effets
    0..5), SMPB/SMSB (MIDI, ville seulement), SPSR (flux, STREAM.MLT).

    bloc : étiquette, version, taille utile (jusqu'à 'ENDB' compris), ..., somme des octets
           [4, taille - 8[ sur 32 bits, 'ENDB', bourrage 0xFF jusqu'à un multiple de 0x20.

    SOSB : en-tête (étiquette, version, taille, nombre N), N positions (u32, depuis le bloc),
           N entrées SOSP de 0x40 ('SOSP' ... 'ENDP'), puis les échantillons 'SOSD' données 'ENDD'.
    SOSP (positions dans l'entrée) :
        +04 u16 : bits 0-6 = adresse haute, bits 7-8 = format (0 PCM 16, 1 PCM 8, 2 ADPCM),
                  bit 9 = boucle (registre 0 de la voie AICA)
        +06 u16 : adresse basse ; adresse = position des données dans le bloc SOSB
        +08 u16 : début de boucle (échantillons) ; +0A u16 : fin (échantillons)
        +10 u16 : hauteur (OCT/FNS) ; +2C u8 note de base, +2D u8 réglage fin ; +30 = +08, +34 = +0A
        le reste (enveloppe, volume, panoramique) est gardé tel quel.
Un identifiant d'effet DC vaut (banque << 16) | numéro d'entrée (sdShotPlay).
"""
import struct

from . import aica

HDR_PAD = b'\xff' * 0x14
NO_DATA = 0xFFFFFFFF


class Unit:
    def __init__(self, tag, bank, aica_addr, aica_size, file_off, file_size, extra, data):
        self.tag, self.bank = tag, bank
        self.aica_addr, self.aica_size = aica_addr, aica_size
        self.file_off, self.file_size = file_off, file_size
        self.extra = extra
        self.data = data        # octets du bloc (bourrage compris) ou None
        self.sosb = None        # Sosb si étiquette SOSB et données

    def __repr__(self):
        return '<%s %d aica=%#x+%#x file=%#x+%#x>' % (self.tag, self.bank, self.aica_addr,
                                                     self.aica_size, self.file_off, self.file_size)


class Mlt:
    def __init__(self, version, units, hdr_pad=HDR_PAD):
        self.version, self.units, self.hdr_pad = version, units, hdr_pad

    def bank(self, n):
        for u in self.units:
            if u.tag == 'SOSB' and u.bank == n:
                return u
        return None


class Sosp:
    """Une entrée d'effet (0x40 octets)."""

    def __init__(self, raw):
        assert raw[:4] == b'SOSP' and raw[0x3C:0x40] == b'ENDP'
        self.raw = bytearray(raw)
        self.chunk = None   # indice de l'échantillon référencé (None : entrée vide ou invalide)

    def u16(self, o):
        return struct.unpack_from('<H', self.raw, o)[0]

    def set16(self, o, v):
        struct.pack_into('<H', self.raw, o, v)

    @property
    def reg0(self):
        return self.u16(4)

    @property
    def valid(self):
        return (self.reg0 & 0xFC00) == 0 and ((self.reg0 >> 7) & 3) != 3

    @property
    def addr(self):
        return ((self.reg0 & 0x7F) << 16) | self.u16(6)

    @addr.setter
    def addr(self, a):
        self.set16(4, (self.reg0 & ~0x7F) | ((a >> 16) & 0x7F))
        self.set16(6, a & 0xFFFF)

    @property
    def fmt(self):
        return (self.reg0 >> 7) & 3     # 0 PCM16, 1 PCM8, 2 ADPCM

    @property
    def loop(self):
        return (self.reg0 >> 9) & 1

    @property
    def lsa(self):
        return self.u16(8)

    @property
    def lea(self):
        return self.u16(0xA)

    @property
    def pitch(self):
        return self.u16(0x10)

    @property
    def rate(self):
        return aica.pitch_to_hz(self.pitch)

    @property
    def base_note(self):
        return self.raw[0x2C], self.raw[0x2D]

    def nbytes(self):
        n = self.lea
        return n * 2 if self.fmt == 0 else (n if self.fmt == 1 else (n + 1) // 2)


class Sosb:
    def __init__(self, version, entries, chunks, tail=b''):
        self.version, self.entries, self.chunks = version, entries, chunks

    def decode(self, i):
        """PCM 16 bits de l'entrée i (jusqu'à la fin de boucle) et sa fréquence."""
        e = self.entries[i]
        if e.chunk is None:
            return [], 0
        d = self.chunks[e.chunk]
        n = e.lea
        if e.fmt == 2:
            return aica.adpcm_decode(d, min(n, len(d) * 2)), e.rate
        if e.fmt == 1:
            return aica.pcm8_decode(d, min(n, len(d))), e.rate
        return aica.pcm16_decode(d, min(n, len(d) // 2)), e.rate


# --- lecture ---------------------------------------------------------------------------------

def checksum(blob, size):
    return sum(blob[4:size - 8]) & 0xFFFFFFFF


def parse_sosb(b):
    tag, ver, size, cnt = struct.unpack_from('<4sIII', b, 0)
    assert tag == b'SOSB', tag
    assert b[size - 4:size] == b'ENDB'
    assert struct.unpack_from('<I', b, size - 8)[0] == checksum(b, size), 'somme SOSB'
    offs = struct.unpack_from('<%dI' % cnt, b, 16)
    exp = 16 + 4 * cnt
    for o in offs:
        assert o == exp, 'entrées SOSP non contiguës'
        exp += 0x40
    entries = [Sosp(b[o:o + 0x40]) for o in offs]
    chunks, starts = [], {}
    p = exp
    while p < size - 8 and b[p:p + 4] == b'SOSD':
        e = b.find(b'ENDD', p + 4)
        starts[p + 4] = len(chunks)
        chunks.append(bytes(b[p + 4:e]))
        p = e + 4
    assert p == size - 8, 'fin des échantillons'
    for e in entries:
        if e.valid and e.addr in starts:
            e.chunk = starts[e.addr]
    return Sosb(ver, entries, chunks)


def parse(data):
    tag, ver, n = struct.unpack_from('<4sII', data, 0)
    assert tag == b'SMLT', tag
    units = []
    for i in range(n):
        t, bank, aa, asz, fo, fsz = struct.unpack_from('<4s5I', data, 0x20 + i * 0x20)
        extra = data[0x20 + i * 0x20 + 0x18:0x20 + i * 0x20 + 0x20]
        blob = None if fo == NO_DATA else data[fo:fo + fsz]
        u = Unit(t.decode('ascii'), bank, aa, asz, fo, fsz, extra, blob)
        if u.tag == 'SOSB' and blob is not None:
            u.sosb = parse_sosb(blob)
        units.append(u)
    m = Mlt(ver, units, data[0x0C:0x20])
    addr = units[0].aica_addr if units else 0
    m.sequential = True
    for u in units:
        if u.aica_addr != addr:
            m.sequential = False
        addr = u.aica_addr + u.aica_size
    return m


# --- écriture --------------------------------------------------------------------------------

def build_sosb(s):
    cnt = len(s.entries)
    head = 16 + 4 * cnt
    body_start = head + 0x40 * cnt
    pos, starts = body_start, []
    for c in s.chunks:
        starts.append(pos + 4)
        pos += 8 + len(c)
    size = pos + 8
    out = bytearray(struct.pack('<4sIII', b'SOSB', s.version, size, cnt))
    out += struct.pack('<%dI' % cnt, *[head + 0x40 * i for i in range(cnt)])
    for e in s.entries:
        if e.chunk is not None:
            e.addr = starts[e.chunk]
        out += e.raw
    for c in s.chunks:
        out += b'SOSD' + c + b'ENDD'
    out += struct.pack('<I', checksum(out + b'\0' * 8, size)) + b'ENDB'
    assert len(out) == size
    out += b'\xff' * (-len(out) % 0x20)
    return bytes(out)


def build(m, relayout=None):
    """Écrit la MLT. `relayout` recalcule positions et adresses AICA (unités à la suite, à partir de
    l'adresse de la première unité, dans l'ordre de la table). Par défaut : si la MLT lue était
    disposée ainsi (vrai pour les 17 SE_*.MLT, faux pour STREAM.MLT)."""
    if relayout is None:
        relayout = getattr(m, 'sequential', True)
    n = len(m.units)
    blobs = []
    for u in m.units:
        if u.sosb is not None:
            blobs.append(build_sosb(u.sosb))
        else:
            blobs.append(u.data)
    out = bytearray(struct.pack('<4sII', b'SMLT', m.version, n) + m.hdr_pad)
    table = bytearray()
    pos = 0x20 + 0x20 * n
    addr = m.units[0].aica_addr if m.units else 0
    for u, blob in zip(m.units, blobs):
        if relayout:
            u.aica_addr = addr
            if blob is not None:
                u.aica_size = len(blob)
                u.file_off, u.file_size = pos, len(blob)
                pos += len(blob)
            addr += u.aica_size
        table += struct.pack('<4s5I', u.tag.encode('ascii'), u.bank, u.aica_addr, u.aica_size,
                             u.file_off, u.file_size) + u.extra
    out += table
    for u, blob in zip(m.units, blobs):
        if blob is not None:
            if len(out) < u.file_off:
                out += b'\xff' * (u.file_off - len(out))
            assert len(out) == u.file_off, (u, len(out))
            out += blob
    return bytes(out)


def aica_end(m):
    """Première adresse AICA libre après les unités."""
    return max(u.aica_addr + u.aica_size for u in m.units)


AICA_RAM = 0x200000


# --- édition ---------------------------------------------------------------------------------

def make_sosp(template, fmt, nsamples, rate_reg=None, note=None, loop=None):
    """Nouvelle entrée à partir d'une entrée modèle (enveloppe, volume, panoramique gardés).
    `loop` = (début, fin) en échantillons ou None."""
    e = Sosp(bytes(template.raw))
    reg0 = (fmt & 3) << 7
    if loop:
        reg0 |= 1 << 9
    e.set16(4, reg0)
    lsa, lea = (loop if loop else (0, nsamples))
    lea = min(lea, 0xFFFF)
    e.set16(8, lsa)
    e.set16(0xA, lea)
    e.set16(0x30, lsa)
    e.set16(0x34, lea)
    struct.pack_into('<I', e.raw, 0x28, 0 if not loop else struct.unpack_from('<I', template.raw, 0x28)[0])
    if rate_reg is not None:
        e.set16(0x10, rate_reg)
    if note is not None:
        e.raw[0x2C], e.raw[0x2D] = note
    return e


def add_sample(sosb, template, pcm, fmt=2, loop=None, pad_ms=4):
    """Ajoute un échantillon (PCM 16 bits) et une entrée copiée de `template` (enveloppe, volume,
    panoramique, hauteur et note de base gardés : le PCM doit être à la fréquence du modèle,
    `template.rate`). Rend le numéro de la nouvelle entrée."""
    rate = template.rate
    nsamp = len(pcm)
    assert nsamp <= 0xFFFF, 'échantillon trop long (65535 au plus)'
    tail = [0] * int(rate * pad_ms / 1000)
    if fmt == 2:
        data = aica.adpcm_encode(list(pcm) + tail)
        data += b'\x80' * (-len(data) % 4)
    else:
        data = aica.pcm16_encode(list(pcm) + tail)
        data += b'\0' * (-len(data) % 4)
    e = make_sosp(template, fmt, nsamp, None, None, loop)
    e.chunk = len(sosb.chunks)
    sosb.chunks.append(data)
    sosb.entries.append(e)
    return len(sosb.entries) - 1


def find_template(m, pitch=0x7800, fmt=2):
    """Première entrée valide, sans boucle, du format et de la hauteur voulus (banques 3, puis 4, 1, 2,
    5, 0) : modèle de réglages pour une nouvelle entrée."""
    for b in (3, 4, 1, 2, 5, 0):
        u = m.bank(b)
        if not u or not u.sosb:
            continue
        for i, e in enumerate(u.sosb.entries):
            if e.chunk is not None and e.fmt == fmt and not e.loop and e.pitch == pitch:
                return b, i, e
    return None


def describe(m):
    rows = []
    for u in m.units:
        r = {'tag': u.tag, 'bank': u.bank, 'aica': u.aica_addr, 'aica_size': u.aica_size,
             'file_off': u.file_off, 'file_size': u.file_size}
        if u.sosb:
            r['entries'] = len(u.sosb.entries)
            r['samples'] = len(u.sosb.chunks)
        rows.append(r)
    return rows
