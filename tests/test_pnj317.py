"""Phase 317 : PNJ équipiers de la phase 170 dans l'image commune (tools/dc/pnj317.py, docs/dc/437-pnj-image-commune.md).

Option --pnj (défaut : equipiers, experience, armes, ranimer ; « off » : rien). L'unité est liée dans l'extension ; les
comportements sont joués sur le banc de tests/test_code_pnj.py, avec l'extension construite par tools/dc/extension.py."""
import contextlib
import functools
import io
import json
import struct
import subprocess
import unittest

import test_code_pnj as pnj
from banc import ARENA, Banc
from common import BASE, REPO, TOOLS, exe, tool, u32
from test_code_machine import WORK_B, needs_build

DEFAUT = ["equipiers", "experience", "armes", "ranimer"]
MOTS = {0x8C275084, 0x8C10CA0C, 0x8C2F9178, 0x8C012980, 0x8C012984, 0x8C012988, 0x8C02BBA0, 0x8C0D9EE8, 0x8C03B94C,
        0x8C1EF654, 0x8C1EF5C4, 0x8C0E76D4, 0x8C0E76D8, 0x8C0E76DC}


@functools.lru_cache(None)
def outil():
    return tool("pnj317")


class Z:
    def __init__(self):
        self.INCLUDES = ["avant"]


def config(argv, work=None):
    z = Z()
    with contextlib.redirect_stdout(io.StringIO()):
        r = outil().configure(work, z, argv)
    return r, z.INCLUDES


class Option(unittest.TestCase):
    def test_defaut(self):
        a = ["build", "--cdi", "x.cdi", "--temoin-ta", "--work", "w"]
        self.assertEqual(config(a), ((DEFAUT, 3), ["avant"]))
        self.assertEqual(a, ["build", "--cdi", "x.cdi", "--temoin-ta", "--work", "w"])

    def test_off(self):
        a = ["build", "--pnj", "off", "--work", "w"]
        self.assertEqual(config(a)[0], ([], 3))
        self.assertEqual(a, ["build", "--work", "w"])
        self.assertIsNone(outil().manifest([], 3, WORK_B / "p317-off"))

    def test_liste(self):
        self.assertEqual(config(["--pnj", "armes,equipiers"])[0], (["equipiers", "armes"], 3))
        self.assertEqual(config(["--pnj=tout", "--pnj-atomiseurs", "5"])[0],
                         (["equipiers", "experience", "armes", "ranimer", "infini"], 5))
        for bad in (["--pnj", "rien"], ["--pnj", ""], ["--pnj"], ["--pnj", "off", "--pnj", "armes"],
                    ["--pnj", "armes,armes"], ["--pnj-atomiseurs", "11"], ["--pnj-atomiseurs", "x"],
                    ["--pnj", "armes", "--pnj-atomiseurs", "2"]):
            with self.subTest(bad), self.assertRaises(SystemExit):
                config(list(bad))

    def test_branchee_dans_l_image_commune(self):
        src = (TOOLS / "image260.py").read_text(encoding="utf-8")
        self.assertIn("pnj317.configure(work, zone154)", src)

    def test_journal(self):
        w = WORK_B / "p317-journal"
        w.mkdir(exist_ok=True)
        (_p, _n), inc = config(["--pnj", "armes"], w)
        self.assertEqual(json.loads((w / "pnj.json").read_text()), {"pnj": ["armes"], "atomiseurs": None})
        self.assertEqual(inc, ["avant", w / "pnj317" / "ext.json"])


class Manifeste(unittest.TestCase):
    def hooks(self, patchs):
        with contextlib.redirect_stdout(io.StringIO()):
            return outil().plan(patchs, WORK_B / "p317-plan")

    def test_mots_par_patch(self):
        """Chaque patch, seul : ses mots, avec la valeur d'origine attendue."""
        voulus = {"equipiers": {0x8C275084, 0x8C10CA0C, 0x8C2F9178}, "experience": {0x8C012980, 0x8C012984, 0x8C012988},
                  "armes": {0x8C02BBA0}, "ranimer": {0x8C0D9EE8, 0x8C03B94C, 0x8C1EF654, 0x8C1EF5C4},
                  "infini": {0x8C0E76D4, 0x8C0E76D8, 0x8C0E76DC}}
        for k, mots in voulus.items():
            with self.subTest(k):
                h, _t = self.hooks([k])
                self.assertEqual({int(x["at"], 16) for x in h}, mots)
                for x in h:
                    self.assertEqual(u32(int(x["at"], 16)), int(x["expect"], 16), x["at"])

    @needs_build
    def test_memes_octets_que_le_fork(self):
        """Hors des trampolines, les mots écrits sont ceux de tools/dc/npc170.py."""
        h, t = self.hooks(pnj.outil().PATCHES)
        img = pnj.image(*pnj.outil().PATCHES)
        for x in h:
            if x["comment"].endswith("equipiers") or "equipiers :" in x["comment"]:
                self.assertEqual(u32(int(x["at"], 16), img) // 0x1000, 0x8C297, x["at"])   # code 170 du dictionnaire
            elif "value" in x:
                self.assertEqual(int(x["value"], 16), u32(int(x["at"], 16), img), x["at"])
            else:
                self.assertIn(u32(int(x["at"], 16), img), (0x8C296BA0, 0x8C296C00, 0x8C296C80), x["at"])

    @needs_build
    def test_trampolines_identiques(self):
        """Code indépendant de l'adresse : mêmes octets que dans le dictionnaire de la phase 170."""
        _h, t = self.hooks(pnj.outil().PATCHES)
        img = pnj.image(*pnj.outil().PATCHES)
        for name, a in (("npc317_exp", 0x8C296BA0), ("npc317_infinite", 0x8C296C00), ("npc317_spark", 0x8C296C80)):
            self.assertEqual(t[name], img[a - BASE:a - BASE + len(t[name])], name)

    def test_aucun_autre_manifeste(self):
        """Aucun manifeste de ext/ ne prend ces mots (npc170, chrono180, murs180 : outils à part, sans manifeste)."""
        for f in (REPO / "ext").glob("*/*.json"):
            t = f.read_text(encoding="utf-8").upper()
            for a in MOTS:
                self.assertNotIn(f'"{a:08X}"', t, f)


def construire(patchs):
    w = WORK_B / ("p317-" + "-".join(patchs))
    with contextlib.redirect_stdout(io.StringIO()):
        m = outil().manifest(list(patchs), 3, w)
    out = w / "out"
    r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(m), "--out", str(out)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:] + r.stdout[-600:])
    pk = (out / "package.bin").read_bytes()
    _m, _v, base, size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    img = bytearray((out / "exe.bin").read_bytes())
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}


@functools.lru_cache(None)
def image(*patchs):
    return construire(patchs)


class Scene(pnj.Scene):
    """La scène de la phase 170, sur l'exécutable et l'extension de la chaîne."""

    def __init__(self, patchs, diff=0):
        self.b = Banc(*image(*patchs)) if patchs else Banc()
        self.b.materiel_factice()
        self.b.w32(pnj.DIFF, diff)
        self.moi = self.b.r32(pnj.JOUEURS)


AVEC, SANS = tuple(DEFAUT), ("infini",)


@pnj.pret
class Unite(unittest.TestCase):
    def test_recharge_en_ville(self):
        for patchs, mates in ((AVEC, 10), (SANS, 10), ((), 3)):
            with self.subTest(patchs):
                s = Scene(patchs)
                p = s.pnj(10)
                s.user(p, pnj.MATE, 7)
                if patchs == SANS:
                    continue                                 # infini : la pile ne baisse pas, rien à recharger
                s.nouvelle_ia()
                s.images(2)
                self.assertEqual(s.pile(p, pnj.MATE), mates)

    def test_atomiseurs(self):
        """Le PNJ ranime le meneur avec un de ses trois atomiseurs ; sans equipiers, il n'en a pas."""
        for patchs, debout in ((AVEC, True), (SANS, False)):
            with self.subTest(patchs):
                s = Scene(patchs)
                p = s.pnj(10)
                self.assertEqual(s.pile(p, pnj.LUNE), 3 if debout else 0)
                s.sur_le_terrain(p)
                s.tuer(s.moi)
                self.assertIsNotNone(s.jusqu_a(lambda: s.phase(s.moi) == pnj.MORT, 5))
                k = s.jusqu_a(lambda: s.phase(s.moi) == pnj.DEBOUT, 600 if debout else 300)
                self.assertEqual(k is not None, debout)
                if debout:
                    self.assertEqual(s.pile(p, pnj.LUNE), 2)
                    self.assertEqual(s.pv(s.moi), s.max_pv(s.moi))

    def test_experience(self):
        gain = 0x8C02B258
        for patchs, attendu in ((AVEC, [80]), (SANS, [])):
            with self.subTest(patchs):
                s = Scene(patchs)
                o, st = ARENA, ARENA + 0x2000
                s.b.poke(o, bytes(0x1000))
                s.b.w32(o + 0x184, st)
                s.b.poke(o + 0x306, struct.pack("<H", 0xFFFF))
                s.b.poke(o + 0x1B6, struct.pack("<H", 1))
                s.b.w32(st + 0x1C, 100)
                s.b.stubs({gain: 0})
                x = s.b.run(0x8C012884, (o,), pas=10**7)
                self.assertEqual(x.issue, "retour")
                self.assertEqual([l[2] for l in x.journal if l[0] == gain], attendu)

    def test_arme_gardee(self):
        for patchs, v in ((AVEC, 1), (SANS, 0)):
            self.assertEqual(Scene(patchs).run(0x8C02BBA0, Scene(patchs).moi), v)

    def test_ranimer_un_pnj(self):
        for patchs, n in ((AVEC, 1), (SANS, 0)):
            with self.subTest(patchs):
                s = Scene(patchs)
                p = s.pnj(10)
                s.sur_le_terrain(p)
                s.b.suivre(0x8C03B9AC)                       # TRevivableEffect_ctor
                s.tuer(p)
                for _ in range(120):
                    vus = s.b.run(pnj.TACHE, (pnj.PRINCIPALE,), pas=10**8, suite=True, ecrits=False).suivis
                self.assertEqual(vus, n)
                s.run(0x8C0D9ED0, 4, 9, ARENA)
                self.assertEqual(s.b.r32(ARENA + 0x10), 0x70000 if n else 0x78000)

    def test_infini(self):
        for patchs, reste in ((AVEC, 3), (SANS, 10)):
            s = Scene(patchs)
            p = s.pnj(10)
            s.user(p, pnj.MATE, 7)
            self.assertEqual(s.pile(p, pnj.MATE), reste)

    def test_taille(self):
        _img, seg = image(*AVEC)
        (base, charge), = seg.items()
        self.assertEqual(base, 0x8CF80000)
        self.assertLess(len(charge), 0x1000)


if __name__ == "__main__":
    unittest.main()
