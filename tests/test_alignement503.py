"""Phase 503 (docs/dc/649-garde-fous-alignement.md) : garde-fous contre les accès mal alignés, qui figent une vraie Dreamcast.

Liaison (données de l'extension alignées sur 4), accesseurs octet par octet, contrôle des données converties, décalages écrits dans
les structures de ext/, filet à l'exécution (option --filet-alignement, absent par défaut)."""
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

from common import DECOMP, REPO, tool
from test_code_machine import needs_build

sys.path.insert(0, str(REPO / "tools"))
from convert import alignement, rel  # noqa: E402

EXE = DECOMP / "build" / "disc" / "dp_address.dec"
TABLES = """// @flags -O4
extern "C" {
extern const unsigned char essai503_a[7] = { 1, 2, 3, 4, 5, 6, 7 };
extern const unsigned char essai503_b[9] = { 1, 2, 3, 4, 5, 6, 7, 8, 9 };
unsigned char essai503_c[3] = { 1, 2, 3 };
unsigned char essai503_d[5];
long essai503_lire(void) { return *(const long *)essai503_b + essai503_a[1] + essai503_c[0] + essai503_d[0]; }
}
"""


def compiler(x, d, texte=None, source=None):
    """Objet mwshc d'une source, converti par extension.object_to_asm."""
    d = pathlib.Path(d)
    if texte is not None:
        source = d / "essai.cpp"
        source.write_text(texte)
    mwc = x.load_module("make_patch").load_mwc()
    (d / "obj").mkdir()
    mwc.compile_source(pathlib.Path(source), [], str(d / "obj"))
    return (d / "obj" / "out.o").read_bytes()


class Liaison(unittest.TestCase):
    @needs_build
    def test_tables_d_octets_alignees(self):
        """mwshc aligne un tableau d'octets sur 1 ; l'outil le met sur 4, et le lien le place à un multiple de 4."""
        x = tool("extension")
        with tempfile.TemporaryDirectory() as d:
            raw = compiler(x, d, TABLES)
            secs, _syms, _rels = x.elf_read(raw)
            self.assertIn(1, [s["align"] for s in secs if s["flags"] & 2 and not s["flags"] & 4],
                          "mwshc n'aligne plus les octets sur 1 : l'essai ne prouve rien")
            x.DATA_LABELS.clear()
            t, glob, _u = x.object_to_asm(raw, "t")
            for nom in ("_essai503_a", "_essai503_b", "_essai503_c", "_essai503_d"):
                self.assertIn(nom, x.DATA_LABELS)
            self.assertNotIn("_essai503_lire", x.DATA_LABELS)
            d = pathlib.Path(d)
            (d / "a.s").write_text(t)
            subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "a.o", d / "a.s"], check=True)
            # 0x8CF80001 : une base impaire, pour que le premier symbole de données ne tombe pas juste par hasard
            (d / "a.ld").write_text("SECTIONS { . = 0x8CF80001; .ext : { *(.text.*) *(.rodata.*) *(.data.*) *(.bss.*) } }\n")
            subprocess.run(["sh-elf-ld", "-EL", "-T", d / "a.ld", "-o", d / "a.elf", d / "a.o"], check=True, capture_output=True)
            nm = {l.split()[2]: int(l.split()[0], 16) for l in
                  subprocess.run(["sh-elf-nm", d / "a.elf"], check=True, capture_output=True, text=True).stdout.splitlines()}
        self.assertEqual(x.misaligned_data(nm), [])
        self.assertEqual([nm[n] % 4 for n in ("_essai503_a", "_essai503_b", "_essai503_c", "_essai503_d")], [0, 0, 0, 0])

    def test_refus(self):
        x = tool("extension")
        x.DATA_LABELS.clear()
        x.DATA_LABELS.update({"_a", "_b"})
        nm = {"_a": 0x8CF80010, "_b": 0x8CF80016, "_code": 0x8CF80002}
        self.assertEqual(x.misaligned_data(nm, 0x8CF80000, 0x8CF90000), [(0x8CF80016, "_b")])
        self.assertEqual(x.misaligned_data(nm, 0x8CF80000, 0x8CF80014), [])
        x.refuse_misaligned("essai", [])
        with self.assertRaises(SystemExit) as e:
            x.refuse_misaligned("essai", [(0x8CF80016, "_b")])
        self.assertIn("_b 8CF80016", str(e.exception))

    def test_branche_dans_l_outil(self):
        src = (REPO / "tools" / "dc" / "extension.py").read_text(encoding="utf-8")
        self.assertIn('refuse_misaligned("extension", misaligned_data(nm, base, ext_end))', src)
        self.assertIn('refuse_misaligned(f"module {name}", misaligned_data(mnm, at, at + 0x1000000))', src)


class Accesseurs(unittest.TestCase):
    @needs_build
    def test_octet_par_octet(self):
        """ext_rd16, ext_rd32, ext_wr16, ext_wr32 ne touchent la mémoire que par octets."""
        x = tool("extension")
        with tempfile.TemporaryDirectory() as d:
            raw = compiler(x, d, source=REPO / "ext" / "octets503" / "octets503.cpp")
            _t, glob, undef = x.object_to_asm(raw, "t")
            o = pathlib.Path(d) / "o.o"
            o.write_bytes(raw)
            dis = subprocess.run(["sh-elf-objdump", "-d", o], check=True, capture_output=True, text=True).stdout
        self.assertEqual(sorted(glob), ["_ext_rd16", "_ext_rd32", "_ext_wr16", "_ext_wr32"])
        self.assertEqual(undef, set())
        acces = sorted({l.split("\t")[2] for l in dis.splitlines() if l.count("\t") >= 3 and "@" in l})
        self.assertEqual(acces, ["mov.b"])

    def test_dans_l_image_commune(self):
        src = (REPO / "tools" / "dc" / "image260.py").read_text(encoding="utf-8")
        self.assertIn('zone154.INCLUDES.append(EP2 / "ext" / "octets503" / "core.json")', src)


def njcm(corps):
    return b"NJCM" + struct.pack("<I", len(corps)) + corps


def noeud(modele=0, fils=0, frere=0):
    return struct.pack("<II", 0, modele) + bytes(0x24) + struct.pack("<II", fils, frere)


class Donnees(unittest.TestCase):
    def natures(self, d, rel_aussi=False):
        return [n for _p, n in alignement.structure(d, rel_aussi)[1]]

    def test_arbre(self):
        modele = struct.pack("<II", 0x60, 0x70) + bytes(0x18)              # sommets, polygones
        juste = noeud(0x34, 0x54) + modele + noeud() + bytes(0x80)
        self.assertEqual(self.natures(njcm(juste)), [])
        self.assertEqual(self.natures(njcm(noeud(0, 0x36) + bytes(0x80))), ["nœud"])
        self.assertEqual(self.natures(njcm(noeud(0x36) + bytes(0x80))), ["modèle"])
        self.assertEqual(self.natures(njcm(noeud(0x34) + struct.pack("<II", 0x62, 0x70) + bytes(0x80))), ["sommets"])
        self.assertEqual(self.natures(njcm(noeud(0x34) + struct.pack("<II", 0x60, 0x71) + bytes(0x80))), ["polygones"])

    def test_noeud_saute_en_silence_avant(self):
        """Phase 501 : _arbre sautait un nœud mal aligné sans rien dire ; c'est maintenant une faute."""
        autres = []
        alignement._arbre(noeud(0, 0x36) + bytes(0x80), 0, autres)
        self.assertEqual(autres, [(0x36, "nœud")])

    def test_mouvement(self):
        def nmdm(table, cles):
            corps = struct.pack("<IIHH", table, 10, 0x3, 2) + bytes(20) + struct.pack("<4I", cles, 0, 1, 0)
            return b"NMDM" + struct.pack("<I", len(corps)) + corps
        self.assertEqual(self.natures(nmdm(0x20, 0x0C)), [])
        self.assertEqual(self.natures(nmdm(0x20, 0x0E)), ["clés de mouvement"])
        self.assertEqual(self.natures(nmdm(0x1E, 0x0C)), ["table de mouvement"])

    def test_rel(self):
        def fichier(cible, texte=b""):
            corps = struct.pack("<I", cible) + bytes(12) + texte.ljust(16, b"\0")
            return rel.build(corps, [0], 0, False)
        self.assertEqual(alignement.structure(fichier(0x10), True)[1:], ([], 0))
        self.assertEqual(self.natures(fichier(0x0D), True), ["pointeur de .rel impair"])
        self.assertEqual(alignement.structure(fichier(0x0E), True)[1:], ([], 0))        # pair : table de 16 bits, comme sur le disque
        self.assertEqual(alignement.structure(fichier(0x11, b"\0texture_01"), True)[1:], ([], 1))   # nom : noté, pas une faute

    def test_materiaux_inchanges(self):
        """Le contrôle de la phase 484 rend toujours (matériaux, fautes)."""
        self.assertEqual(alignement.fautes(b"rien"), (0, []))


class Decalages(unittest.TestCase):
    FAUX = ("struct Essai {\n    const char *name;       // +0x000\n    unsigned short flags;   // +0x004\n"
            "    char _pad_0006[0x1C - 0x06];\n    void **vt;              // +0x018\n    short a, _1, b;         // +0x1C, +0x20\n};\n")

    def test_releve(self):
        d = tool("decalages503")
        self.assertEqual(d.releve(self.FAUX), [("Essai", "name", 0), ("Essai", "flags", 4), ("Essai", "_pad_0006", 6),
                                               ("Essai", "vt", 0x18), ("Essai", "a", 0x1C), ("Essai", "b", 0x20)])
        self.assertEqual(d.releve("struct G { long a; // GC +0x10\n long b; // 0x14\n};\n"), [])

    def test_ecart_vu(self):
        d = tool("decalages503")
        if not d.disponible():
            self.skipTest("g++ -m32 absent")
        with tempfile.TemporaryDirectory() as t:
            e = pathlib.Path(t) / "essai" / "include"
            e.mkdir(parents=True)
            (e / "essai.h").write_text(self.FAUX)
            total, ecarts, illisibles = d.controler(pathlib.Path(t))
        self.assertEqual((total, illisibles), (6, []))
        self.assertEqual([(s, c, o) for _f, s, c, o in ecarts], [("Essai", "vt", 0x18), ("Essai", "a", 0x1C), ("Essai", "b", 0x20)])

    def test_ext(self):
        """Tous les décalages écrits dans ext/ sont ceux que le compilateur calcule."""
        d = tool("decalages503")
        if not d.disponible():
            self.skipTest("g++ -m32 absent")
        total, ecarts, illisibles = d.controler()
        self.assertEqual((ecarts, illisibles), ([], []))
        self.assertGreater(total, 1700)


class Filet(unittest.TestCase):
    def test_absent_par_defaut(self):
        f = tool("filet503")

        class Z:
            INCLUDES = []
        a = ["build", "--cdi", "x.cdi", "--work", "w"]
        self.assertFalse(f.configure(None, Z, a))
        self.assertEqual((Z.INCLUDES, a), ([], ["build", "--cdi", "x.cdi", "--work", "w"]))
        a = ["build", "--filet-alignement", "--work", "w"]
        self.assertTrue(f.configure(None, Z, a))
        self.assertEqual((Z.INCLUDES, a), ([f.EXT], ["build", "--work", "w"]))
        for bad in (["--filet-alignement=1"], ["--filet-alignement", "--filet-alignement"]):
            with self.assertRaises(SystemExit):
                f.configure(None, Z, bad)
        self.assertIn("filet503.configure(work, zone154)", (REPO / "tools" / "dc" / "image260.py").read_text(encoding="utf-8"))

    def test_mot_libre(self):
        """Le mot du rappel vidéo n'est pris par aucun autre manifeste, et aucun ne cite le filet."""
        for m in (REPO / "ext").glob("*/*.json"):
            if m.parent.name != "filet503":
                t = m.read_text(encoding="utf-8")
                self.assertNotIn("8C01BFB8", t.upper(), m)
                self.assertNotIn("filet503", t, m)

    @needs_build
    @unittest.skipUnless(shutil.which("qemu-system-sh4") and EXE.exists(), "qemu-system-sh4 ou exécutable absent")
    def test_retour_du_traitant(self):
        """Sous un SH-4 complet, avec le vrai traitant d'exception du SDK : chaque accès est refait, puis le programme continue."""
        f = tool("filet503")
        with tempfile.TemporaryDirectory() as d:
            st = f.selftest(d)
            self.assertIsInstance(st, list, st)
            self.assertEqual([sr for sr, *_ in st], [0x400000F0, 0x600000F0])
            for sr, cas, n, attendu in st:
                self.assertEqual([c for c, ok in cas if not ok], [], f"SR {sr:08X}")
                self.assertEqual(n, attendu)
                self.assertEqual(len(cas), len(f.CAS))
            # contre-épreuve : une valeur attendue fausse doit faire échouer son cas, et lui seul
            vrai = f.CAS[0]
            f.CAS[0] = (vrai[0], vrai[1], vrai[2], [("r2", 0x12345678)], vrai[4])
            try:
                st = f.selftest(d)
            finally:
                f.CAS[0] = vrai
            self.assertEqual([[c for c, ok in cas if not ok] for _sr, cas, _n, _a in st], [[vrai[0]], [vrai[0]]])


if __name__ == "__main__":
    unittest.main()
