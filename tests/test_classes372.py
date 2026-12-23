"""Phase 372 (docs/dc/472-classes-gc-tables.md) : classes GC 9 à 11, tables à 12 lignes et bornes de classe."""
import functools
import pathlib
import struct
import subprocess
import tempfile
import types
import unittest

from common import BASE, EXE, REPO, TOOLS, needs, tool
from test_code_machine import USER, WORK_B, Machine, Script, needs_build

GC = REPO / "disc" / "extract" / "files"
donnees = needs(EXE, GC / "PlyLevelTbl.cpt", GC / "PsoV3.dol")
CLASSES = range(12)
DRAPEAUX = (0x25, 0x2A, 0x31, 0x45, 0x51, 0x52, 0x86, 0x89, 0x8A, 0x32, 0x85, 0x46)
RELINK = REPO / "decomp" / "build" / "relink" / "dp_address.relink.bin"


@functools.lru_cache(None)
def disques():
    return RELINK.read_bytes(), (GC / "PlyLevelTbl.cpt").read_bytes(), (GC / "PsoV3.dol").read_bytes()


@functools.lru_cache(None)
def image():
    c = tool("classes372")
    out = WORK_B / "classes372-out"
    p = c.manifest(WORK_B, *disques())
    r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(p), "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stdout + r.stderr)[-600:])
    sym = {l.split()[1].lstrip("_"): int(l.split()[0], 16) for l in (out / "ext.map").read_text().splitlines()
           if not l.endswith("(jeu)")}
    pk = (out / "package.bin").read_bytes()
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    img = bytearray((out / "exe.bin").read_bytes())
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


class Option(unittest.TestCase):
    def test_choix(self):
        """D3 et D4 : ni avec --sauvegarde v2, ni en équilibrage ep ; « on » refusé dans ces deux cas."""
        c = tool("classes372")
        self.assertTrue(c.choix([], True, "v25"))
        self.assertFalse(c.choix([], True, "v2"))
        self.assertFalse(c.choix([], False, "v25"))
        a = ["build", "--classes-gc", "off", "--gdi"]
        self.assertFalse(c.choix(a, True, "v25"))
        self.assertEqual(a, ["build", "--gdi"])
        for gc, s in ((True, "v2"), (False, "v25")):
            with self.assertRaises(SystemExit):
                c.choix(["--classes-gc", "on"], gc, s)
        with self.assertRaises(SystemExit):
            c.choix(["--classes-gc", "peut-être"], True, "v25")

    def test_absentes(self):
        c, z = tool("classes372"), types.SimpleNamespace(INCLUDES=[])
        with tempfile.TemporaryDirectory() as w:
            self.assertFalse(c.configure(w, GC, z, False, "v25", []))
            self.assertEqual((z.INCLUDES, list(pathlib.Path(w).iterdir())), ([c.REPLI], []))


@donnees
class Tables(unittest.TestCase):
    def test_anciennes_lignes(self):
        """Lignes 0 à 8 : à l'octet celles de l'image gc sans les trois classes."""
        c, p = tool("classes372"), tool("ply243")
        exe, cpt, dol = disques()
        t = c.tables(exe, cpt, dol)
        en_place = {a: b for a, b, _o, _w in p.tables(exe, cpt, dol)}
        rd = lambda a, n: exe[a - BASE:a - BASE + n]
        self.assertEqual(t["ext372_plafonds"][:9 * 36], en_place[p.CAPS])
        self.assertEqual(t["ext372_attaque"][:9 * 48], en_place[p.ATTACK])
        for nom, n in (("ext372_niveau100", 36), ("ext372_resist", 32), ("ext372_tailles", 8), ("ext372_flags", 4)):
            a = c.MOTS[nom][0] if nom in c.MOTS else c.FLAGS
            self.assertEqual(t[nom][:9 * n], rd(a, 9 * n), nom)
            self.assertEqual(len(t[nom]), 12 * n, nom)
        for nom in ("ext372_base", "ext372_objets", "ext372_gains"):
            self.assertEqual(t[nom][:9], list(struct.unpack("<9I", rd(c.MOTS[nom][0], 36))), nom)

    def test_valeurs_gc(self):
        c = tool("classes372")
        t = c.tables(*disques())
        self.assertEqual(struct.unpack("<12I", t["ext372_flags"]), DRAPEAUX)
        self.assertEqual([struct.unpack_from("<6H", t["ext372_plafonds"], 36 * k) for k in (9, 10, 11)],
                         [(1291, 0, 877, 750, 525, 1500), (999, 1340, 651, 716, 470, 1010), (1140, 1031, 900, 719, 577, 1730)])
        self.assertEqual([struct.unpack_from("<3h", t["ext372_attaque"], 48 * k) for k in (9, 10, 11)],
                         [(5, 10, 680), (1, 3, 620), (1, 5, 680)])
        self.assertEqual([struct.unpack_from("<I", t["ext372_gains_gc"], 2400 * k + 199 * 12 + 8)[0] for k in range(3)],
                         [83227800] * 3)
        for k in range(3):
            d = t["ext372_defaut"][0x50 * k:0x50 * (k + 1)]
            self.assertEqual((d[0x31], struct.unpack_from("<I", d, 0x34)[0]), (9 + k, DRAPEAUX[9 + k]))
            n = struct.unpack_from("<5H", d, 0x38)
            self.assertTrue(n[0] < 18 and n[1] < 25 and n[2] < 5 and n[3] < 5 and n[4] < 10, n)
            self.assertTrue(all(0 <= x < 1 for x in struct.unpack_from("<2f", d, 0x48)))


@donnees
@needs_build
class Jeu(unittest.TestCase):
    """Les fonctions du jeu, exécutées sous qemu-sh4."""

    def m(self, stubs=None):
        img, extra, self.sym = image()
        return Machine(img, stubs, extra)

    def test_stats_200_niveaux(self):
        """Base, gains et EXP du GC à chaque niveau, bornés aux plafonds, pour les trois classes."""
        c, p = tool("classes372"), tool("ply243")
        exe, cpt, dol = disques()
        g = p.gc_deltas(cpt, 12)
        m = self.m()
        for cls in (9, 10, 11):
            base = struct.unpack(">7H", p.dol_read(dol, c.GC_BASE + 16 * cls, 14))
            caps = struct.unpack(">7H", p.dol_read(dol, p.GC_CAPS + p.CAP * cls, 14))
            niveaux = range(200)
            s = Script()
            for lv in niveaux:
                s.fill(USER, 0, 0x20).call(0x8C1A76FC, cls, keep=False)
                s.call(0x8C025178, cls, lv, USER, keep=False).dump(USER, 16).call(0x8C1A77C8, cls, lv)
            r = m.run(s)
            self.assertEqual(struct.unpack("<7H", self.lire(m, 0x8C1A76FC, cls, 14)), base)
            for k, lv in enumerate(niveaux):
                # gains : atp mst evp hp dfp ata lck ; niveau 0 du fichier = niveau 1 du jeu
                want = [min(base[j] + sum(g[cls][i][j] for i in range(1, lv + 1)), caps[j]) for j in range(7)]
                got = struct.unpack("<8H", r[2 * k])[:7]
                self.assertEqual(list(got[:3]) + list(got[4:7]), want[:3] + want[4:7], (cls, lv))
                self.assertEqual(r[2 * k + 1], g[cls][lv][8], (cls, lv))

    def lire(self, m, fn, cls, n):
        a = m.run(Script().call(fn, cls))[0]
        return m.run(Script().dump(a, (n + 3) & ~3))[0][:n]

    def test_bornes(self):
        """Classes 0 à 11 gardées, le reste ramené à 0 ; le choix de classe reçoit la bonne apparence."""
        m = self.m()
        s = Script()
        v = (*CLASSES, 12, 13, 127, 0xFFFFFFFF)
        for c in v:
            s.call(0x8C02C30C, c)
        self.assertEqual([x & 0xFF for x in m.run(s)], [*CLASSES, 0, 0, 0, 0])
        for c in CLASSES:
            d = self.lire(m, 0x8C0351C8, c, 0x50)
            self.assertEqual((d[0x31], struct.unpack_from("<I", d, 0x34)[0]), (c, DRAPEAUX[c]))

    def test_apparence(self):
        """visual_config_validate : une classe 9 à 11 reste, avec ses drapeaux ; 12 redevient HUmar, marquée."""
        m = self.m()
        for cls, veut, marque in [(c, c, 0) for c in CLASSES] + [(12, 0, 2), (0x7F, 0, 2)]:
            v = bytearray(0x50)
            v[:5] = b"ESSAI"
            v[0x18:0x1C] = b"\xff\xff\xff\xff"
            v[0x31] = cls
            struct.pack_into("<I", v, 0x34, DRAPEAUX[veut])
            s = Script().fill(USER, 0, 0x80)
            for i in range(0, 0x50, 4):
                s.w32(USER + i, struct.unpack_from("<I", v, i)[0])
            ok, d = m.run(s.call(0x8C034E20, USER).dump(USER, 0x50))
            self.assertEqual((d[0x31], struct.unpack_from("<I", d, 0x34)[0], d[0x32], ok), (veut, DRAPEAUX[veut], marque, int(not marque)))

    def test_modeles(self):
        """Hors ligne : ligne de la classe. En ligne avec une apparence spéciale : lignes 9 à 13, comme avant ;
        phase 400 : 17 (Flowen) et 18 (Elly). Au-delà, ou hors ligne : la classe."""
        for en_ligne in (0, 1):
            m = self.m({0x8C034CE4: (en_ligne, False)})
            s, veut = Script(), []
            for cls in CLASSES:
                for special, ligne in ((0, 0), (1, 9), (4, 12), (5, 13), (6, 17), (7, 18), (8, 0), (0x80, 0)):   # numéro + 1
                    s.fill(USER, 0, 0x50).w32(USER + 0x1C, (special - 1) & 0xFF if special else 0)
                    s.w32(USER + 0x30, cls << 8 | (0x01020000 if special else 0)).call(0x8C034C7C, USER)
                    veut.append(ligne if ligne and en_ligne else {9: 14, 10: 15, 11: 16}.get(cls, cls))
            self.assertEqual(m.run(s), veut)

    def nom(self, m, sym, cls, modele, costume, peau, visage, section=0):
        """player_model_build_texture_names (8C034B20) sur un nom ; opt lu dans la table des modèles."""
        t = modele.encode() + b"\0"
        t += bytes(-len(t) % 4)
        s = Script().fill(USER, 0, 0x400)
        for i in range(0, len(t), 4):
            s.w32(USER + 0x300 + i, struct.unpack_from("<I", t, i)[0])
        s.w32(USER + 0x2F0, USER + 0x300).w32(USER + 0x2E0, USER + 0x2F0).w32(USER + 0x2E4, 1)
        s.w32(USER + 0x230, cls << 8 | section).w32(USER + 0x238, costume | peau << 16).w32(USER + 0x23C, visage)
        ligne = {9: 14, 10: 15, 11: 16}.get(cls, cls)
        s.call(0x8C034B20, USER, USER + 0x200, sym["ext373_modeles"] + 0x2C * ligne, USER + 0x2E0, keep=False)
        return m.run(s.dump(USER + 4, 0x18))[0].split(b"\0")[0].decode()

    def test_noms_de_textures(self):
        """Costumes à deux chiffres (phase 373) ; comme avant pour les neuf premiers. Même règle que l'outil, qui contrôle
        que chaque nom possible existe dans l'archive."""
        t = tool("modeles373")
        m = self.m()
        opt = {10: (18, 4, 5), 9: (0, 25, 0), 0: (9, 4, 5), 2: (0, 9, 0)}
        for cls, nom, cas in ((10, "pxtKb_02z_t_fuku1", [(k, 0, 0) for k in range(18)]), (10, "pxtKf_01a_t_kao", [(3, 2, 4), (17, 3, 0)]),
                              (9, "pxtJb_01e_w_huku1", [(0, 24, 0), (0, 3, 0)]), (0, "pxtAb_01z_w_huku1", [(0, 0, 0), (8, 3, 2)]),
                              (2, "pxtCb_01a_w_kao1", [(0, 8, 0)]), (10, "pxtZc_01g_t_core", [(17, 0, 0)])):
            for co, pe, vi in cas:
                self.assertEqual(self.nom(m, self.sym, cls, nom, co, pe, vi), t.nom_texture(nom, opt[cls], co, pe, vi, 0), (cls, nom, co))
        self.assertEqual(self.nom(m, self.sym, 10, "pxtKb_02z_t_fuku1", 17, 0, 0), "pxtKb_18z_t_fuku1")

    def test_bornes_apparence(self):
        """18 costumes pour FOmar et RAmarl, 25 peaux pour HUcaseal ; un de plus revient à 0."""
        m = self.m()
        for cls, champ, n in ((9, 1, 25), (9, 3, 5), (10, 0, 18), (10, 4, 10), (11, 0, 18), (11, 1, 4), (0, 0, 9)):
            for v in (n - 1, n):
                s = Script().fill(USER, 0, 0x50).w32(USER, 0x41414141).w32(USER + 0x18, 0xFFFFFFFF)
                s.w32(USER + 0x30, cls << 8).w32(USER + 0x34, DRAPEAUX[cls])
                a = USER + 0x38 + 2 * champ
                s.w32(a & ~3, v << (16 if a & 2 else 0)).call(0x8C034E20, USER, keep=False)
                d = m.run(s.dump(USER, 0x50))[0]
                self.assertEqual(struct.unpack_from("<H", d, 0x38 + 2 * champ)[0], v if v < n else 0, (cls, champ, v))

    def test_tailles(self):
        """Le mot du jeu vise la table à 12 lignes, avec les tailles du GC."""
        img, extra, sym = image()
        a = struct.unpack_from("<I", img, 0x8C035308 - BASE)[0]
        self.assertEqual(a, sym["ext372_tailles"])
        base, b = next(iter(extra.items()))
        t = struct.unpack_from("<24f", b, a - base)
        self.assertEqual([round(x, 1) for x in t[18:]], [13.0, 18.0, 14.8, 20.5, 14.2, 18.3])


if __name__ == "__main__":
    unittest.main()
