"""Lecteurs des fichiers de données de PSO Ver.2 (phase 158, lot A), et provenance des fichiers lus.

Les lecteurs prennent des octets : ils servent aussi à des quêtes ou à des zones nouvelles. Aucun import des
outils testés, sauf cdi_iso pour ouvrir le CDI ; la provenance est recoupée avec l'extraction de la phase 141.
Variable PSO_DISC : dossier « PSO » d'un autre jeu de fichiers V2, lu à la place du CDI."""
import functools
import math
import os
import pathlib
import struct
import unittest

from common import CDI, DECOMP, EXE, exe, needs, tool

BASE = 0x8C010000
DISC = os.environ.get("PSO_DISC")
P141 = DECOMP.parent / "scratch" / "p141" / "formats" / "dc" / "PSO"
SOURCE = pathlib.Path(DISC) if DISC else CDI


class Defaut(Exception):
    """Fichier illisible : structure fausse."""


# ---------------------------------------------------------------------------------------------
# Accès au disque
# ---------------------------------------------------------------------------------------------


class Disque:
    """Fichiers du dossier /PSO, par chemin relatif en majuscules (« SET/MAP_BOSS01E.DAT »)."""

    def __init__(self, racine=None):
        self.racine = racine and pathlib.Path(racine)
        if self.racine:
            self.noms = {str(p.relative_to(self.racine)).upper(): p for p in self.racine.rglob("*") if p.is_file()}
        else:
            self.iso = tool("cdi_iso").CdiIso(str(CDI))
            self.noms = {p[5:].upper(): p for p in self.iso.files if p.upper().startswith("/PSO/")}
        self.cache = {}

    def __contains__(self, nom):
        return nom.upper() in self.noms

    def lire(self, nom):
        nom = nom.upper()
        if nom not in self.cache:
            if nom not in self.noms:
                raise Defaut(f"fichier {nom} absent du disque")
            p = self.noms[nom]
            self.cache[nom] = p.read_bytes() if self.racine else self.iso.read_file(p)
        return self.cache[nom]


@functools.lru_cache(None)
def disque():
    return Disque(DISC)


# ---------------------------------------------------------------------------------------------
# Image du jeu
# ---------------------------------------------------------------------------------------------


# Le CDI est celui de l'Enhancement Pack : son chargeur corrige la table des cartes Ultimate et range la fin en
# mémoire basse, hors de l'exécutable (lu dans pso-ram.bin ; contrôlé par BasseMemoire).
BAS_A = 0x8C008150
BAS = (b"".join(struct.pack("<2I", 0x8C330700, 0x8C33070F + 0x12 * k) for k in range(5))
       + b"map_acave01_05\0map_acave03_05\0map_amachine01_05\0map_amachine02_05\0")


def mot(a, image=None):
    if BAS_A <= a < BAS_A + len(BAS):
        return struct.unpack_from("<I", BAS, a - BAS_A)[0]
    return struct.unpack_from("<I", exe() if image is None else image, a - BASE)[0]


def chaine(a, image=None):
    if BAS_A <= a < BAS_A + len(BAS):
        return BAS[a - BAS_A:BAS.index(0, a - BAS_A)].decode("ascii")
    d = exe() if image is None else image
    return d[a - BASE:d.index(0, a - BASE)].decode("ascii")


@functools.lru_cache(None)
def table_creation(table, zone):
    """{type: (fabrique, distance, drapeaux)} ; CreationEntry de 0x10 octets, fin sur un type de 16 bits bas
    0xFFFF (object_create_table_find 8C09E1A8, enemy_create_table_find 8C09E350)."""
    a, r = mot(table + 4 * zone), {}
    while a:
        t, f, d, fl = struct.unpack_from("<2IfI", exe(), a - BASE)
        if t & 0xFFFF == 0xFFFF:
            break
        r.setdefault(t & 0xFFFF, (f, d, fl))            # le jeu s'arrête à la première entrée trouvée
        a += 0x10
    return r


OBJETS, ENNEMIS = 0x8C2F7920, 0x8C2FA308                 # object_create_tables, enemy_create_tables


# ---------------------------------------------------------------------------------------------
# Conteneurs
# ---------------------------------------------------------------------------------------------


def prs(src):
    """Décompresse un bloc PRS."""
    out, i, bits, nb = bytearray(), 0, 0, 0

    def bit():
        nonlocal i, bits, nb
        if not nb:
            bits, nb = src[i], 8
            i += 1
        b = bits & 1
        bits >>= 1
        nb -= 1
        return b
    try:
        while True:
            if bit():
                out.append(src[i])
                i += 1
                continue
            if bit():
                w = src[i] | src[i + 1] << 8
                i += 2
                if not w:
                    return bytes(out)
                off, n = (w >> 3) - 0x2000, w & 7
                if n:
                    n += 2
                else:
                    n = src[i] + 1
                    i += 1
            else:
                n = bit() << 1
                n = (n | bit()) + 2
                off = src[i] - 0x100
                i += 1
            if len(out) + off < 0:
                raise Defaut("PRS : recopie avant le début")
            for _ in range(n):
                out.append(out[off])
    except IndexError:
        raise Defaut("PRS : fin de bloc absente") from None


def rel(d):
    """(racine, adresses relogées) d'un .rel ; pied de 0x20 octets (load_rel_file 8C105264)."""
    if len(d) < 0x20:
        raise Defaut("REL : pied absent")
    pos, n, _, _, racine = struct.unpack_from("<5I", d, len(d) - 0x20)
    if pos + 2 * n > len(d) or racine + 4 > len(d):
        raise Defaut("REL : pied hors du fichier")
    a, r = 0, set()
    for e in struct.unpack_from(f"<{n}H", d, pos):
        a += 4 * e
        if a + 4 > pos:
            raise Defaut(f"REL : relocation {a:#x} hors des données")
        r.add(a)
    return racine, r


def afs(d):
    """Fichiers d'une archive AFS."""
    if d[:4] != b"AFS\0":
        raise Defaut("AFS : marque absente")
    n = struct.unpack_from("<I", d, 4)[0]
    r = []
    for k in range(n):
        o, s = struct.unpack_from("<2I", d, 8 + 8 * k)
        if o + s > len(d):
            raise Defaut(f"AFS : fichier {k} hors de l'archive")
        r.append(d[o:o + s])
    return r


def gsl(d):
    """{nom: octets} d'une archive GSL : entrées de 0x30 octets {nom 0x20, secteur, taille}, secteurs de 0x800."""
    r, p = {}, 0
    while d[p]:
        nom = d[p:p + 0x20].split(b"\0")[0].decode("latin1")
        o, n = struct.unpack_from("<2I", d, p + 0x20)
        if o * 0x800 + n > len(d):
            raise Defaut(f"GSL : {nom} hors de l'archive")
        r[nom] = d[o * 0x800:o * 0x800 + n]
        p += 0x30
    return r


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------


class Objet:
    """MapObjectSetEntry, 0x44 octets."""
    TAILLE = 0x44

    def __init__(self, d, o, rang):
        self.rang = rang
        self.type, self.drapeaux = struct.unpack_from("<2H", d, o)
        self.groupe, self.salle = struct.unpack_from("<2h", d, o + 0xA)
        self.pos = struct.unpack_from("<3f", d, o + 0x10)
        self.angles = struct.unpack_from("<3i", d, o + 0x1C)
        self.p123 = struct.unpack_from("<3f", d, o + 0x28)
        self.p456 = struct.unpack_from("<3i", d, o + 0x34)


class Ennemi:
    """MapEnemySetEntry, 0x48 octets."""
    TAILLE = 0x48

    def __init__(self, d, o, rang):
        self.rang = rang
        self.type, self.drapeaux, _, self.enfants, self.etage, _, self.salle, self.vague = \
            struct.unpack_from("<2H2hH3h", d, o)
        self.pos = struct.unpack_from("<3f", d, o + 0x14)
        self.angles = struct.unpack_from("<3i", d, o + 0x20)
        self.p = struct.unpack_from("<5f2h", d, o + 0x2C)


def entrees(d, cls):
    if len(d) % cls.TAILLE:
        raise Defaut(f"{len(d)} octets : pas un multiple de {cls.TAILLE:#x}")
    return [cls(d, o, o // cls.TAILLE) for o in range(0, len(d), cls.TAILLE)]


# set_evt_script : table 8C3255A0 de 16 paires {décodeur, traitant} ; format donné par le décodeur
EVT_TABLE = 0x8C3255A0
EVT_FORMATS = {0x8C187CAC: "", 0x8C187CC0: "<H", 0x8C187D0C: "<2H", 0x8C187D7C: "<I"}
EVT_OBJETS, EVT_VAGUE, EVT_POSE, EVT_EFFACE, EVT_SUITE, EVT_VAGUE_STOP = range(8, 14)


def evt_formats():
    r = {}
    for op in range(16):
        dec, f = mot(EVT_TABLE + 8 * op), mot(EVT_TABLE + 8 * op + 4)
        if f:
            r[op] = EVT_FORMATS[dec]
    return r


class Evenement:
    def __init__(self, d, o, prog, formats):
        self.id, self.drapeaux, self.type, self.salle, self.vague, self.delai, pos = \
            struct.unpack_from("<IHhhhiI", d, o)
        self.actions = []
        a = prog + pos
        while True:
            if a >= len(d):
                raise Defaut(f"événement {self.id} : script sans fin")
            op = d[a]
            if op not in formats:
                raise Defaut(f"événement {self.id} : opcode {op:#x} sans traitant")
            n = struct.calcsize(formats[op])
            if a + 1 + n > len(d):
                raise Defaut(f"événement {self.id} : script coupé")
            self.actions.append((op,) + struct.unpack_from(formats[op], d, a + 1))
            a += 1 + n
            if op == 1:                                  # set_evt_script_op_end 8C187DC8
                return


def evenements(d):
    """Fichier .evt : +0 début des scripts, +8 nombre, entrées de 0x14 octets dès +0x10
    (set_event_trigger 8C187390, TSetEvtDestroy_ctor 8C1879D4)."""
    if len(d) < 0x10:
        raise Defaut("evt : en-tête coupé")
    prog, _, n, _ = struct.unpack_from("<4I", d, 0)
    if 0x10 + 0x14 * n > prog or prog > len(d):
        raise Defaut("evt : table des événements hors du fichier")
    f = evt_formats()
    return [Evenement(d, 0x10 + 0x14 * k, prog, f) for k in range(n)]


class Jeu:
    """Un jeu de placements : une zone d'une partie, ou un étage d'une quête."""

    def __init__(self, nom, zone, o=b"", e=b"", evt=b"", cartes=()):
        self.nom, self.zone, self.cartes = nom, zone, tuple(cartes)
        self.objets, self.ennemis = entrees(o, Objet), entrees(e, Ennemi)
        self.evts = evenements(evt) if evt else []


def donnees_set(d):
    """SetDataTable*.rel : [zone][variante][fichier] = (nom objets, nom ennemis, nom d.dat).
    Lu comme load_object_set_file 8C186734 : mots à +0 (objets) et +4 (ennemis, événements) ;
    map_d_dat_sets_load 8C09D8D8 : +8 de la première entrée."""
    racine, rl = rel(d)
    z = struct.unpack_from("<I", d, racine)[0]

    def ptr(a):
        v = struct.unpack_from("<I", d, a)[0]
        if v and a not in rl:
            raise Defaut(f"SetDataTable : {a:#x} n'est pas relogé")
        return v if a in rl else None

    def nom(a):
        p = ptr(a)
        return None if p is None else d[p:d.index(0, p)].decode("ascii")
    r = []
    for k in range(0x12):                                # 18 zones : le fichier ne dit pas leur nombre
        v, nv = ptr(z + 8 * k), struct.unpack_from("<I", d, z + 8 * k + 4)[0]
        zone = []
        for j in range(nv if v is not None else 0):
            f, nf = ptr(v + 8 * j), struct.unpack_from("<I", d, v + 8 * j + 4)[0]
            zone.append([tuple(nom(f + 12 * i + 4 * c) for c in range(3)) for i in range(nf if f is not None else 0)])
        r.append(zone)
    return r


# ---------------------------------------------------------------------------------------------
# Cartes
# ---------------------------------------------------------------------------------------------

CARTES_NORMAL, CARTES_ULTIME = 0x8C32FCB8, 0x8C32FEB8    # map_variations_normal, _ultimate


def noms_cartes(table, zone):
    """Noms (variante) des cartes d'une zone : liste {paires, nombre}, paire {base, variante}."""
    p, n = mot(table + 8 * zone), mot(table + 8 * zone + 4)
    return [chaine(mot(p + 8 * k + 4)) for k in range(n)] if p else []


def salles(d):
    """{id: (x, y, z, rx, ry, rz)} d'un n.rel (find_map_block_by_id 8C0329D8 : blocs de 0x3C)."""
    racine, _ = rel(d)
    n, p = struct.unpack_from("<h", d, racine)[0], struct.unpack_from("<I", d, racine + 8)[0]
    r = {}
    for k in range(n):
        b = struct.unpack_from("<i3f3i", d, p + 0x3C * k)
        r.setdefault(b[0], b[1:])                        # le jeu prend le premier bloc
    return r


def vers_monde(salle, p):
    """set_entry_to_world_coords 8C09DF94 : T · Rz · Rx · Ry appliqué au point."""
    x, y, z = p
    tx, ty, tz, rx, ry, rz = salle
    u = 2 * math.pi / 65536
    c, s = math.cos(ry * u), math.sin(ry * u)
    x, z = c * x + s * z, -s * x + c * z
    c, s = math.cos(rx * u), math.sin(rx * u)
    y, z = c * y - s * z, s * y + c * z
    c, s = math.cos(rz * u), math.sin(rz * u)
    x, y = c * x - s * y, s * x + c * y
    return x + tx, y + ty, z + tz


class Sol:
    """Triangles d'un c.rel ; sous(x, y, z) fait le test de csn_under_test_cell_polys 8C011B94."""
    PAS = 64.0

    def __init__(self, d):
        racine, _ = rel(d)
        c = struct.unpack_from("<I", d, racine)[0]
        self.grille, self.n = {}, 0
        while True:
            if c + 0x18 > len(d):
                raise Defaut("c.rel : liste de cellules sans fin")
            m = struct.unpack_from("<I", d, c)[0]
            if not m:
                break
            n, p = struct.unpack_from("<2I", d, m)
            for k in range(n):
                f = struct.unpack_from("<16fI", d, p + 0x44 * k)
                self.n += 1
                if f[10] < 1e-7:                         # mur ou plafond : jamais un sol
                    continue
                g = self.PAS
                for i in range(int(min(f[0:9:3]) // g), int(max(f[0:9:3]) // g) + 1):
                    for j in range(int(min(f[2:9:3]) // g), int(max(f[2:9:3]) // g) + 1):
                        self.grille.setdefault((i, j), []).append(f)
            c += 0x18

    def sous(self, x, y, z, masque=0x15, marge=0.0):
        """Hauteur du sol sous le point, ou None. masque 0x15 : entités (entity_find_floor 8C052350)."""
        mieux = None
        for f in self.grille.get((int(x // self.PAS), int(z // self.PAS)), ()):
            if not f[16] & masque:
                continue
            ax, az, bx, bz, cx, cz = f[0] - x, f[2] - z, f[3] - x, f[5] - z, f[6] - x, f[8] - z
            if az * bx - ax * bz < -marge or bz * cx - bx * cz < -marge or cz * ax - cx * az < -marge:
                continue
            h = f[1] + (f[9] * ax + f[11] * az) / f[10]
            if h <= y and (mieux is None or h > mieux):
                mieux = h
        return mieux


# ---------------------------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------------------------


@unittest.skipIf(DISC, "PSO_DISC : autre jeu de fichiers")
@needs(CDI, P141)
class Provenance(unittest.TestCase):
    def test_extraction_egale_au_cdi(self):
        """Les fichiers de données extraits en phase 141 sont ceux du CDI, à l'octet."""
        d, e = disque(), Disque(P141)
        noms = [n for n in e.noms if n.endswith((".DAT", ".EVT", ".REL", ".BIN", ".PRS", ".PR2", ".PR3"))
                or n.startswith("ITEM")]
        self.assertGreater(len(noms), 500)
        self.assertEqual([n for n in noms if n not in d or d.lire(n) != e.lire(n)], [])


@needs(EXE)
class Lecteurs(unittest.TestCase):
    def test_prs_coupe(self):
        self.assertEqual(prs(bytes([0b00000101, 0x41]) + b"\0\0"), b"A")
        with self.assertRaises(Defaut):
            prs(bytes([0xFF, 1, 2]))

    def test_opcodes_evenements(self):
        """Opcodes de script d'événement remplis dans l'image : 0, 1 et 8 à 13."""
        self.assertEqual(sorted(evt_formats()), [0, 1, 8, 9, 10, 11, 12, 13])


DUMP = DECOMP / "dumps" / "pso-ram.bin"                  # code vierge de l'EP en mémoire


@needs(EXE, DUMP)
class BasseMemoire(unittest.TestCase):
    def test_cartes_ultimate_de_l_ep(self):
        """Les octets de BAS sont ceux que l'EP place en mémoire, et la table des cartes Ultimate y mène."""
        with open(DUMP, "rb") as f:
            f.seek(BAS_A - 0x8C000000)
            self.assertEqual(f.read(len(BAS)), BAS)
        self.assertIn(BAS_A, [mot(CARTES_ULTIME + 8 * z) for z in range(18)])
