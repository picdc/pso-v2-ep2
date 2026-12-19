"""Image d'origine : pointeurs, vtables, tables de répartition, zone libre (lot B, famille 1).

Chaque contrôle est une fonction image -> liste d'écarts ; la contre-épreuve le relance sur une copie mutée."""
import bisect
import csv
import functools
import re
import struct
import unittest

from common import BASE, DECOMP, EXE, exe, functions, needs, u32

SYM = DECOMP / "symbols"
LO, HI = 0x8C000000, 0x8D000000
SUB_TABLE = 0x8C2F8E2C               # subcommand_handlers, parcourue par 8C037048 dispatch_subcommand
OPCODES = 0x8C3235C8                 # quest_opcode_table : 512 x {décodeur, gestionnaire}
PTMF = 0x8C2F307C                    # protocol_command_ptmf_init : 61 pointeurs de membres {0, -1, f}
FREE = (0x8C296D00, 0x8C299674)      # zone libre laissée aux patchs (decomp/docs/arch/40-patch-sh4.md §1.3)
OP_NAMES = {0x7D: "npc_spawn_all"}   # exception : ce gestionnaire est une fonction générale, pas nommée qop_7D
VT_BSS = 0x8C58DB20                  # exception : ligne de vtables.csv dans le .bss, rien à lire dans l'image


def rows(name):
    with open(SYM / name, newline="") as f:
        return list(csv.DictReader(x for x in f if not x.startswith("#")))


@functools.lru_cache(None)
def starts():
    return sorted(functions())


def owner(a):
    """Début de la fonction qui contient a (jusqu'au début suivant : functions.csv ne compte pas les pools)."""
    return starts()[bisect.bisect_right(starts(), a) - 1]


def u16(img, a):
    return struct.unpack_from("<H", img, a - BASE)[0]


def pool_load(img, pc):
    """Valeur lue par un mov.l @(disp,PC),Rn en pc, sinon None."""
    w = u16(img, pc)
    return u32((pc & ~3) + 4 + (w & 0xFF) * 4, img) if w >> 12 == 0xD else None


@functools.lru_cache(None)
def pointer_rows():
    return [(int(r["address"], 16), int(r["words"]), r["class"], r["source"],
             int(r["value"], 16) if r["value"] else None) for r in rows("pointers.csv")]


def check_pointers(img):
    """La table couvre exactement les mots alignés de l'image qui tombent dans 8C000000..8D000000."""
    bad, seen = [], set()
    for a, n, _c, _s, v in pointer_rows():
        for k in range(n):
            x = a + 4 * k
            if x in seen:
                bad.append((x, "compté deux fois"))
            seen.add(x)
            w = u32(x, img)
            if not LO <= w < HI:
                bad.append((x, f"{w:08X} n'est plus une adresse"))
            if n == 1 and v is not None and w != v:
                bad.append((x, f"{w:08X}, attendu {v:08X}"))
    words = struct.unpack(f"<{len(img) // 4}I", img)
    bad += [(BASE + 4 * i, "adresse absente de pointers.csv") for i, w in enumerate(words)
            if LO <= w < HI and BASE + 4 * i not in seen]
    return bad


def check_vtables(img):
    bad = []
    for r in rows("vtables.csv"):
        v, n = int(r["vtable"], 16), int(r["n_methods"])
        if v == VT_BSS:
            continue
        if u32(v, img) or u32(v + 4, img):       # deux mots nuls d'en-tête (jeu compilé sans RTTI)
            bad.append((v, "en-tête non nul"))
        bad += [(v, f"slot {k}") for k in range(n) if u32(v + 8 + 4 * k, img) not in functions()]
        # les constructeurs et destructeurs listés chargent bien l'adresse de cette vtable
        bad += [(v, f"installée par {x}") for x in r["installers"].split() if pool_load(img, int(x, 16)) != v]
    return bad


def check_jump_tables(img):
    """Chaque cas est la cible annoncée et reste dans la fonction qui saute."""
    bad = []
    for r in rows("jump-tables.csv"):
        jump, table = int(r["jump"], 16), int(r["table"], 16)
        want = [int(x, 16) for x in r["targets"].split()]
        if len(want) != int(r["entries"]):
            bad.append((table, "nombre d'entrées"))
        for k, t in enumerate(want):
            if r["format"] == "word":
                got = u32(table + 4 * k, img)
            else:                                # demi-mot relatif : braf ajoute à l'adresse du saut + 4
                got = jump + 4 + struct.unpack_from("<h", img, table + 2 * k - BASE)[0]
            if got != t or owner(got) != owner(jump):
                bad.append((table, f"cas {k} : {got:08X}"))
    return bad


def subcommands(img):
    out, a = [], SUB_TABLE
    while u16(img, a):
        out.append(struct.unpack_from("<HHI", img, a - BASE))
        a += 8
    return out


def check_subcommands(img):
    """Numéros uniques ; drapeaux = bits salon 1, ville 2, zones 4 ; traitant nommé d'après son numéro."""
    t, bad = subcommands(img), []
    if len(t) != 146 or len({s for s, _f, _h in t}) != 146:
        bad.append(f"{len(t)} entrées")
    for s, f, h in t:
        name = functions().get(h, ("?",))[0]
        if not f or f & ~7 or not re.match(rf"sub6x{s:02X}_handler", name):
            bad.append(f"6x{s:02X} : drapeaux {f:04X}, {h:08X} {name}")
    return bad


def check_opcodes(img):
    """Décodeur et gestionnaire vont par paire ; le nom du gestionnaire porte l'opcode (F8xx à partir de 0x100)."""
    bad, n = [], 0
    for i in range(512):
        d, h = u32(OPCODES + 8 * i, img), u32(OPCODES + 8 * i + 4, img)
        if not d and not h:
            continue
        n += 1
        dn, hn = functions().get(d, ("?",))[0], functions().get(h, ("?",))[0]
        want = OP_NAMES.get(i) or (f"qop_{i:02X}_" if i < 0x100 else f"qop_F8{i - 0x100:02X}_")
        if not dn.startswith("qop_getargs_") or not hn.startswith(want):
            bad.append(f"{i:03X} : {d:08X} {dn}, {h:08X} {hn}")
    return bad + ([] if n == 369 else [f"{n} opcodes servis"])


def check_commands(img):
    bad = []
    for i in range(61):
        off, vt, f = struct.unpack_from("<iiI", img, PTMF + 12 * i - BASE)
        if (off, vt) != (0, -1) or f not in functions():
            bad.append((i, off, vt, hex(f)))
    return bad


def check_free_zone(img):
    bad = ["octets non nuls"] if any(img[FREE[0] - BASE:FREE[1] - BASE]) else []
    for shift in (0, 2):                         # un pointeur de donnée empaquetée peut n'être aligné que sur 2
        n = (len(img) - shift) // 4
        bad += [f"{BASE + shift + 4 * i:08X} pointe vers {w:08X}"
                for i, w in enumerate(struct.unpack_from(f"<{n}I", img, shift)) if FREE[0] <= w < FREE[1]]
    return bad


@needs(EXE, SYM / "pointers.csv", SYM / "vtables.csv", SYM / "jump-tables.csv")
class ImageOrigine(unittest.TestCase):
    def clean(self, check):
        self.assertEqual(check(exe())[:5], [])

    def test_pointeurs(self):
        self.assertEqual(sum(n for _a, n, *_x in pointer_rows()), 136185)     # decomp/docs/252-pointeurs-1.md §1.3
        self.clean(check_pointers)

    def test_vtables(self):
        self.assertEqual(len(rows("vtables.csv")), 1147)
        self.assertGreaterEqual(VT_BSS, BASE + len(exe()))                     # l'exception est bien hors de l'image
        self.clean(check_vtables)

    def test_tables_de_saut(self):
        self.clean(check_jump_tables)

    def test_sous_commandes(self):
        self.clean(check_subcommands)

    def test_opcodes(self):
        self.clean(check_opcodes)

    def test_commandes_reseau(self):
        self.clean(check_commands)

    def test_zone_libre(self):
        self.clean(check_free_zone)


@needs(EXE, SYM / "pointers.csv")
class Mutations(unittest.TestCase):
    """Un seul mot (ou octet) changé dans une copie : le contrôle concerné doit le voir."""

    def seen(self, check, addr, value, fmt="<I"):
        img = bytearray(exe())
        struct.pack_into(fmt, img, addr - BASE, value)
        self.assertTrue(check(bytes(img)), f"{addr:08X} = {value:X} non vu par {check.__name__}")

    def test_pointeurs(self):
        self.seen(check_pointers, 0x8C01002C, 0x8C34D78C)            # mot d'entrée, 4 octets plus loin
        self.seen(check_pointers, 0x8C0100B0, 0)                     # dans une suite de relocations
        self.seen(check_pointers, FREE[0] + 8, 0x8C010000)           # pointeur apparu

    def test_vtables(self):
        self.seen(check_vtables, 0x8C26D0EC, 0x8C03F71A)             # TAdTitleMenu render, au milieu d'une fonction
        self.seen(check_vtables, 0x8C26C3F4, 1)                      # en-tête
        self.seen(check_vtables, 0x8C010304, 0x0009, "<H")           # constructeur qui n'installe plus sa vtable

    def test_tables_de_saut(self):
        self.seen(check_jump_tables, 0x8C015754, 0x8C0157B8)         # mauvais cas, même fonction
        self.seen(check_jump_tables, 0x8C201210, 0x7FFE, "<h")       # demi-mot relatif

    def test_sous_commandes(self):
        self.seen(check_subcommands, 0x8C2F91F0, 0x8C1A7614)         # 6x75 -> une autre vraie fonction
        self.seen(check_subcommands, SUB_TABLE + 8, 0, "<H")         # table coupée

    def test_opcodes(self):
        self.seen(check_opcodes, OPCODES + 4, u32(OPCODES + 12))     # nop -> gestionnaire de ret
        self.seen(check_opcodes, OPCODES, 0)                         # décodeur perdu

    def test_commandes_reseau(self):
        self.seen(check_commands, PTMF + 4, 0)                       # -1 : fonction non virtuelle

    def test_zone_libre(self):
        self.seen(check_free_zone, FREE[1] - 1, 1, "<B")
        self.seen(check_free_zone, 0x8C34D78E, 0x8C296E00)           # pointeur aligné sur 2 seulement
