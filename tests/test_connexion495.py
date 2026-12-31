"""Phase 495 : connexion rapide de la phase 157 dans l'image commune (tools/dc/connexion495.py, docs/dc/641-connexion-image-commune.md)."""
import contextlib
import functools
import io
import json
import struct
import subprocess
import unittest

from banc import ARENA, Banc
from common import BASE, REPO, TOOLS, tool, u32
from test_code_machine import WORK_B, needs_build

MOTS = {"frais": 0x8C1E5E58, "avis": 0x8C23D304, "fai": 0x8C23DDB4, "regles": 0x8C260FA0}
ORIGINE = {"frais": 0x8C1E600C, "avis": 0x8C23D49C, "fai": 0x8C23E120, "regles": 0x8C26112C}
TOUT = list(MOTS)
ISP, LAN, TEL, USER, CHOISI = 0x8C472704, 0x8C472A70, 0x8C472B0C, 0x8C472BBA, 0x8C472B00


@functools.lru_cache(None)
def outil():
    return tool("connexion495")


class Z:
    def __init__(self):
        self.INCLUDES = ["avant"]


def config(argv, work=None):
    z = Z()
    with contextlib.redirect_stdout(io.StringIO()):
        return outil().configure(work, z, argv), z.INCLUDES


class Option(unittest.TestCase):
    def test_defaut_et_choix(self):
        a = ["build", "--work", "w"]
        self.assertEqual(config(a), ((TOUT, "auto"), ["avant"]))
        self.assertEqual(a, ["build", "--work", "w"])
        self.assertEqual(config(["--connexion-rapide", "fai,frais", "--connexion-fai=2"])[0], (["frais", "fai"], 2))
        self.assertEqual(config(["--connexion-fai", "auto"])[0], (TOUT, "auto"))
        self.assertEqual(config(["--connexion-fai", "1"])[0], (TOUT, 1))
        for bad in (["--connexion-rapide", "x"], ["--connexion-rapide", ""], ["--connexion-fai", "3"], ["--connexion-fai", ""],
                    ["--connexion-rapide", "off", "--connexion-fai", "1"]):
            with self.subTest(bad), self.assertRaises(SystemExit):
                config(list(bad))

    def test_eteinte(self):
        """« off » : aucune unité dans la chaîne, donc la même image que sans la phase 495."""
        w = WORK_B / "p495-off"
        w.mkdir(exist_ok=True)
        a = ["build", "--connexion-rapide", "off"]
        self.assertEqual(config(a, w), (([], "auto"), ["avant"]))
        self.assertEqual(a, ["build"])
        self.assertEqual(json.loads((w / "connexion.json").read_text()), {"ecrans": [], "connexion": None})

    def test_dans_l_image_commune(self):
        self.assertIn("connexion495.configure(work, zone154)", (TOOLS / "image260.py").read_text(encoding="utf-8"))

    def test_aucun_autre_manifeste(self):
        for f in (REPO / "ext").glob("*/*.json"):
            t = f.read_text(encoding="utf-8").upper()
            for a in MOTS.values():
                self.assertNotIn(f'"{a:08X}"', t, f)


@functools.lru_cache(None)
def image(isp):
    w = WORK_B / f"p495-{isp}"
    m = outil().manifest(TOUT, isp, w)
    r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(m), "--out", str(w / "out")], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:] + r.stdout[-600:])
    pk = (w / "out/package.bin").read_bytes()
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    img, mots = bytearray((w / "out/exe.bin").read_bytes()), {}
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        mots[a] = v
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, mots


@needs_build
class Ecrans(unittest.TestCase):
    def jouer(self, ecran, isp=1, fai=(1, 2), mode=0, vide=None, vides=(1, 2)):
        """Appelle par le mot de l'image, comme le constructeur ; rend (état, +0x30, +0x34, fonction d'origine appelée, FAI pris)."""
        img, seg, mots = image(isp)
        b = Banc(img, seg)
        b.materiel_factice()
        b.poke(ISP, bytes(3 * 0x124))
        b.poke(LAN, bytes(0x90))
        b.poke(TEL, bytes(2 * 4 * 0x1D))
        for e in (k - 1 for k in fai):
            b.poke(TEL + 3 * 0x1D * e, b"5551234")
            b.poke(USER + 0x1D * e, b"user%d" % e)
            b.poke(ISP + 0x124 * e, b"user%d" % e)
            b.w32(ISP + 0x124 * e + 0x120, 1)
        for e in (k - 1 for k in vides if vide):               # réglage présent mais incomplet
            b.poke(USER + 0x1D * e if vide == "identifiant" else TEL + 3 * 0x1D * e, bytes(0x1D))
        b.w32(CHOISI, 0x55)
        b.stubs({ORIGINE[k]: 0 for k in MOTS})
        b.poke(ARENA, b"\x77" * 0x40)
        b.w32(ARENA + 0x30, mode)
        r = b.run(mots[MOTS[ecran]], (ARENA,))
        self.assertEqual(r.issue, "retour")
        return b.r32(ARENA + 0x20), b.r32(ARENA + 0x30), b.r32(ARENA + 0x34), [x[0] for x in r.journal], b.r32(CHOISI)

    def test_valides_d_office(self):
        self.assertEqual(self.jouer("frais")[:2], (2, 0))
        self.assertEqual(self.jouer("avis", mode=1)[0], 2)
        self.assertEqual(self.jouer("regles")[:2], (2, 0))
        self.assertEqual(self.jouer("fai"), (2, 1, 1, [], 0))
        self.assertEqual(self.jouer("fai", isp=2), (2, 5, 1, [], 1))

    def test_ecran_normal(self):
        """Aucun FAI réglé, FAI choisi absent, avis du menu titre : la fonction d'origine est appelée, rien n'est choisi."""
        for ecran, k in (("frais", dict(fai=())), ("fai", dict(fai=(2,))), ("fai", dict(isp=2, fai=(1,))), ("avis", dict(mode=0))):
            with self.subTest(ecran, **k):
                e = self.jouer(ecran, **k)
                self.assertEqual((e[0], e[3], e[4]), (0x77777777, [ORIGINE[ecran]], 0x55))

    def test_automatique(self):
        """Phase 497 : le premier réglage complet ; aucun complet : écran d'origine, rien de choisi."""
        for fai, choisi in (((1, 2), 0), ((1,), 0), ((2,), 1)):
            with self.subTest(fai):
                self.assertEqual(self.jouer("fai", isp="auto", fai=fai), (2, 5 if choisi else 1, 1, [], choisi))
        for k in (dict(fai=()), dict(fai=(1, 2), vide="identifiant"), dict(fai=(1, 2), vide="numero")):
            with self.subTest(**k):
                e = self.jouer("fai", isp="auto", **k)
                self.assertEqual((e[0], e[3], e[4]), (0x77777777, [ORIGINE["fai"]], 0x55))
        for vide in ("identifiant", "numero"):
            with self.subTest(vide):
                self.assertEqual(self.jouer("fai", isp="auto", vide=vide, vides=(1,)), (2, 5, 1, [], 1))
        self.assertEqual(self.jouer("frais", isp="auto", fai=(2,))[:2], (2, 0))

    def test_mots(self):
        """Quatre mots, vers l'extension ; la zone 8C297040 de la phase 157 reste vide."""
        img, seg, mots = image("auto")
        base = min(seg)
        for a in MOTS.values():
            self.assertTrue(base <= mots[a] < base + len(seg[base]), f"{a:08X}")
        self.assertEqual({a for a in mots if a in MOTS.values()}, set(MOTS.values()))
        self.assertFalse(any(img[0x8C297040 - BASE:0x8C297190 - BASE]))
        for k, a in MOTS.items():
            self.assertEqual(u32(a), tool("connect157").HOOKS[k][1])


if __name__ == "__main__":
    unittest.main()
