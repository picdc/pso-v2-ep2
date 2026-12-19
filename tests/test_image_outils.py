"""Lecteurs du lot « images » (phase 158) : GDI, CDI, ISO9660, secteurs Mode 1. Rien ne vient de tools/dc.

Les fonctions `fautes_*` rendent une liste de phrases (vide = juste) : les mêmes servent aux images et aux mutations."""
import functools
import mmap
import pathlib
import struct
import unittest

from common import BASE, CDI, DECOMP

SCRATCH = pathlib.Path(DECOMP).parent / "scratch"
RAW, DATA = 2352, 2048
HD, HD_FIN, HD_DONNEES = 45000, 549150, 549000   # zone haute densité (docs/dc/254 §1.1 : 8 GD-ROM de la machine)
CLE = 0x0010241C                                  # XOR mot à mot de DP_ADDRESS.JPN (IWASHI.SEA 8C00427A, docs/dc/247 §1.2)
TAILLE_EXE = 4231264
# sha1 de la piste 3 notés dans docs/dc/254 §4, 257, 258 §3, 259 §4
IMAGES = {
    "base": (SCRATCH / "p149" / "base", "fc8618bfeb666f67dfbb74ee6069edd9e4bd41cd"),
    "155": (SCRATCH / "p155" / "gdi", "717f013efcf13f0920ac3b19a6851d75fc8a2885"),
    "156": (SCRATCH / "p156" / "gdi", "3dd2a9c9ac2e18cba884590f0feb490ea2780578"),
    "157": (SCRATCH / "p157" / "gdi", "ce69dc150e3cfde5d8790132344441f86b42f722"),
}
DEMO142 = "6a74c6c640614664bb81d79fd782d9364b8e65e6"


def mot(b, o):
    return struct.unpack_from("<I", b, o)[0]


def secteurs(n):
    return (n + DATA - 1) // DATA


# ---- secteur Mode 1 (ECMA-130) : on VÉRIFIE les codes (syndromes nuls), on ne les recalcule pas --------------
_crc = []
for _i in range(256):
    for _ in range(8):
        _i = (_i >> 1) ^ (0xD8018001 if _i & 1 else 0)
    _crc.append(_i)
_CRC = [bytes((v >> s) & 255 for v in _crc) for s in (0, 8, 16, 24)]
_X2 = bytes(((i << 1) ^ (0x11D if i & 0x80 else 0)) & 255 for i in range(256))
# Mots de code, en positions dans le secteur (les octets 12..2351 sont pris par mots de 2) : P, 86 colonnes de 26 ;
# Q, 52 diagonales de 43 octets de données et 2 de parité
_P = [[12 + 86 * m + j for m in range(26)] for j in range(86)]
_Q = [[12 + 2 * ((44 * m + 43 * n) % 1118 if m < 43 else 1118 + 26 * (m - 43) + n) + b for m in range(45)]
      for n in range(26) for b in (0, 1)]


def _xor(a, b):
    return (int.from_bytes(a, "little") ^ int.from_bytes(b, "little")).to_bytes(len(a), "little")


def _syndromes(col, mots, n):
    """Entier non nul là où un mot de code est faux (un octet par secteur) : somme nulle et Horner en alpha nul."""
    faux = 0
    for m in mots:
        s0, s1 = 0, 0
        for p in m:
            s0 ^= col[p]
            s1 = int.from_bytes(s1.to_bytes(n, "little").translate(_X2), "little") ^ col[p]
        faux |= s0 | s1
    return faux.to_bytes(n, "little")


def bcd(v):
    return v // 10 * 16 + v % 10


def fautes_secteurs(raw, lbas):
    """raw : secteurs de 2352 octets bout à bout, lbas : leurs LBA. Un calcul par colonne pour tout le lot."""
    n, out = len(lbas), []
    if n > 512:
        return [x for d in range(0, n, 512) for x in fautes_secteurs(raw[d * RAW:(d + 512) * RAW], lbas[d:d + 512])]
    col = [int.from_bytes(raw[c::RAW], "little") for c in range(RAW)]
    p, q = _syndromes(col, _P, n), _syndromes(col, _Q, n)
    r = [bytes(n)] * 4
    for col in range(2068):                       # 2064 octets puis l'EDC : le reste doit être nul
        i = _xor(r[0], raw[col::RAW])
        r = [_xor(i.translate(_CRC[0]), r[1]), _xor(i.translate(_CRC[1]), r[2]), _xor(i.translate(_CRC[2]), r[3]),
             i.translate(_CRC[3])]
    for k, lba in enumerate(lbas):
        s = raw[k * RAW:(k + 1) * RAW]
        f = lba + 150
        if s[:12] != b"\0" + b"\xff" * 10 + b"\0":
            out.append(f"LBA {lba} : synchro")
        if s[12:16] != bytes([bcd(f // 4500), bcd(f // 75 % 60), bcd(f % 75), 1]):
            out.append(f"LBA {lba} : en-tête MSF ou mode")
        if r[0][k] | r[1][k] | r[2][k] | r[3][k]:
            out.append(f"LBA {lba} : EDC")
        if any(s[2068:2076]):
            out.append(f"LBA {lba} : réserve non nulle")
        if p[k]:
            out.append(f"LBA {lba} : ECC P")
        if q[k]:
            out.append(f"LBA {lba} : ECC Q")
    return out


# ---- volumes ---------------------------------------------------------------------------------------------------
class Iso:
    """ISO9660 dont les étendues sont des LBA absolus. Classe de base : data(lba, n) ; base = LBA du secteur 0."""
    base = fin = 0

    def charger(self):
        self.pvd = self.data(self.base + 16)
        self.fautes, self.fichiers, self.reps = [], {}, {}
        if self.pvd[:7] != b"\x01CD001\x01" or self.data(self.base + 17)[:6] != b"\xffCD001":
            self.fautes.append("PVD ou terminateur absent")
            return self
        self.racine = self._double(self.pvd, 158, "racine"), self._double(self.pvd, 166, "racine")
        self._parcourir("/", *self.racine, self.racine[0])
        return self

    def _double(self, b, o, qui):
        v = mot(b, o)
        if v != struct.unpack_from(">I", b, o + 4)[0]:
            self.fautes.append(f"{qui} : les deux ordres d'octets diffèrent en +{o}")
        return v

    def _parcourir(self, chemin, lba, taille, parent):
        if len(self.reps) > 64 or not (self.base < lba and lba + secteurs(taille) <= self.fin):
            self.fautes.append(f"{chemin} : répertoire hors de la piste (LBA {lba})")
            return
        self.reps[chemin] = (lba, taille, parent)
        noms = []
        for k in range(secteurs(taille)):
            b, i = self.data(lba + k), 0
            while i < DATA and b[i]:
                n, nl = b[i], b[i + 32]
                if n < 33 + nl or i + n > DATA:
                    self.fautes.append(f"{chemin} : enregistrement cassé en {lba + k}+{i}")
                    return
                ident = bytes(b[i + 33:i + 33 + nl])
                x = self._double(b, i + 2, f"{chemin}{ident}")
                s = self._double(b, i + 10, f"{chemin}{ident}")
                rep = b[i + 25] & 2
                noms.append(ident)
                if ident in (b"\0", b"\1"):
                    if (x, len(noms)) != ((lba, 1) if ident == b"\0" else (parent, 2)):
                        self.fautes.append(f"{chemin} : entrée {ident} fausse")
                elif rep:
                    self._parcourir(chemin + ident.decode() + "/", x, s, lba)
                else:
                    self.fichiers[chemin + ident.decode().split(";")[0]] = (x, s)
                i += n

        def ordre(d):                             # ISO9660 9.3 : nom puis extension complétés par des espaces
            nom, _, ext = d.decode().split(";")[0].partition(".")
            return nom.ljust(31), ext.ljust(31)
        if noms[2:] != sorted(noms[2:], key=ordre) or len(set(noms)) != len(noms):
            self.fautes.append(f"{chemin} : noms mal triés ou en double")

    def lire(self, nom):
        lba, n = self.fichiers[nom]
        return self.data(lba, secteurs(n))[:n]

    def partages(self):
        """Ensembles de noms qui ont la même étendue."""
        par = {}
        for p, e in self.fichiers.items():
            par.setdefault(e, set()).add(p)
        return {frozenset(s) for s in par.values() if len(s) > 1}


class Cdi(Iso):
    """Disque de l'EP. Pistes : docs/dc/247 §2.1 (LBA, secteurs, position dans le fichier) ; secteurs Mode 2 de 2336."""
    base, fin = 105000, 359032
    PISTES = ((0, 93600, 0x558C0), (105000, 254032, 0xD130580))

    def __init__(self, chemin=CDI):
        with open(chemin, "rb") as f:
            self.mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        self.charger()

    def data(self, lba, n=1):
        for d, t, pos in self.PISTES:
            if d <= lba and lba + n <= d + t:
                o, m = pos + (lba - d) * 2336 + 8, self.mm
                return b"".join([m[i:i + DATA] for i in range(o, o + n * 2336, 2336)])
        raise ValueError(f"LBA {lba} hors des pistes du CDI")


class Gdi(Iso):
    """GDI : piste de données en LBA 45000. `secteurs_mutes` : copie en mémoire de secteurs modifiés (contre-épreuves)."""
    base = HD

    def __init__(self, dossier, nom=None):
        self.nom, self.dossier = nom, pathlib.Path(dossier)
        self.texte = (self.dossier / "disc.gdi").read_bytes()
        self.secteurs_mutes = {}
        with open(self.dossier / "track03.bin", "rb") as f:
            self.mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        self.fin = HD + len(self.mm) // RAW
        self.charger()

    def raw(self, lba):
        if not HD <= lba < self.fin:
            raise ValueError(f"LBA {lba} hors de la piste 3")
        o = (lba - HD) * RAW
        return self.secteurs_mutes.get(lba) or self.mm[o:o + RAW]

    def data(self, lba, n=1):
        if not (HD <= lba and lba + n <= self.fin):
            raise ValueError(f"LBA {lba} hors de la piste 3")
        if self.secteurs_mutes.keys() & set(range(lba, lba + n)):
            return b"".join([self.raw(x)[16:16 + DATA] for x in range(lba, lba + n)])
        o, m = (lba - HD) * RAW + 16, self.mm
        return b"".join([m[i:i + DATA] for i in range(o, o + n * RAW, RAW)])

    def muter(self, lba, pos, octets):
        """Nouvelle vue avec `octets` écrits en data[pos] du secteur lba (EDC/ECC non refaits)."""
        g = object.__new__(Gdi)
        g.__dict__.update(self.__dict__)
        s = bytearray(self.raw(lba))
        s[16 + pos:16 + pos + len(octets)] = octets
        g.secteurs_mutes = {**self.secteurs_mutes, lba: bytes(s)}
        return g.charger()

    def exe(self):
        """(exécutable décodé comme IWASHI.SEA, reste du fichier)."""
        j = self.lire("/DP_ADDRESS.JPN")
        return decoder(j[:TAILLE_EXE]), j[TAILLE_EXE:]


def decoder(b):
    n = len(b)
    return (int.from_bytes(b, "little") ^ int.from_bytes(struct.pack("<I", CLE) * (n // 4), "little")).to_bytes(n, "little")


cdi = functools.lru_cache(None)(Cdi)
gdi = functools.lru_cache(None)(lambda nom: Gdi(IMAGES[nom][0], nom))


def par_image(f):
    """test(self, g) devient une sous-épreuve par image gardée ; une image absente est sautée, jamais comptée juste."""
    @functools.wraps(f)
    def test(self):
        for nom, (d, _) in IMAGES.items():
            with self.subTest(image=nom):
                if not (d / "track03.bin").exists():
                    self.skipTest(f"absent : {d}")
                f(self, gdi(nom))
    return test


def chaine(b, a, base=BASE):
    """Chaîne C à l'adresse a de l'image b, ou None."""
    if not base <= a < base + len(b):
        return None
    z = b.find(b"\0", a - base, a - base + 200)
    s = b[a - base:z]
    return s.decode("ascii") if z >= 0 and s and all(32 <= c < 127 for c in s) else None


class Codes(unittest.TestCase):
    """Le vérificateur lui-même : un secteur réglementaire connu et chaque champ abîmé."""

    def test_crc16_et_secteur_nul(self):
        # secteur de zéros : EDC = reste de synchro + en-tête, calculé bit à bit selon ECMA-130 §14.3
        s = bytearray(b"\0" + b"\xff" * 10 + b"\0" + bytes([0, 2, 0, 1]) + bytes(DATA) + bytes(288))
        r = 0
        for c in s[:2064]:
            r ^= c
            for _ in range(8):
                r = (r >> 1) ^ (0xD8018001 if r & 1 else 0)
        struct.pack_into("<I", s, 2064, r)
        self.assertEqual([x.split(" : ")[1] for x in fautes_secteurs(bytes(s), [0])], ["ECC P", "ECC Q"])
